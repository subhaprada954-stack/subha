import { useEffect, useRef, useState } from "react";
import { Mic, Phone, PhoneOff, Volume2 } from "lucide-react";
import { sendCallSimTurn, startCallSim } from "../api";
import { KCC_NUMBER } from "../i18n";
import type { CallSimReply, Language } from "../types";
import { listenOnce, speakText, stopAllSpeech } from "../voice";

interface CallSimulatorScreenProps {
  onExit: () => void;
  onVoiceStateChange: (s: "idle" | "listening" | "thinking" | "speaking") => void;
}

const KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"];

export function CallSimulatorScreen({
  onExit,
  onVoiceStateChange,
}: CallSimulatorScreenProps) {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [reply, setReply] = useState<CallSimReply | null>(null);
  const [seconds, setSeconds] = useState(0);
  const [connected, setConnected] = useState(false);
  const [listening, setListening] = useState(false);
  const [transcriptLog, setTranscriptLog] = useState<Array<{ role: "bot" | "caller"; text: string }>>([]);
  const stopListenRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    const timer = window.setInterval(() => {
      if (connected) setSeconds((s) => s + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [connected]);

  useEffect(() => {
    void beginCall();
    return () => {
      stopAllSpeech();
      stopListenRef.current?.();
      onVoiceStateChange("idle");
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function speakReply(text: string, lang: Language) {
    onVoiceStateChange("speaking");
    await speakText(text, lang, {
      onStart: () => onVoiceStateChange("speaking"),
      onEnd: () => onVoiceStateChange("idle"),
      onBlocked: () => onVoiceStateChange("idle"),
    });
  }

  async function beginCall() {
    onVoiceStateChange("thinking");
    try {
      const data = await startCallSim();
      setSessionId(data.session_id);
      setReply(data);
      setConnected(true);
      setSeconds(0);
      setTranscriptLog([{ role: "bot", text: data.spoken_text }]);
      void speakReply(data.spoken_text, data.language);
    } catch {
      onVoiceStateChange("idle");
    }
  }

  async function sendTurn(dtmf?: string, speech_text?: string) {
    if (!sessionId) return;
    stopAllSpeech();
    setTranscriptLog((prev) => [
      ...prev,
      { role: "caller", text: dtmf ? `[Key ${dtmf}]` : speech_text || "" },
    ]);
    onVoiceStateChange("thinking");
    try {
      const next = await sendCallSimTurn({ session_id: sessionId, dtmf, speech_text });
      setReply(next);
      setTranscriptLog((prev) => [...prev, { role: "bot", text: next.spoken_text }]);
      void speakReply(next.spoken_text, next.language);
    } catch {
      onVoiceStateChange("idle");
    }
  }

  function handleMic() {
    if (listening) {
      stopListenRef.current?.();
      setListening(false);
      onVoiceStateChange("idle");
      return;
    }
    const lang: Language = reply?.language || "en";
    stopListenRef.current = listenOnce(lang, {
      onStart: () => {
        setListening(true);
        onVoiceStateChange("listening");
      },
      onResult: (text) => {
        setListening(false);
        if (text.trim()) void sendTurn(undefined, text.trim());
        else onVoiceStateChange("idle");
      },
      onError: () => {
        setListening(false);
        onVoiceStateChange("idle");
      },
      onEnd: () => setListening(false),
    });
  }

  const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
  const ss = String(seconds % 60).padStart(2, "0");

  return (
    <main className="mx-auto flex max-w-md flex-col gap-4 px-4 py-4">
      <div className="sunlight-card overflow-hidden rounded-[2.2rem] border-8 border-[#111827] bg-[#0F172A] text-white shadow-2xl">
        {/* Phone Top Status */}
        <div className="flex items-center justify-between bg-[#14532D] px-5 py-3">
          <div className="flex items-center gap-2">
            <Phone className="h-5 w-5 animate-pulse" />
            <span className="font-black">Cotton Helpline</span>
          </div>
          <span className="rounded-full bg-black/30 px-2.5 py-0.5 font-mono text-sm font-bold">
            {mm}:{ss}
          </span>
        </div>

        {/* Simulated Voice Display */}
        <div className="p-4">
          <div className="rounded-2xl bg-slate-800 p-3">
            <div className="mb-2 flex items-center justify-between text-xs font-bold text-slate-300">
              <span>{connected ? "DEMO CALL ACTIVE" : "CONNECTING..."}</span>
              <span className="uppercase">{reply?.stage || "init"}</span>
            </div>

            <div className="max-h-40 space-y-2 overflow-y-auto pr-1 text-sm">
              {transcriptLog.slice(-4).map((line, i) => (
                <div
                  key={i}
                  className={`rounded-xl px-3 py-2 font-semibold ${
                    line.role === "bot"
                      ? "bg-[#1E3A8A] text-white"
                      : "ml-8 bg-[#16A34A] text-white"
                  }`}
                >
                  {line.text}
                </div>
              ))}
            </div>
          </div>

          {/* Quick Key Hints */}
          {reply?.options && (
            <div className="mt-3 flex flex-wrap gap-1.5">
              {reply.options.map((opt) => (
                <button
                  key={opt.dtmf}
                  type="button"
                  onClick={() => void sendTurn(opt.dtmf)}
                  className="rounded-full bg-amber-400 px-3 py-1 text-xs font-black text-[#111827]"
                >
                  {opt.dtmf}: {opt.label}
                </button>
              ))}
            </div>
          )}

          {/* Transfer Banner */}
          {reply?.should_transfer && (
            <a
              href={`tel:${KCC_NUMBER.replace(/-/g, "")}`}
              className="mt-3 flex items-center justify-center gap-2 rounded-2xl bg-[#DC2626] p-3 text-base font-black text-white"
            >
              <Phone className="h-5 w-5" />
              <span>Dial {reply.transfer_number || KCC_NUMBER}</span>
            </a>
          )}

          {/* Feature Phone Keypad */}
          <div className="mt-4 grid grid-cols-3 gap-2.5">
            {KEYS.map((key) => (
              <button
                key={key}
                type="button"
                onClick={() => void sendTurn(key)}
                className="flex h-14 items-center justify-center rounded-2xl bg-slate-700 text-2xl font-black text-white shadow active:scale-95 active:bg-slate-600"
              >
                {key}
              </button>
            ))}
          </div>

          {/* Call Controls */}
          <div className="mt-4 grid grid-cols-3 gap-3">
            <button
              type="button"
              onClick={() => reply && void speakReply(reply.spoken_text, reply.language)}
              aria-label="Repeat"
              className="flex h-14 items-center justify-center rounded-2xl bg-[#1D4ED8] text-white"
            >
              <Volume2 className="h-7 w-7" />
            </button>

            <button
              type="button"
              onClick={handleMic}
              aria-label="Speak"
              className={`flex h-14 items-center justify-center rounded-2xl text-white ${
                listening ? "bg-amber-500 ring-4 ring-amber-300" : "bg-[#16A34A]"
              }`}
            >
              <Mic className="h-7 w-7" />
            </button>

            <button
              type="button"
              onClick={() => {
                stopAllSpeech();
                onExit();
              }}
              aria-label="Hang up"
              className="flex h-14 items-center justify-center rounded-2xl bg-[#DC2626] text-white"
            >
              <PhoneOff className="h-7 w-7" />
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
