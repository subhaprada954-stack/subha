import { ShieldAlert, Volume2, X } from "lucide-react";
import { UI_LABELS } from "../i18n";
import type { ActionStepView, Language } from "../types";

interface SafetyChecklistModalProps {
  language: Language;
  items: ActionStepView[];
  activeIdx: number | null;
  onSpeakOne: (item: ActionStepView, idx: number) => void;
  onSpeakAll: () => void;
  onClose: () => void;
}

export function SafetyChecklistModal({
  language,
  items,
  activeIdx,
  onSpeakOne,
  onSpeakAll,
  onClose,
}: SafetyChecklistModalProps) {
  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/70 p-3">
      <div className="flex max-h-[92vh] w-full max-w-xl flex-col overflow-hidden rounded-3xl border-4 border-[#DC2626] bg-[#FFFBEB] shadow-2xl">
        <div className="flex items-center justify-between bg-[#DC2626] px-4 py-3 text-white">
          <div className="flex items-center gap-2 text-xl font-black">
            <ShieldAlert className="h-8 w-8" strokeWidth={2.6} />
            <span>{UI_LABELS.safetyRules[language]}</span>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="flex h-12 w-12 items-center justify-center rounded-xl bg-white/20 text-white"
          >
            <X className="h-7 w-7" strokeWidth={3} />
          </button>
        </div>

        <div className="overflow-y-auto p-4">
          <button
            type="button"
            onClick={onSpeakAll}
            className="sunlight-card mb-4 flex h-16 w-full items-center justify-center gap-3 rounded-2xl border-2 border-[#92400E] bg-[#D97706] text-xl font-black text-white"
          >
            <Volume2 className="h-8 w-8" strokeWidth={2.6} />
            <span>{UI_LABELS.repeat[language]}</span>
          </button>

          <div className="grid grid-cols-2 gap-3">
            {items.map((item, idx) => (
              <button
                key={item.step_number}
                type="button"
                onClick={() => onSpeakOne(item, idx)}
                className={`sunlight-card flex flex-col items-center rounded-2xl border-4 bg-white p-2.5 text-center transition ${
                  activeIdx === idx ? "border-[#DC2626] ring-4 ring-red-300" : "border-[#F59E0B]"
                }`}
              >
                <img
                  src={item.image_url}
                  alt=""
                  className="aspect-square w-full rounded-xl object-cover"
                />
                <span className="mt-2 line-clamp-3 text-sm font-extrabold text-[#111827]">
                  {item.spoken_text}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
