import type {
  CallSimReply,
  KbDoc,
  Language,
  PlantPart,
  QuestionItem,
  SafeDiagnosisResult,
} from "./types";

const BASE = "";

export async function fetchHealth(): Promise<{
  status: string;
  mode: "mock" | "live";
  kcc_number: string;
  kb_entries: number;
  tts_provider: string;
  stt_provider: string;
}> {
  const res = await fetch(`${BASE}/api/health`);
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}

export async function fetchKb(): Promise<KbDoc> {
  const res = await fetch(`${BASE}/api/kb`);
  if (!res.ok) throw new Error("Could not load knowledge base");
  return res.json();
}

export async function startQa(language: Language, plantPart: PlantPart, sessionId?: string): Promise<{
  session_id: string;
  done: boolean;
  question: QuestionItem;
  answers_so_far: Record<string, "yes" | "no" | "skip">;
}> {
  const res = await fetch(`${BASE}/api/diagnose/qa/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      language,
      plant_part: plantPart,
      channel: "web_voice",
      session_id: sessionId || null,
    }),
  });
  if (!res.ok) throw new Error("Could not start question flow");
  return res.json();
}

export async function answerQa(params: {
  session_id: string;
  language: Language;
  plant_part: PlantPart;
  question_id: string;
  answer: "yes" | "no" | "skip";
  answers_so_far: Record<string, "yes" | "no" | "skip">;
}): Promise<{
  session_id: string;
  done: boolean;
  question?: QuestionItem;
  result?: SafeDiagnosisResult;
  answers_so_far: Record<string, "yes" | "no" | "skip">;
}> {
  const res = await fetch(`${BASE}/api/diagnose/qa/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!res.ok) throw new Error("Could not submit answer");
  return res.json();
}

export async function diagnosePhoto(params: {
  file: File;
  language: Language;
  plantPart?: PlantPart | "";
  sessionId?: string;
}): Promise<SafeDiagnosisResult> {
  const fd = new FormData();
  fd.append("photo", params.file);
  fd.append("language", params.language);
  fd.append("plant_part", params.plantPart || "");
  fd.append("session_id", params.sessionId || "");
  const res = await fetch(`${BASE}/api/diagnose/photo`, {
    method: "POST",
    body: fd,
  });
  if (!res.ok) throw new Error("Could not analyze photo");
  return res.json();
}

export async function logEscalation(params: {
  session_id: string;
  reason: string;
  language: Language;
  channel: "web_voice" | "web_photo" | "phone_sim";
}): Promise<void> {
  try {
    await fetch(`${BASE}/api/escalations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });
  } catch {
    // Non-blocking: farmer's tel: call still works
  }
}

export async function requestBackendTts(text: string, language: Language): Promise<{
  provider: string;
  audio_data_url: string | null;
}> {
  try {
    const res = await fetch(`${BASE}/api/speech/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language }),
    });
    if (!res.ok) return { provider: "browser", audio_data_url: null };
    return res.json();
  } catch {
    return { provider: "browser", audio_data_url: null };
  }
}

export async function startCallSim(): Promise<CallSimReply> {
  const res = await fetch(`${BASE}/api/call-sim/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ channel: "phone_sim", caller_number: "+91-98480-00108" }),
  });
  if (!res.ok) throw new Error("Could not start simulated call");
  return res.json();
}

export async function sendCallSimTurn(params: {
  session_id: string;
  dtmf?: string;
  speech_text?: string;
}): Promise<CallSimReply> {
  const res = await fetch(`${BASE}/api/call-sim/turn`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!res.ok) throw new Error("Could not send call turn");
  return res.json();
}

// ---- Staff API ----
export async function fetchStaffStats() {
  const res = await fetch(`${BASE}/api/staff/stats`);
  if (!res.ok) throw new Error("Could not load stats");
  return res.json();
}

export async function fetchStaffSessions(filters?: {
  channel?: string;
  language?: string;
  urgency?: string;
  condition_type?: string;
}) {
  const q = new URLSearchParams();
  if (filters?.channel) q.set("channel", filters.channel);
  if (filters?.language) q.set("language", filters.language);
  if (filters?.urgency) q.set("urgency", filters.urgency);
  if (filters?.condition_type) q.set("condition_type", filters.condition_type);
  const res = await fetch(`${BASE}/api/staff/sessions?${q.toString()}`);
  if (!res.ok) throw new Error("Could not load sessions");
  return res.json();
}

export async function fetchSessionDetail(sessionId: string) {
  const res = await fetch(`${BASE}/api/staff/sessions/${sessionId}`);
  if (!res.ok) throw new Error("Could not load session detail");
  return res.json();
}

export async function fetchEscalations(status?: string) {
  const q = status ? `?status=${encodeURIComponent(status)}` : "";
  const res = await fetch(`${BASE}/api/staff/escalations${q}`);
  if (!res.ok) throw new Error("Could not load escalations");
  return res.json();
}

export async function updateEscalation(id: string, status: "open" | "in_progress" | "resolved", notes: string) {
  const res = await fetch(`${BASE}/api/staff/escalations/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status, notes }),
  });
  if (!res.ok) throw new Error("Could not update escalation");
  return res.json();
}

export async function saveKbDoc(doc: KbDoc) {
  const res = await fetch(`${BASE}/api/staff/kb`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(doc),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Invalid JSON" }));
    throw new Error(err.detail || "Could not save KB");
  }
  return res.json();
}
