import { Check, HelpCircle, Mic, X } from "lucide-react";
import { UI_LABELS } from "../i18n";
import type { Language, QuestionItem } from "../types";

interface QuestionScreenProps {
  language: Language;
  question: QuestionItem;
  isListening: boolean;
  onAnswer: (answer: "yes" | "no" | "skip") => void;
  onListen: () => void;
}

export function QuestionScreen({
  language,
  question,
  isListening,
  onAnswer,
  onListen,
}: QuestionScreenProps) {
  return (
    <main className="mx-auto flex max-w-xl flex-col gap-4 px-4 py-4">
      <div className="flex items-center justify-center gap-2">
        {Array.from({ length: Math.max(question.max_steps, question.step) }).map((_, i) => (
          <span
            key={i}
            className={`h-3.5 rounded-full transition-all ${
              i + 1 === question.step
                ? "w-10 bg-[#1D4ED8]"
                : i + 1 < question.step
                  ? "w-4 bg-[#16A34A]"
                  : "w-4 bg-gray-300"
            }`}
          />
        ))}
      </div>

      <div className="sunlight-card overflow-hidden rounded-3xl border-4 border-[#111827] bg-white p-3">
        <img
          src={question.image_url}
          alt=""
          className="mx-auto aspect-square max-h-64 w-full max-w-[260px] rounded-2xl object-cover"
        />
        <p className="mt-3 text-center text-2xl font-black leading-snug text-[#111827]">
          {question.text}
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <button
          type="button"
          onClick={() => onAnswer("yes")}
          aria-label={UI_LABELS.yes[language]}
          className="sunlight-card flex h-28 flex-col items-center justify-center rounded-3xl border-4 border-[#14532D] bg-[#16A34A] text-white"
        >
          <Check className="h-14 w-14" strokeWidth={4} />
          <span className="text-2xl font-black">{UI_LABELS.yes[language]}</span>
        </button>

        <button
          type="button"
          onClick={() => onAnswer("no")}
          aria-label={UI_LABELS.no[language]}
          className="sunlight-card flex h-28 flex-col items-center justify-center rounded-3xl border-4 border-[#7F1D1D] bg-[#DC2626] text-white"
        >
          <X className="h-14 w-14" strokeWidth={4} />
          <span className="text-2xl font-black">{UI_LABELS.no[language]}</span>
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <button
          type="button"
          onClick={onListen}
          className={`sunlight-card flex h-16 items-center justify-center gap-2 rounded-2xl border-4 border-[#1E3A8A] text-lg font-black text-white ${
            isListening ? "bg-[#2563EB] ring-4 ring-blue-300" : "bg-[#1D4ED8]"
          }`}
        >
          <Mic className={`h-7 w-7 ${isListening ? "animate-pulse" : ""}`} strokeWidth={2.8} />
          <span>{UI_LABELS.speak[language]}</span>
        </button>

        <button
          type="button"
          onClick={() => onAnswer("skip")}
          className="sunlight-card flex h-16 items-center justify-center gap-2 rounded-2xl border-4 border-gray-600 bg-gray-200 text-lg font-black text-[#111827]"
        >
          <HelpCircle className="h-7 w-7" strokeWidth={2.6} />
          <span>{UI_LABELS.skip[language]}</span>
        </button>
      </div>
    </main>
  );
}
