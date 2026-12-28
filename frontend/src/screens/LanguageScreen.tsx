import { Volume2 } from "lucide-react";
import { LANG_LABELS } from "../i18n";
import type { Language } from "../types";

interface LanguageScreenProps {
  highlighted: Language | null;
  onSelect: (lang: Language) => void;
}

const ORDER: Language[] = ["te", "hi", "en"];

export function LanguageScreen({ highlighted, onSelect }: LanguageScreenProps) {
  return (
    <main className="mx-auto flex min-h-[calc(100vh-84px)] max-w-xl flex-col justify-center gap-5 px-4 py-6">
      <div className="mb-2 flex items-center justify-center gap-3 text-center">
        <span className="flex h-16 w-16 items-center justify-center rounded-full bg-[#14532D] text-white shadow-lg">
          <Volume2 className="h-9 w-9 animate-pulse" strokeWidth={2.5} />
        </span>
      </div>

      {ORDER.map((lang) => {
        const meta = LANG_LABELS[lang];
        const isActive = highlighted === lang;
        return (
          <button
            key={lang}
            type="button"
            onClick={() => onSelect(lang)}
            className={`sunlight-card flex h-28 w-full items-center justify-between rounded-3xl border-4 px-7 text-white transition ${meta.color} ${
              isActive ? "scale-[1.03] ring-8 ring-amber-300" : ""
            }`}
          >
            <span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white/20">
              <Volume2 className="h-10 w-10" strokeWidth={2.6} />
            </span>
            <span className="text-right">
              <span className="block text-4xl font-black tracking-tight">{meta.native}</span>
              {lang !== "en" && (
                <span className="block text-lg font-bold text-white/90">{meta.sub}</span>
              )}
            </span>
          </button>
        );
      })}
    </main>
  );
}
