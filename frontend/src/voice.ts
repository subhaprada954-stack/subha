import { requestBackendTts } from "./api";
import { LANG_LOCALE } from "./i18n";
import type { Language } from "./types";

let activeAudio: HTMLAudioElement | null = null;
let audioUnlocked = false;
let speechRunToken = 0;

export function isAudioUnlocked(): boolean {
  return audioUnlocked;
}

export function unlockBrowserAudio(): boolean {
  audioUnlocked = true;
  try {
    const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (AudioCtx) {
      const ctx = new AudioCtx();
      if (ctx.state === "suspended") {
        void ctx.resume();
      }
      // Short silent tone unlocks mobile/desktop autoplay cleanly
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      gain.gain.value = 0.001;
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.05);
    }
    if ("speechSynthesis" in window) {
      window.speechSynthesis.getVoices();
    }
  } catch {
    // ignore
  }
  return true;
}

export function stopAllSpeech(): void {
  speechRunToken += 1;
  if (activeAudio) {
    try {
      activeAudio.pause();
      activeAudio.currentTime = 0;
    } catch {
      // ignore
    }
    activeAudio = null;
  }
  if ("speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // ignore
    }
  }
}

export interface SpeakCallbacks {
  onStart?: () => void;
  onEnd?: () => void;
  onBlocked?: () => void;
}

export function hasBrowserVoiceForLang(language: Language): boolean {
  if (!("speechSynthesis" in window)) return false;
  const voices = window.speechSynthesis.getVoices();
  if (!voices.length) return true; // Voices may still be loading asynchronously
  return voices.some((v) => v.lang.toLowerCase().startsWith(language));
}

export async function speakText(
  text: string,
  language: Language,
  callbacks?: SpeakCallbacks,
  preferBackendTts = false
): Promise<void> {
  stopAllSpeech();
  const token = speechRunToken;
  const cleaned = text.trim();
  if (!cleaned) {
    callbacks?.onEnd?.();
    return;
  }

  // Use backend MP3 TTS (e.g., gTTS in live mode) when explicitly preferred
  // OR when the browser lacks a local voice pack for Telugu/Hindi.
  const shouldTryBackendTts =
    preferBackendTts || (language !== "en" && !hasBrowserVoiceForLang(language));
  if (shouldTryBackendTts) {
    try {
      const ttsRes = await requestBackendTts(cleaned, language);
      if (token !== speechRunToken) return;
      if (ttsRes.audio_data_url) {
        const audio = new Audio(ttsRes.audio_data_url);
        activeAudio = audio;
        audio.onended = () => {
          if (token === speechRunToken) callbacks?.onEnd?.();
        };
        audio.onerror = () => {
          if (token === speechRunToken) callbacks?.onEnd?.();
        };
        callbacks?.onStart?.();
        try {
          await audio.play();
          return;
        } catch {
          callbacks?.onBlocked?.();
          return;
        }
      }
    } catch {
      // Fall back gracefully to browser Web Speech API
    }
  }

  if (!("speechSynthesis" in window)) {
    callbacks?.onEnd?.();
    return;
  }

  return new Promise<void>((resolve) => {
    try {
      const utter = new SpeechSynthesisUtterance(cleaned);
      const locale = LANG_LOCALE[language];
      utter.lang = locale;
      utter.rate = 0.94;
      utter.pitch = 1.0;

      const voices = window.speechSynthesis.getVoices();
      const exact = voices.find((v) => v.lang.toLowerCase().startsWith(language));
      const india = voices.find((v) => v.lang.toLowerCase().includes("in"));
      if (exact) utter.voice = exact;
      else if (india && language === "en") utter.voice = india;

      let started = false;
      const startTimer = window.setTimeout(() => {
        if (!started && !audioUnlocked && token === speechRunToken) {
          callbacks?.onBlocked?.();
          resolve();
        }
      }, 650);

      utter.onstart = () => {
        started = true;
        audioUnlocked = true;
        window.clearTimeout(startTimer);
        if (token === speechRunToken) callbacks?.onStart?.();
      };
      utter.onend = () => {
        window.clearTimeout(startTimer);
        if (token === speechRunToken) callbacks?.onEnd?.();
        resolve();
      };
      utter.onerror = (ev) => {
        window.clearTimeout(startTimer);
        if (ev.error === "not-allowed" && token === speechRunToken) {
          callbacks?.onBlocked?.();
        } else if (token === speechRunToken) {
          callbacks?.onEnd?.();
        }
        resolve();
      };

      window.speechSynthesis.speak(utter);
    } catch {
      callbacks?.onBlocked?.();
      resolve();
    }
  });
}

export async function speakSequence(
  items: Array<{ text: string; language: Language }>,
  callbacks?: {
    onItemStart?: (idx: number) => void;
    onDone?: () => void;
    onBlocked?: () => void;
  },
  preferBackendTts = false
): Promise<void> {
  stopAllSpeech();
  const token = speechRunToken;
  let blocked = false;
  for (let i = 0; i < items.length; i += 1) {
    if (token !== speechRunToken || blocked) break;
    callbacks?.onItemStart?.(i);
    await speakText(
      items[i].text,
      items[i].language,
      {
        onBlocked: () => {
          blocked = true;
          callbacks?.onBlocked?.();
        },
      },
      preferBackendTts
    );
  }
  if (!blocked && token === speechRunToken) {
    callbacks?.onDone?.();
  }
}

interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  start: () => void;
  stop: () => void;
  onresult: ((ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((ev: { error: string }) => void) | null;
  onend: (() => void) | null;
}

export function isSpeechRecognitionSupported(): boolean {
  const w = window as unknown as {
    SpeechRecognition?: new () => SpeechRecognitionLike;
    webkitSpeechRecognition?: new () => SpeechRecognitionLike;
  };
  return Boolean(w.SpeechRecognition || w.webkitSpeechRecognition);
}

export function listenOnce(
  language: Language,
  handlers: {
    onStart?: () => void;
    onResult: (transcript: string) => void;
    onError?: (err: string) => void;
    onEnd?: () => void;
  }
): () => void {
  const w = window as unknown as {
    SpeechRecognition?: new () => SpeechRecognitionLike;
    webkitSpeechRecognition?: new () => SpeechRecognitionLike;
  };
  const Ctor = w.SpeechRecognition || w.webkitSpeechRecognition;
  if (!Ctor) {
    handlers.onError?.("unsupported");
    handlers.onEnd?.();
    return () => {};
  }

  stopAllSpeech();
  const rec = new Ctor();
  rec.lang = LANG_LOCALE[language];
  rec.interimResults = false;
  rec.maxAlternatives = 1;

  let finished = false;
  const finish = () => {
    if (!finished) {
      finished = true;
      handlers.onEnd?.();
    }
  };

  rec.onresult = (ev) => {
    const transcript = ev.results?.[0]?.[0]?.transcript || "";
    handlers.onResult(transcript);
  };
  rec.onerror = (ev) => {
    handlers.onError?.(ev.error || "error");
    finish();
  };
  rec.onend = finish;

  try {
    handlers.onStart?.();
    rec.start();
  } catch {
    handlers.onError?.("start_failed");
    finish();
  }

  return () => {
    try {
      rec.stop();
    } catch {
      // ignore
    }
    finish();
  };
}
