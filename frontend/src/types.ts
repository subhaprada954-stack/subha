export type Language = "te" | "hi" | "en";
export type PlantPart = "leaf" | "stem" | "root" | "boll" | "seed" | "seedling";
export type UrgencyLevel = "green" | "yellow" | "red";
export type ConfidenceTier = "high" | "medium" | "low";
export type VoiceState = "idle" | "listening" | "thinking" | "speaking";

export interface LocalizedText {
  te: string;
  hi: string;
  en: string;
}

export interface QuestionItem {
  id: string;
  text: string;
  image_url: string;
  entry_id: string;
  step: number;
  max_steps: number;
}

export interface ActionStepView {
  step_number: number;
  image_url: string;
  is_safety_step?: boolean;
  spoken_text: string;
}

export interface SafeTreatmentView {
  id: string;
  name: string;
  category: "cultural" | "biological" | "chemical";
  is_chemical: boolean;
  dosage_display: string | null;
  dosage_withheld_for_review: boolean;
  needs_expert_review: boolean;
  spoken_text: string;
  expert_review_prompt: string | null;
}

export interface SafeDiagnosisResult {
  session_id: string;
  entry_id: string | null;
  type: "disease" | "pest" | null;
  name: string;
  summary: string;
  urgency: UrgencyLevel;
  confidence_tier: ConfidenceTier;
  confidence_spoken: string;
  photo_url: string;
  plant_part: PlantPart | null;
  needs_another_photo: boolean;
  should_escalate: boolean;
  escalation_reason: string | null;
  requires_safety_warning: boolean;
  action_steps: ActionStepView[];
  treatments: SafeTreatmentView[];
  safety_checklist: ActionStepView[];
  full_spoken_script: string;
  kcc_number: string;
  mode: "mock" | "live";
  redacted_dosage_count: number;
}

export interface CallSimReply {
  session_id: string;
  stage: string;
  language: Language;
  spoken_text: string;
  should_transfer: boolean;
  transfer_number: string | null;
  options: Array<{ dtmf: string; label: string }> | null;
  result: SafeDiagnosisResult | null;
}

export interface KbEntry {
  id: string;
  type: "disease" | "pest";
  stage: string[];
  plant_parts: PlantPart[];
  urgency: UrgencyLevel;
  photo_url: string;
  symptom_clue_photo_url: string;
  name: LocalizedText;
  short_summary: LocalizedText;
  visual_keywords: string[];
  symptom_questions: Array<{
    id: string;
    text: LocalizedText;
    image_url: string;
    weight: number;
  }>;
  action_steps: Array<{
    step_number: number;
    image_url: string;
    is_safety_step: boolean;
    spoken_text: LocalizedText;
  }>;
  treatments: Array<{
    id: string;
    name: LocalizedText;
    category: "cultural" | "biological" | "chemical";
    is_chemical: boolean;
    dosage: string | null;
    needs_expert_review: boolean;
    source_note: string;
    spoken_text: LocalizedText;
  }>;
  escalate_when: string[];
}

export interface KbDoc {
  version: string;
  kcc_number: string;
  updated_at: string;
  safety_checklist: Array<{
    step_number: number;
    image_url: string;
    is_safety_step: boolean;
    spoken_text: LocalizedText;
  }>;
  entries: KbEntry[];
}
