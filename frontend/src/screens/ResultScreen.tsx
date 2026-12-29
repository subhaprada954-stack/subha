import { useState } from "react";
import {
  AlertTriangle,
  Bug,
  Camera,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Home,
  Leaf,
  PhoneCall,
  ShieldAlert,
  Volume2,
} from "lucide-react";
import { KCC_NUMBER, UI_LABELS } from "../i18n";
import type { Language, SafeDiagnosisResult } from "../types";

interface ResultScreenProps {
  language: Language;
  result: SafeDiagnosisResult;
  onSpeakText: (text: string) => void;
  onOpenSafety: () => void;
  onAnotherPhoto: () => void;
  onHome: () => void;
  onCallKcc: () => void;
}

export function ResultScreen({
  language,
  result,
  onSpeakText,
  onOpenSafety,
  onAnotherPhoto,
  onHome,
  onCallKcc,
}: ResultScreenProps) {
  const [stepIdx, setStepIdx] = useState(0);
  const steps = result.action_steps;
  const activeStep = steps[stepIdx] || steps[0];

  const urgencyMeta =
    result.urgency === "red"
      ? {
          bg: "bg-[#DC2626] border-[#7F1D1D]",
          label: UI_LABELS.urgencyRed[language],
          Icon: AlertTriangle,
        }
      : result.urgency === "yellow"
        ? {
            bg: "bg-[#D97706] border-[#92400E]",
            label: UI_LABELS.urgencyYellow[language],
            Icon: AlertTriangle,
          }
        : {
            bg: "bg-[#16A34A] border-[#14532D]",
            label: UI_LABELS.urgencyGreen[language],
            Icon: CheckCircle2,
          };

  const UrgencyIcon = urgencyMeta.Icon;

  const confidenceDots =
    result.confidence_tier === "high" ? 3 : result.confidence_tier === "medium" ? 2 : 1;

  function goToStep(next: number) {
    const clamped = Math.max(0, Math.min(steps.length - 1, next));
    setStepIdx(clamped);
    const s = steps[clamped];
    if (s) onSpeakText(s.spoken_text);
  }

  return (
    <main className="mx-auto flex max-w-xl flex-col gap-4 px-4 py-4 pb-10">
      {/* Urgency + Disease/Pest Banner */}
      <div className={`flex items-center justify-between rounded-3xl border-4 px-4 py-3 text-white shadow-lg ${urgencyMeta.bg}`}>
        <div className="flex items-center gap-3">
          <UrgencyIcon className="h-10 w-10 shrink-0" strokeWidth={2.8} />
          <span className="text-2xl font-black tracking-wide">{urgencyMeta.label}</span>
        </div>

        {result.type && (
          <div className="flex items-center gap-1.5 rounded-2xl bg-white px-3 py-1.5 text-base font-black text-[#111827]">
            {result.type === "pest" ? (
              <>
                <Bug className="h-6 w-6 text-[#DC2626]" strokeWidth={2.6} />
                <span>{UI_LABELS.pest[language]}</span>
              </>
            ) : (
              <>
                <Leaf className="h-6 w-6 text-[#15803D]" strokeWidth={2.6} />
                <span>{UI_LABELS.disease[language]}</span>
              </>
            )}
          </div>
        )}
      </div>

      {/* Disease / Pest Photo + Confidence */}
      <div className="sunlight-card overflow-hidden rounded-3xl border-4 border-[#111827] bg-white p-3">
        <img
          src={result.photo_url}
          alt={result.name}
          className="mx-auto aspect-square max-h-60 w-full max-w-[260px] rounded-2xl object-cover shadow"
        />
        <h1 className="mt-3 text-center text-2xl font-black text-[#111827]">
          {result.name}
        </h1>
        <div className="mt-2 flex items-center justify-center gap-2">
          {[1, 2, 3].map((dot) => (
            <span
              key={dot}
              className={`h-4 w-4 rounded-full border-2 border-[#111827] ${
                dot <= confidenceDots ? "bg-[#16A34A]" : "bg-gray-200"
              }`}
            />
          ))}
        </div>
        <button
          type="button"
          onClick={() => onSpeakText(`${result.name}. ${result.confidence_spoken} ${result.summary}`)}
          className="mt-2 flex w-full items-center justify-center gap-2 rounded-2xl bg-[#EFF6FF] px-3 py-2 text-center text-base font-extrabold text-[#1E3A8A]"
        >
          <Volume2 className="h-5 w-5 shrink-0" strokeWidth={2.6} />
          <span>{result.confidence_spoken}</span>
        </button>
      </div>

      {/* One-Picture-Per-Step Carousel */}
      {activeStep && (
        <div className="sunlight-card rounded-3xl border-4 border-[#14532D] bg-white p-3">
          <div className="mb-2 flex items-center justify-between px-1">
            <span className="rounded-full bg-[#14532D] px-3 py-1 text-sm font-black text-white">
              {UI_LABELS.step[language]} {stepIdx + 1} / {steps.length}
            </span>
            <button
              type="button"
              onClick={() => onSpeakText(activeStep.spoken_text)}
              className="flex h-11 w-11 items-center justify-center rounded-full bg-[#1D4ED8] text-white"
              aria-label={UI_LABELS.repeat[language]}
            >
              <Volume2 className="h-6 w-6" strokeWidth={2.6} />
            </button>
          </div>

          <img
            src={activeStep.image_url}
            alt=""
            className="mx-auto h-44 w-44 rounded-2xl object-contain"
          />
          <p className="mt-2 text-center text-xl font-black leading-snug text-[#111827]">
            {activeStep.spoken_text}
          </p>

          {steps.length > 1 && (
            <div className="mt-3 grid grid-cols-2 gap-3">
              <button
                type="button"
                disabled={stepIdx === 0}
                onClick={() => goToStep(stepIdx - 1)}
                className="flex h-14 items-center justify-center rounded-2xl border-2 border-[#111827] bg-gray-100 text-[#111827] disabled:opacity-35"
                aria-label="Previous step"
              >
                <ChevronLeft className="h-9 w-9" strokeWidth={3} />
              </button>
              <button
                type="button"
                disabled={stepIdx === steps.length - 1}
                onClick={() => goToStep(stepIdx + 1)}
                className="flex h-14 items-center justify-center rounded-2xl border-2 border-[#14532D] bg-[#16A34A] text-white disabled:opacity-35"
                aria-label="Next step"
              >
                <ChevronRight className="h-9 w-9" strokeWidth={3} />
              </button>
            </div>
          )}
        </div>
      )}

      {/* Withheld Dosage Shield (Never reads unverified doses) */}
      {result.redacted_dosage_count > 0 && (
        <a
          href={`tel:${KCC_NUMBER.replace(/-/g, "")}`}
          onClick={onCallKcc}
          className="sunlight-card flex items-center gap-3 rounded-3xl border-4 border-[#92400E] bg-[#FEF3C7] p-4 text-[#78350F]"
        >
          <ShieldAlert className="h-12 w-12 shrink-0 text-[#B45309]" strokeWidth={2.6} />
          <div className="flex-1">
            <div className="text-lg font-black">{UI_LABELS.expertDosageTitle[language]}</div>
            <div className="text-base font-extrabold">{KCC_NUMBER}</div>
          </div>
          <PhoneCall className="h-8 w-8 shrink-0 text-[#15803D]" strokeWidth={2.8} />
        </a>
      )}

      {/* Pictorial Pesticide Safety Button */}
      {result.requires_safety_warning && (
        <button
          type="button"
          onClick={onOpenSafety}
          className="sunlight-card flex h-20 w-full items-center justify-center gap-3 rounded-3xl border-4 border-[#7F1D1D] bg-[#DC2626] text-2xl font-black text-white"
        >
          <ShieldAlert className="h-9 w-9" strokeWidth={2.8} />
          <span>{UI_LABELS.safetyRules[language]}</span>
        </button>
      )}

      {/* Action Footer */}
      <div className="grid grid-cols-2 gap-3">
        <button
          type="button"
          onClick={onAnotherPhoto}
          className="sunlight-card flex h-18 items-center justify-center gap-2 rounded-2xl border-4 border-[#92400E] bg-[#D97706] text-lg font-black text-white"
        >
          <Camera className="h-7 w-7" strokeWidth={2.6} />
          <span>{UI_LABELS.anotherPhoto[language]}</span>
        </button>

        <button
          type="button"
          onClick={onHome}
          className="sunlight-card flex h-18 items-center justify-center gap-2 rounded-2xl border-4 border-[#14532D] bg-[#16A34A] text-lg font-black text-white"
        >
          <Home className="h-7 w-7" strokeWidth={2.6} />
          <span>{UI_LABELS.home[language]}</span>
        </button>
      </div>
    </main>
  );
}
