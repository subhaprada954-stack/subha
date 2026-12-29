import { useEffect, useRef, useState } from "react";
import { LayoutDashboard } from "lucide-react";
import { answerQa, diagnosePhoto, fetchHealth, logEscalation, startQa } from "./api";
import { SafetyChecklistModal } from "./components/SafetyChecklistModal";
import { TopBar } from "./components/TopBar";
import { UnlockOverlay } from "./components/UnlockOverlay";
import { VoiceIndicator } from "./components/VoiceIndicator";
import { LANG_LABELS, UI_PROMPTS, VOICE_WORDS } from "./i18n";
import { CallSimulatorScreen } from "./screens/CallSimulatorScreen";
import { CameraScreen } from "./screens/CameraScreen";
import { HomeScreen } from "./screens/HomeScreen";
import { LanguageScreen } from "./screens/LanguageScreen";
import { PlantPartScreen } from "./screens/PlantPartScreen";
import { QuestionScreen } from "./screens/QuestionScreen";
import { ResultScreen } from "./screens/ResultScreen";
import { StaffDashboard } from "./staff/StaffDashboard";
import type {
  Language,
  PlantPart,
  QuestionItem,
  SafeDiagnosisResult,
  VoiceState,
} from "./types";
import {
  listenOnce,
  speakSequence,
  speakText,
  stopAllSpeech,
  unlockBrowserAudio,
} from "./voice";

type Screen = "language" | "home" | "part" | "qa" | "camera" | "result" | "call_sim" | "staff";

export default function App() {
  const [screen, setScreen] = useState<Screen>(() =>
    window.location.pathname.startsWith("/staff") ? "staff" : "language"
  );
  const [audioUnlocked, setAudioUnlocked] = useState(false);
  const [showUnlock, setShowUnlock] = useState(false);
  const [language, setLanguage] = useState<Language>("en");
  const [langHighlight, setLangHighlight] = useState<Language | null>(null);
  const [voiceState, setVoiceState] = useState<VoiceState>("idle");
  const [preferBackendTts, setPreferBackendTts] = useState(false);

  const [sessionId, setSessionId] = useState<string>("cs-web");
  const [plantPart, setPlantPart] = useState<PlantPart | null>(null);
  const [question, setQuestion] = useState<QuestionItem | null>(null);
  const [answers, setAnswers] = useState<Record<string, "yes" | "no" | "skip">>({});
  const [result, setResult] = useState<SafeDiagnosisResult | null>(null);

  const [safetyOpen, setSafetyOpen] = useState(false);
  const [safetyActiveIdx, setSafetyActiveIdx] = useState<number | null>(null);

  const lastPromptRef = useRef<{ text: string; lang: Language }>({
    text: UI_PROMPTS.chooseLanguageIntro,
    lang: "en",
  });
  const stopListenRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    fetchHealth()
      .then((h) => {
        setPreferBackendTts(h.mode === "live" && h.tts_provider === "gtts");
      })
      .catch(() => {
        // Offline-friendly fallback
      });
  }, []);

  function navigate(next: Screen) {
    stopAllSpeech();
    stopListenRef.current?.();
    setVoiceState("idle");
    setScreen(next);
    if (next === "staff") {
      window.history.replaceState({}, "", "/staff");
    } else if (window.location.pathname.startsWith("/staff")) {
      window.history.replaceState({}, "", "/");
    }
  }

  function say(text: string, lang: Language = language, onDone?: () => void) {
    lastPromptRef.current = { text, lang };
    setVoiceState("speaking");
    void speakText(
      text,
      lang,
      {
        onStart: () => {
          setAudioUnlocked(true);
          setShowUnlock(false);
          setVoiceState("speaking");
        },
        onEnd: () => {
          setVoiceState("idle");
          onDone?.();
        },
        onBlocked: () => {
          setVoiceState("idle");
          if (!audioUnlocked) setShowUnlock(true);
        },
      },
      preferBackendTts
    );
  }

  function playLanguageIntro() {
    const order: Language[] = ["te", "hi", "en"];
    setVoiceState("speaking");
    void speakSequence(
      order.map((l) => ({ text: LANG_LABELS[l].spoken, language: l })),
      {
        onItemStart: (idx) => setLangHighlight(order[idx]),
        onDone: () => {
          setLangHighlight(null);
          setVoiceState("idle");
        },
        onBlocked: () => {
          setLangHighlight(null);
          setVoiceState("idle");
          setShowUnlock(true);
        },
      },
      preferBackendTts
    );
  }

  // Attempt auto-speak on Language screen entry
  useEffect(() => {
    if (screen === "language") {
      playLanguageIntro();
    } else if (screen === "home") {
      say(UI_PROMPTS.homePrompt[language], language);
    } else if (screen === "part") {
      say(UI_PROMPTS.pickPartPrompt[language], language);
    } else if (screen === "camera") {
      say(UI_PROMPTS.cameraPrompt[language], language);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [screen]);

  function handleUnlock() {
    unlockBrowserAudio();
    setAudioUnlocked(true);
    setShowUnlock(false);
    if (screen === "language") {
      playLanguageIntro();
    } else {
      say(lastPromptRef.current.text, lastPromptRef.current.lang);
    }
  }

  function handleRepeat() {
    unlockBrowserAudio();
    if (screen === "language") {
      playLanguageIntro();
    } else {
      say(lastPromptRef.current.text, lastPromptRef.current.lang);
    }
  }

  function handleCallKcc() {
    void logEscalation({
      session_id: sessionId,
      reason: "farmer_tapped_kcc_button",
      language,
      channel: screen === "camera" || screen === "result" ? "web_photo" : "web_voice",
    });
    say(UI_PROMPTS.kccCallPrompt[language], language);
  }

  function handleSelectLanguage(lang: Language) {
    unlockBrowserAudio();
    setAudioUnlocked(true);
    setLanguage(lang);
    say(LANG_LABELS[lang].spoken, lang);
    window.setTimeout(() => {
      navigate("home");
    }, 320);
  }

  async function handleSelectPart(part: PlantPart) {
    setPlantPart(part);
    setVoiceState("thinking");
    say(UI_PROMPTS.thinkingPrompt[language], language);
    try {
      const data = await startQa(language, part, sessionId);
      setSessionId(data.session_id);
      setAnswers(data.answers_so_far);
      setQuestion(data.question);
      navigate("qa");
      say(`${data.question.text} ${UI_PROMPTS.yesNoHint[language]}`, language);
    } catch {
      setVoiceState("idle");
      say(UI_PROMPTS.kccCallPrompt[language], language);
    }
  }

  function announceDiagnosisResult(res: SafeDiagnosisResult) {
    setResult(res);
    navigate("result");
    say(res.full_spoken_script, language, () => {
      if (res.requires_safety_warning && res.safety_checklist.length > 0) {
        setSafetyOpen(true);
        speakSafetyAll(res);
      }
    });
  }

  async function handleAnswer(answer: "yes" | "no" | "skip") {
    if (!plantPart || !question) return;
    setVoiceState("thinking");
    say(UI_PROMPTS.thinkingPrompt[language], language);
    try {
      const data = await answerQa({
        session_id: sessionId,
        language,
        plant_part: plantPart,
        question_id: question.id,
        answer,
        answers_so_far: answers,
      });
      setSessionId(data.session_id);
      setAnswers(data.answers_so_far);
      if (data.done && data.result) {
        announceDiagnosisResult(data.result);
      } else if (data.question) {
        setQuestion(data.question);
        say(`${data.question.text} ${UI_PROMPTS.yesNoHint[language]}`, language);
      }
    } catch {
      setVoiceState("idle");
    }
  }

  async function handleConfirmPhoto(file: File, partHint?: PlantPart) {
    setVoiceState("thinking");
    say(UI_PROMPTS.thinkingPrompt[language], language);
    try {
      const res = await diagnosePhoto({
        file,
        language,
        plantPart: partHint || plantPart || "",
        sessionId,
      });
      setSessionId(res.session_id);
      announceDiagnosisResult(res);
    } catch {
      setVoiceState("idle");
      say(UI_PROMPTS.kccCallPrompt[language], language);
    }
  }

  function handleListenForPart() {
    if (voiceState === "listening") {
      stopListenRef.current?.();
      setVoiceState("idle");
      return;
    }
    stopListenRef.current = listenOnce(language, {
      onStart: () => setVoiceState("listening"),
      onResult: (transcript) => {
        const lower = transcript.toLowerCase();
        for (const [partId, words] of Object.entries(VOICE_WORDS.parts)) {
          if (words.some((w) => lower.includes(w.toLowerCase()))) {
            void handleSelectPart(partId as PlantPart);
            return;
          }
        }
        setVoiceState("idle");
        say(UI_PROMPTS.pickPartPrompt[language], language);
      },
      onError: () => setVoiceState("idle"),
      onEnd: () => setVoiceState((prev) => (prev === "listening" ? "idle" : prev)),
    });
  }

  function handleListenForYesNo() {
    if (voiceState === "listening") {
      stopListenRef.current?.();
      setVoiceState("idle");
      return;
    }
    stopListenRef.current = listenOnce(language, {
      onStart: () => setVoiceState("listening"),
      onResult: (transcript) => {
        const lower = transcript.toLowerCase();
        if (VOICE_WORDS.yes.some((w) => lower.includes(w.toLowerCase()))) {
          void handleAnswer("yes");
        } else if (VOICE_WORDS.no.some((w) => lower.includes(w.toLowerCase()))) {
          void handleAnswer("no");
        } else {
          setVoiceState("idle");
          say(UI_PROMPTS.yesNoHint[language], language);
        }
      },
      onError: () => setVoiceState("idle"),
      onEnd: () => setVoiceState((prev) => (prev === "listening" ? "idle" : prev)),
    });
  }

  function openSafetyChecklist() {
    if (!result || result.safety_checklist.length === 0) return;
    setSafetyOpen(true);
    speakSafetyAll(result);
  }

  function speakSafetyAll(res: SafeDiagnosisResult) {
    setVoiceState("speaking");
    const items = [
      { text: UI_PROMPTS.safetyPrompt[language], language },
      ...res.safety_checklist.map((item) => ({ text: item.spoken_text, language })),
    ];
    void speakSequence(
      items,
      {
        onItemStart: (idx) => setSafetyActiveIdx(idx > 0 ? idx - 1 : null),
        onDone: () => {
          setSafetyActiveIdx(null);
          setVoiceState("idle");
        },
      },
      preferBackendTts
    );
  }

  if (screen === "staff") {
    return <StaffDashboard onBackToFarmer={() => navigate("home")} />;
  }

  const backAction = () => {
    if (screen === "home") navigate("language");
    else if (screen === "part" || screen === "camera" || screen === "call_sim") navigate("home");
    else if (screen === "qa") navigate("part");
    else if (screen === "result") navigate("home");
  };

  return (
    <div className="min-h-screen bg-[#FFFCF5] text-[#111827]">
      {showUnlock && <UnlockOverlay language={language} onUnlock={handleUnlock} />}

      <TopBar
        language={language}
        showBack={screen !== "language"}
        onBack={backAction}
        onRepeat={handleRepeat}
        onCallKcc={handleCallKcc}
        isSpeaking={voiceState === "speaking"}
      />

      {voiceState !== "idle" && (
        <div className="sticky top-[76px] z-20 px-3 pt-2">
          <VoiceIndicator state={voiceState} language={language} compact />
        </div>
      )}

      {screen === "language" && (
        <LanguageScreen highlighted={langHighlight} onSelect={handleSelectLanguage} />
      )}

      {screen === "home" && (
        <HomeScreen
          language={language}
          onCall={() => navigate("call_sim")}
          onSpeak={() => navigate("part")}
          onPhoto={() => navigate("camera")}
        />
      )}

      {screen === "part" && (
        <PlantPartScreen
          language={language}
          isListening={voiceState === "listening"}
          onSelect={(part) => void handleSelectPart(part)}
          onListen={handleListenForPart}
        />
      )}

      {screen === "qa" && question && (
        <QuestionScreen
          language={language}
          question={question}
          isListening={voiceState === "listening"}
          onAnswer={(ans) => void handleAnswer(ans)}
          onListen={handleListenForYesNo}
        />
      )}

      {screen === "camera" && (
        <CameraScreen
          language={language}
          onConfirmPhoto={(file, partHint) => void handleConfirmPhoto(file, partHint)}
          onPromptChange={(text) => say(text, language)}
        />
      )}

      {screen === "result" && result && (
        <ResultScreen
          language={language}
          result={result}
          onSpeakText={(txt) => say(txt, language)}
          onOpenSafety={openSafetyChecklist}
          onAnotherPhoto={() => navigate("camera")}
          onHome={() => navigate("home")}
          onCallKcc={handleCallKcc}
        />
      )}

      {screen === "call_sim" && (
        <CallSimulatorScreen
          onExit={() => navigate("home")}
          onVoiceStateChange={setVoiceState}
        />
      )}

      {safetyOpen && result && (
        <SafetyChecklistModal
          language={language}
          items={result.safety_checklist}
          activeIdx={safetyActiveIdx}
          onSpeakOne={(item, idx) => {
            setSafetyActiveIdx(idx);
            say(item.spoken_text, language);
          }}
          onSpeakAll={() => speakSafetyAll(result)}
          onClose={() => {
            stopAllSpeech();
            setSafetyOpen(false);
            setSafetyActiveIdx(null);
            setVoiceState("idle");
          }}
        />
      )}

      {/* Subtle staff portal corner icon — out of the farmer's primary flow */}
      <button
        type="button"
        onClick={() => navigate("staff")}
        aria-label="Open staff dashboard"
        title="Staff Dashboard"
        className="fixed bottom-3 right-3 z-10 flex h-10 w-10 items-center justify-center rounded-full border border-slate-300 bg-white/80 text-slate-600 opacity-50 shadow hover:opacity-100"
      >
        <LayoutDashboard className="h-5 w-5" />
      </button>
    </div>
  );
}
