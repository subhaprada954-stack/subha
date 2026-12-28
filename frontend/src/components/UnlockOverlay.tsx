import { Volume2 } from "lucide-react";
import { UI_LABELS } from "../i18n";
import type { Language } from "../types";

interface UnlockOverlayProps {
  language: Language;
  onUnlock: () => void;
}

export function UnlockOverlay({ language, onUnlock }: UnlockOverlayProps) {
  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#FFFCF5]/98 p-6 text-center">
      <button
        type="button"
        onClick={onUnlock}
        aria-label={UI_LABELS.tapToStart[language]}
        className="relative flex h-56 w-56 items-center justify-center rounded-full bg-[#16A34A] text-white shadow-2xl transition active:scale-95"
      >
        <span className="animate-pulse-ring absolute inset-0 rounded-full bg-[#16A34A]" />
        <span
          className="animate-pulse-ring absolute -inset-4 rounded-full bg-[#22C55E]"
          style={{ animationDelay: "0.45s" }}
        />
        <Volume2 className="relative z-10 h-28 w-28" strokeWidth={2.4} />
      </button>
      <div className="mt-10 text-3xl font-extrabold tracking-tight text-[#111827]">
        {UI_LABELS.tapToStart[language]}
      </div>
      <div className="mt-2 text-lg font-bold text-[#14532D]">
        తెలుగు · हिन्दी · English
      </div>
    </div>
  );
}
