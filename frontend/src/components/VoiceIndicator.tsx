import { Loader2, Mic, Volume2 } from "lucide-react";
import { UI_LABELS } from "../i18n";
import type { Language, VoiceState } from "../types";

interface VoiceIndicatorProps {
  state: VoiceState;
  language: Language;
  compact?: boolean;
}

export function VoiceIndicator({ state, language, compact = false }: VoiceIndicatorProps) {
  if (state === "idle") return null;

  const isListening = state === "listening";
  const isThinking = state === "thinking";
  const isSpeaking = state === "speaking";

  const bg = isListening
    ? "bg-[#1D4ED8] text-white border-[#1E3A8A]"
    : isThinking
      ? "bg-[#D97706] text-white border-[#92400E]"
      : "bg-[#14532D] text-white border-[#052E16]";

  const label = isListening
    ? UI_LABELS.listening[language]
    : isThinking
      ? UI_LABELS.thinking[language]
      : UI_LABELS.speaking[language];

  return (
    <div
      role="status"
      aria-live="polite"
      className={`mx-auto flex items-center justify-center gap-3 rounded-full border-2 font-extrabold shadow-md transition ${bg} ${
        compact ? "px-4 py-2 text-sm" : "px-6 py-3 text-lg"
      }`}
    >
      {isListening && (
        <span className="relative flex h-7 w-7 items-center justify-center">
          <span className="animate-pulse-ring absolute inset-0 rounded-full bg-white/50" />
          <Mic className="relative h-5 w-5" strokeWidth={2.6} />
        </span>
      )}
      {isThinking && <Loader2 className="h-6 w-6 animate-spin" strokeWidth={2.6} />}
      {isSpeaking && <Volume2 className="h-6 w-6 animate-pulse" strokeWidth={2.6} />}

      <span>{label}</span>

      {(isListening || isSpeaking) && (
        <span className="flex h-7 items-center gap-1" aria-hidden="true">
          {[0, 1, 2, 3].map((i) => (
            <span
              key={i}
              className="animate-sound-bar w-1.5 rounded-full bg-white"
              style={{ animationDelay: `${i * 0.14}s`, maxHeight: compact ? "18px" : "26px" }}
            />
          ))}
        </span>
      )}
    </div>
  );
}
