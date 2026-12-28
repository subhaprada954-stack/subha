import { Camera, Mic, Phone } from "lucide-react";
import { UI_LABELS } from "../i18n";
import type { Language } from "../types";

interface HomeScreenProps {
  language: Language;
  onCall: () => void;
  onSpeak: () => void;
  onPhoto: () => void;
}

export function HomeScreen({ language, onCall, onSpeak, onPhoto }: HomeScreenProps) {
  return (
    <main className="mx-auto flex min-h-[calc(100vh-84px)] max-w-xl flex-col justify-center gap-6 px-4 py-6">
      <button
        type="button"
        onClick={onCall}
        aria-label={UI_LABELS.call[language]}
        className="sunlight-card flex h-32 w-full items-center justify-between rounded-3xl border-4 border-[#14532D] bg-[#16A34A] px-8 text-white transition hover:bg-[#15803D]"
      >
        <span className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/20">
          <Phone className="h-12 w-12" strokeWidth={2.8} />
        </span>
        <span className="text-4xl font-black tracking-wide">{UI_LABELS.call[language]}</span>
      </button>

      <button
        type="button"
        onClick={onSpeak}
        aria-label={UI_LABELS.speak[language]}
        className="sunlight-card flex h-32 w-full items-center justify-between rounded-3xl border-4 border-[#1E3A8A] bg-[#1D4ED8] px-8 text-white transition hover:bg-[#1E40AF]"
      >
        <span className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/20">
          <Mic className="h-12 w-12" strokeWidth={2.8} />
        </span>
        <span className="text-4xl font-black tracking-wide">{UI_LABELS.speak[language]}</span>
      </button>

      <button
        type="button"
        onClick={onPhoto}
        aria-label={UI_LABELS.photo[language]}
        className="sunlight-card flex h-32 w-full items-center justify-between rounded-3xl border-4 border-[#92400E] bg-[#D97706] px-8 text-white transition hover:bg-[#B45309]"
      >
        <span className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/20">
          <Camera className="h-12 w-12" strokeWidth={2.8} />
        </span>
        <span className="text-4xl font-black tracking-wide">{UI_LABELS.photo[language]}</span>
      </button>
    </main>
  );
}
