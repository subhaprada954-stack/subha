import { Mic } from "lucide-react";
import { PLANT_PARTS, UI_LABELS } from "../i18n";
import type { Language, PlantPart } from "../types";

interface PlantPartScreenProps {
  language: Language;
  isListening: boolean;
  onSelect: (part: PlantPart) => void;
  onListen: () => void;
}

export function PlantPartScreen({
  language,
  isListening,
  onSelect,
  onListen,
}: PlantPartScreenProps) {
  return (
    <main className="mx-auto flex max-w-xl flex-col gap-4 px-4 py-4">
      <button
        type="button"
        onClick={onListen}
        className={`sunlight-card flex h-16 w-full items-center justify-center gap-3 rounded-2xl border-4 text-xl font-black text-white transition ${
          isListening
            ? "border-[#1E3A8A] bg-[#2563EB] ring-4 ring-blue-300"
            : "border-[#1E3A8A] bg-[#1D4ED8]"
        }`}
      >
        <Mic className={`h-8 w-8 ${isListening ? "animate-pulse" : ""}`} strokeWidth={2.8} />
        <span>{isListening ? UI_LABELS.listening[language] : UI_LABELS.speak[language]}</span>
      </button>

      <div className="grid grid-cols-2 gap-4">
        {PLANT_PARTS.map((part) => (
          <button
            key={part.id}
            type="button"
            onClick={() => onSelect(part.id)}
            className="sunlight-card flex flex-col items-center overflow-hidden rounded-3xl border-4 border-[#14532D] bg-white p-2 transition hover:border-[#16A34A]"
          >
            <img
              src={part.image}
              alt={part.label[language]}
              className="aspect-square w-full rounded-2xl object-cover"
            />
            <span className="py-2 text-2xl font-black text-[#111827]">
              {part.label[language]}
            </span>
          </button>
        ))}
      </div>
    </main>
  );
}
