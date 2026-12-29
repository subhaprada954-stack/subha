import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, ShieldAlert, Volume2, X } from "lucide-react";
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
  const [selectedIdx, setSelectedIdx] = useState(0);

  // Follow the auto-spoken step index while sequential playback runs.
  useEffect(() => {
    if (activeIdx !== null && activeIdx >= 0 && activeIdx < items.length) {
      setSelectedIdx(activeIdx);
    }
  }, [activeIdx, items.length]);

  const current = items[selectedIdx] || items[0];

  function goTo(next: number) {
    const clamped = Math.max(0, Math.min(items.length - 1, next));
    setSelectedIdx(clamped);
    const item = items[clamped];
    if (item) onSpeakOne(item, clamped);
  }

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/75 p-3">
      <div
        role="dialog"
        aria-modal="true"
        aria-label={UI_LABELS.safetyRules[language]}
        className="flex max-h-[94vh] w-full max-w-xl flex-col overflow-hidden rounded-3xl border-4 border-[#DC2626] bg-[#FFFBEB] shadow-2xl"
      >
        <div className="flex items-center justify-between bg-[#DC2626] px-4 py-3 text-white">
          <div className="flex items-center gap-2 text-xl font-black">
            <ShieldAlert className="h-8 w-8 shrink-0" strokeWidth={2.8} />
            <span>
              {UI_LABELS.safetyRules[language]} ({selectedIdx + 1}/{items.length})
            </span>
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
          {current && (
            <div className="sunlight-card rounded-3xl border-4 border-[#DC2626] bg-white p-3">
              <img
                src={current.image_url}
                alt=""
                className="mx-auto aspect-square max-h-56 w-full max-w-[224px] rounded-2xl object-contain"
              />
              <p className="mt-3 text-center text-2xl font-black leading-snug text-[#111827]">
                {current.spoken_text}
              </p>

              <div className="mt-4 grid grid-cols-3 gap-3">
                <button
                  type="button"
                  disabled={selectedIdx === 0}
                  onClick={() => goTo(selectedIdx - 1)}
                  aria-label="Previous safety rule"
                  className="flex h-16 items-center justify-center rounded-2xl border-2 border-[#111827] bg-gray-100 text-[#111827] disabled:opacity-35"
                >
                  <ChevronLeft className="h-9 w-9" strokeWidth={3} />
                </button>
                <button
                  type="button"
                  onClick={onSpeakAll}
                  aria-label={UI_LABELS.repeat[language]}
                  className="flex h-16 items-center justify-center rounded-2xl border-2 border-[#92400E] bg-[#D97706] text-white"
                >
                  <Volume2 className="h-9 w-9" strokeWidth={2.8} />
                </button>
                <button
                  type="button"
                  disabled={selectedIdx === items.length - 1}
                  onClick={() => goTo(selectedIdx + 1)}
                  aria-label="Next safety rule"
                  className="flex h-16 items-center justify-center rounded-2xl border-2 border-[#7F1D1D] bg-[#DC2626] text-white disabled:opacity-35"
                >
                  <ChevronRight className="h-9 w-9" strokeWidth={3} />
                </button>
              </div>
            </div>
          )}

          {/* Quick-tap pictorial strip of all 6 safety icons */}
          <div className="mt-4 grid grid-cols-6 gap-2">
            {items.map((item, idx) => {
              const isActive = idx === selectedIdx || activeIdx === idx;
              return (
                <button
                  key={item.step_number}
                  type="button"
                  onClick={() => goTo(idx)}
                  aria-label={`${UI_LABELS.step[language]} ${idx + 1}`}
                  className={`overflow-hidden rounded-xl border-3 bg-white p-1 transition ${
                    isActive ? "border-[#DC2626] ring-4 ring-red-300" : "border-amber-300 opacity-80"
                  }`}
                >
                  <img
                    src={item.image_url}
                    alt=""
                    className="aspect-square w-full rounded-lg object-cover"
                  />
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
