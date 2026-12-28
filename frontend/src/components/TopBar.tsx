import { ArrowLeft, PhoneCall, Volume2 } from "lucide-react";
import { KCC_NUMBER, UI_LABELS } from "../i18n";
import type { Language } from "../types";

interface TopBarProps {
  language: Language;
  showBack?: boolean;
  onBack?: () => void;
  onRepeat: () => void;
  onCallKcc: () => void;
  isSpeaking?: boolean;
}

export function TopBar({
  language,
  showBack = false,
  onBack,
  onRepeat,
  onCallKcc,
  isSpeaking = false,
}: TopBarProps) {
  return (
    <header className="sticky top-0 z-30 border-b-4 border-[#14532D]/20 bg-[#FFFCF5]/95 px-3 py-2.5 backdrop-blur">
      <div className="mx-auto flex max-w-xl items-center justify-between gap-2">
        {showBack && onBack ? (
          <button
            type="button"
            onClick={onBack}
            aria-label="Back"
            className="sunlight-card flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl border-2 border-[#111827] bg-white text-[#111827]"
          >
            <ArrowLeft className="h-8 w-8" strokeWidth={3} />
          </button>
        ) : (
          <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-[#14532D] text-white shadow">
            <svg viewBox="0 0 24 24" className="h-8 w-8 fill-current" aria-hidden="true">
              <path d="M12 2a4 4 0 0 0-3.8 2.8A4 4 0 0 0 5 11.2a3.5 3.5 0 0 0 1.4 6.6H11v3.2h2v-3.2h4.6a3.5 3.5 0 0 0 1.4-6.6 4 4 0 0 0-3.2-6.4A4 4 0 0 0 12 2Z" />
            </svg>
          </div>
        )}

        <button
          type="button"
          onClick={onRepeat}
          aria-label={UI_LABELS.repeat[language]}
          className={`sunlight-card flex h-14 flex-1 items-center justify-center gap-2 rounded-2xl border-2 border-[#1E3A8A] px-3 text-lg font-black text-white transition ${
            isSpeaking ? "bg-[#16A34A]" : "bg-[#1D4ED8]"
          }`}
        >
          <Volume2 className={`h-7 w-7 ${isSpeaking ? "animate-pulse" : ""}`} strokeWidth={2.8} />
          <span>{UI_LABELS.repeat[language]}</span>
        </button>

        <a
          href={`tel:${KCC_NUMBER.replace(/-/g, "")}`}
          onClick={onCallKcc}
          aria-label={`Call Kisan Call Centre ${KCC_NUMBER}`}
          className="sunlight-card flex h-14 shrink-0 items-center justify-center gap-1.5 rounded-2xl border-2 border-[#7F1D1D] bg-[#DC2626] px-3 text-sm font-black text-white sm:text-base"
        >
          <PhoneCall className="h-6 w-6 shrink-0" strokeWidth={2.8} />
          <span className="leading-tight tracking-tight">{KCC_NUMBER}</span>
        </a>
      </div>
    </header>
  );
}
