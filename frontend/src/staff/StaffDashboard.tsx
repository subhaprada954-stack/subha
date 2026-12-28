import { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowLeft,
  Bug,
  CheckCircle2,
  Database,
  Leaf,
  Phone,
  RefreshCw,
  Save,
  ShieldAlert,
} from "lucide-react";
import {
  fetchEscalations,
  fetchKb,
  fetchSessionDetail,
  fetchStaffSessions,
  fetchStaffStats,
  saveKbDoc,
  updateEscalation,
} from "../api";
import type { KbDoc } from "../types";

interface StaffDashboardProps {
  onBackToFarmer: () => void;
}

type Tab = "history" | "escalations" | "kb";

interface SessionRow {
  id: string;
  channel: string;
  caller_number: string | null;
  language: string;
  plant_part: string | null;
  condition_type: string | null;
  condition_name: string | null;
  urgency: string | null;
  confidence_tier: string | null;
  mode: string;
  status: string;
  updated_at: string;
}

interface EscalationRow {
  id: string;
  session_id: string;
  channel: string;
  language: string;
  reason: string;
  urgency: string | null;
  condition_name: string | null;
  status: "open" | "in_progress" | "resolved";
  notes: string;
  updated_at: string;
}

interface SessionDetail {
  id: string;
  channel: string;
  language: string;
  condition_name: string | null;
  condition_type: string | null;
  urgency: string | null;
  confidence_tier: string | null;
  turns: Array<{ role: string; text: string; created_at: string }>;
}

export function StaffDashboard({ onBackToFarmer }: StaffDashboardProps) {
  const [tab, setTab] = useState<Tab>("history");
  const [stats, setStats] = useState<{
    total_sessions: number;
    open_escalations: number;
    red_cases: number;
    disease_count: number;
    pest_count: number;
    mode: string;
    kb_entry_count: number;
    kcc_number: string;
  } | null>(null);
  const [sessions, setSessions] = useState<SessionRow[]>([]);
  const [escalations, setEscalations] = useState<EscalationRow[]>([]);
  const [selectedSession, setSelectedSession] = useState<SessionDetail | null>(null);
  const [channelFilter, setChannelFilter] = useState("");
  const [langFilter, setLangFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [kbText, setKbText] = useState("");
  const [kbStatus, setKbStatus] = useState<string | null>(null);
  const [notesDraft, setNotesDraft] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);

  async function loadAll() {
    setLoading(true);
    try {
      const [st, sess, esc] = await Promise.all([
        fetchStaffStats(),
        fetchStaffSessions({
          channel: channelFilter || undefined,
          language: langFilter || undefined,
          condition_type: typeFilter || undefined,
        }),
        fetchEscalations(),
      ]);
      setStats(st);
      setSessions(sess.sessions || []);
      setEscalations(esc.escalations || []);
      const drafts: Record<string, string> = {};
      for (const e of esc.escalations || []) {
        drafts[e.id] = e.notes || "";
      }
      setNotesDraft(drafts);
    } finally {
      setLoading(false);
    }
  }

  async function loadKb() {
    const doc = await fetchKb();
    setKbText(JSON.stringify(doc, null, 2));
  }

  useEffect(() => {
    void loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [channelFilter, langFilter, typeFilter]);

  useEffect(() => {
    if (tab === "kb" && !kbText) {
      void loadKb();
    }
  }, [tab, kbText]);

  async function openSession(id: string) {
    const detail = await fetchSessionDetail(id);
    setSelectedSession(detail);
  }

  async function changeEscalation(
    id: string,
    status: "open" | "in_progress" | "resolved"
  ) {
    await updateEscalation(id, status, notesDraft[id] || "");
    await loadAll();
  }

  async function handleSaveKb() {
    setKbStatus(null);
    try {
      const parsed = JSON.parse(kbText) as KbDoc;
      await saveKbDoc(parsed);
      setKbStatus("Saved and validated successfully.");
      await loadAll();
    } catch (err) {
      setKbStatus(`Error: ${err instanceof Error ? err.message : "Invalid JSON"}`);
    }
  }

  const urgencyBadge = (u: string | null) => {
    if (u === "red") return "bg-red-100 text-red-800 border-red-300";
    if (u === "yellow") return "bg-amber-100 text-amber-800 border-amber-300";
    if (u === "green") return "bg-green-100 text-green-800 border-green-300";
    return "bg-gray-100 text-gray-700 border-gray-300";
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-[#14532D] px-6 py-4 text-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={onBackToFarmer}
              className="flex items-center gap-1.5 rounded-xl bg-white/15 px-3 py-2 text-sm font-bold hover:bg-white/25"
            >
              <ArrowLeft className="h-4 w-4" />
              Farmer App
            </button>
            <div>
              <h1 className="text-xl font-black">Cotton Sahayak — Staff Console</h1>
              <p className="text-xs text-green-100">
                Call history, escalations queue, and editable knowledge base
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {stats && (
              <span
                className={`rounded-full px-3 py-1 text-xs font-black uppercase ${
                  stats.mode === "live"
                    ? "bg-emerald-400 text-emerald-950"
                    : "bg-amber-300 text-amber-950"
                }`}
              >
                {stats.mode === "live" ? "LIVE GEMINI" : "DEMO MOCK MODE"}
              </span>
            )}
            <button
              type="button"
              onClick={() => void loadAll()}
              className="flex items-center gap-1.5 rounded-xl bg-white/15 px-3 py-2 text-sm font-bold hover:bg-white/25"
            >
              <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
              Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-6">
        {/* KPI Cards */}
        <div className="mb-6 grid grid-cols-2 gap-4 md:grid-cols-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="text-xs font-bold uppercase text-slate-500">Total Calls & Sessions</div>
            <div className="mt-1 text-3xl font-black">{stats?.total_sessions ?? 0}</div>
          </div>
          <div className="rounded-2xl border border-red-200 bg-red-50 p-4 shadow-sm">
            <div className="text-xs font-bold uppercase text-red-700">Open Escalations</div>
            <div className="mt-1 text-3xl font-black text-red-800">{stats?.open_escalations ?? 0}</div>
          </div>
          <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 shadow-sm">
            <div className="text-xs font-bold uppercase text-amber-700">Urgent (Red) Cases</div>
            <div className="mt-1 text-3xl font-black text-amber-800">{stats?.red_cases ?? 0}</div>
          </div>
          <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4 shadow-sm">
            <div className="text-xs font-bold uppercase text-emerald-700">Disease / Pest Split</div>
            <div className="mt-1 flex items-center gap-3 text-xl font-black text-emerald-900">
              <span className="flex items-center gap-1"><Leaf className="h-5 w-5" />{stats?.disease_count ?? 0}</span>
              <span className="text-slate-400">/</span>
              <span className="flex items-center gap-1"><Bug className="h-5 w-5 text-red-600" />{stats?.pest_count ?? 0}</span>
            </div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="mb-5 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setTab("history")}
            className={`flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-bold ${
              tab === "history" ? "bg-[#14532D] text-white" : "border border-slate-300 bg-white text-slate-700"
            }`}
          >
            <Phone className="h-4 w-4" />
            Call History ({sessions.length})
          </button>
          <button
            type="button"
            onClick={() => setTab("escalations")}
            className={`flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-bold ${
              tab === "escalations" ? "bg-[#DC2626] text-white" : "border border-slate-300 bg-white text-slate-700"
            }`}
          >
            <ShieldAlert className="h-4 w-4" />
            Escalations ({escalations.filter((e) => e.status !== "resolved").length})
          </button>
          <button
            type="button"
            onClick={() => setTab("kb")}
            className={`flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-bold ${
              tab === "kb" ? "bg-[#1D4ED8] text-white" : "border border-slate-300 bg-white text-slate-700"
            }`}
          >
            <Database className="h-4 w-4" />
            Knowledge Base JSON ({stats?.kb_entry_count ?? 14})
          </button>
        </div>

        {/* TAB 1: HISTORY */}
        {tab === "history" && (
          <div className="grid gap-5 lg:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm lg:col-span-2">
              <div className="mb-4 flex flex-wrap gap-2">
                <select
                  value={channelFilter}
                  onChange={(e) => setChannelFilter(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                >
                  <option value="">All channels</option>
                  <option value="web_voice">Web Voice</option>
                  <option value="web_photo">Web Photo</option>
                  <option value="phone_sim">Phone Simulator</option>
                  <option value="twilio">Twilio</option>
                  <option value="exotel">Exotel</option>
                </select>
                <select
                  value={langFilter}
                  onChange={(e) => setLangFilter(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                >
                  <option value="">All languages</option>
                  <option value="te">Telugu</option>
                  <option value="hi">Hindi</option>
                  <option value="en">English</option>
                </select>
                <select
                  value={typeFilter}
                  onChange={(e) => setTypeFilter(e.target.value)}
                  className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                >
                  <option value="">Diseases & Pests</option>
                  <option value="disease">Disease only</option>
                  <option value="pest">Pest only</option>
                </select>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                      <th className="py-2 pr-3">Channel</th>
                      <th className="py-2 pr-3">Lang</th>
                      <th className="py-2 pr-3">Condition</th>
                      <th className="py-2 pr-3">Type</th>
                      <th className="py-2 pr-3">Urgency</th>
                      <th className="py-2">Confidence</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sessions.length === 0 ? (
                      <tr>
                        <td colSpan={6} className="py-8 text-center text-slate-400">
                          No sessions yet. Try a voice, photo, or simulated phone call in the farmer app.
                        </td>
                      </tr>
                    ) : (
                      sessions.map((s) => (
                        <tr
                          key={s.id}
                          onClick={() => void openSession(s.id)}
                          className="cursor-pointer border-b border-slate-100 hover:bg-slate-50"
                        >
                          <td className="py-2.5 pr-3 font-semibold">{s.channel}</td>
                          <td className="py-2.5 pr-3 uppercase">{s.language}</td>
                          <td className="py-2.5 pr-3 font-medium">{s.condition_name || "In progress"}</td>
                          <td className="py-2.5 pr-3 capitalize">{s.condition_type || "—"}</td>
                          <td className="py-2.5 pr-3">
                            <span className={`rounded-full border px-2 py-0.5 text-xs font-bold uppercase ${urgencyBadge(s.urgency)}`}>
                              {s.urgency || "—"}
                            </span>
                          </td>
                          <td className="py-2.5 capitalize">{s.confidence_tier || "—"}</td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Transcript Side Panel */}
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <h2 className="mb-3 text-base font-black">Transcript Detail</h2>
              {!selectedSession ? (
                <p className="text-sm text-slate-400">Select a row to inspect the spoken conversation turns.</p>
              ) : (
                <div className="space-y-3">
                  <div className="rounded-xl bg-slate-100 p-3 text-xs">
                    <div className="font-bold">{selectedSession.id}</div>
                    <div>
                      {selectedSession.channel} · {selectedSession.language.toUpperCase()} ·{" "}
                      {selectedSession.condition_name || "No result yet"}
                    </div>
                  </div>
                  <div className="max-h-96 space-y-2 overflow-y-auto">
                    {selectedSession.turns.map((t, idx) => (
                      <div
                        key={idx}
                        className={`rounded-xl p-2.5 text-xs ${
                          t.role === "farmer"
                            ? "ml-6 bg-emerald-50 text-emerald-950"
                            : "mr-4 bg-blue-50 text-blue-950"
                        }`}
                      >
                        <div className="mb-0.5 font-bold uppercase opacity-70">{t.role}</div>
                        <div>{t.text}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 2: ESCALATIONS */}
        {tab === "escalations" && (
          <div className="space-y-3">
            {escalations.length === 0 ? (
              <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-slate-400">
                No escalations logged yet.
              </div>
            ) : (
              escalations.map((e) => (
                <div
                  key={e.id}
                  className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        {e.status === "resolved" ? (
                          <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                        ) : (
                          <AlertTriangle className="h-5 w-5 text-red-600" />
                        )}
                        <span className="font-black">{e.condition_name || "Unresolved Farmer Query"}</span>
                        <span className={`rounded-full border px-2 py-0.5 text-xs font-bold uppercase ${urgencyBadge(e.urgency)}`}>
                          {e.urgency || "review"}
                        </span>
                      </div>
                      <div className="mt-1 text-xs text-slate-500">
                        Reason: <strong>{e.reason}</strong> · Channel: {e.channel} · Lang: {e.language.toUpperCase()} · Session: {e.session_id}
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      {(["open", "in_progress", "resolved"] as const).map((st) => (
                        <button
                          key={st}
                          type="button"
                          onClick={() => void changeEscalation(e.id, st)}
                          className={`rounded-lg px-3 py-1.5 text-xs font-bold uppercase ${
                            e.status === st
                              ? st === "resolved"
                                ? "bg-emerald-600 text-white"
                                : st === "in_progress"
                                  ? "bg-amber-500 text-white"
                                  : "bg-red-600 text-white"
                              : "border border-slate-300 bg-white text-slate-600"
                          }`}
                        >
                          {st.replace("_", " ")}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="mt-3 flex gap-2">
                    <input
                      type="text"
                      placeholder="Officer callback note..."
                      value={notesDraft[e.id] ?? ""}
                      onChange={(ev) =>
                        setNotesDraft((prev) => ({ ...prev, [e.id]: ev.target.value }))
                      }
                      className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                    />
                    <button
                      type="button"
                      onClick={() => void changeEscalation(e.id, e.status)}
                      className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-bold text-white"
                    >
                      Save Note
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* TAB 3: KB JSON EDITOR */}
        {tab === "kb" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-black">Editable Knowledge Base (knowledge_base.json)</h2>
                <p className="text-xs text-slate-500">
                  Validated on save. Dosages marked <code>"needs_expert_review": true</code> are never read aloud.
                </p>
              </div>
              <button
                type="button"
                onClick={() => void handleSaveKb()}
                className="flex items-center gap-2 rounded-xl bg-[#16A34A] px-4 py-2 text-sm font-black text-white"
              >
                <Save className="h-4 w-4" />
                Validate & Save KB
              </button>
            </div>
            {kbStatus && (
              <div
                className={`mb-3 rounded-xl px-3 py-2 text-sm font-bold ${
                  kbStatus.startsWith("Error") ? "bg-red-100 text-red-800" : "bg-emerald-100 text-emerald-800"
                }`}
              >
                {kbStatus}
              </div>
            )}
            <textarea
              value={kbText}
              onChange={(e) => setKbText(e.target.value)}
              spellCheck={false}
              className="h-[520px] w-full rounded-xl border border-slate-300 bg-slate-950 p-4 font-mono text-xs text-emerald-200"
            />
          </div>
        )}
      </main>
    </div>
  );
}
