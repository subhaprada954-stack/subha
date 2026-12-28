import type { Language, PlantPart } from "./types";

export const KCC_NUMBER = "1800-180-1551";

export const LANG_LOCALE: Record<Language, string> = {
  te: "te-IN",
  hi: "hi-IN",
  en: "en-IN",
};

export const LANG_LABELS: Record<Language, { native: string; sub: string; spoken: string; color: string }> = {
  te: {
    native: "తెలుగు",
    sub: "Telugu",
    spoken: "తెలుగు",
    color: "bg-[#0F766E] hover:bg-[#115E59] border-[#0D5952]",
  },
  hi: {
    native: "हिन्दी",
    sub: "Hindi",
    spoken: "हिन्दी",
    color: "bg-[#C2410C] hover:bg-[#9A3412] border-[#7C2D12]",
  },
  en: {
    native: "English",
    sub: "English",
    spoken: "English",
    color: "bg-[#1D4ED8] hover:bg-[#1E40AF] border-[#1E3A8A]",
  },
};

export const PLANT_PARTS: Array<{
  id: PlantPart;
  image: string;
  label: Record<Language, string>;
}> = [
  { id: "leaf", image: "/images/part_leaf.png", label: { te: "ఆకు", hi: "पत्ता", en: "Leaf" } },
  { id: "stem", image: "/images/part_stem.png", label: { te: "కాండం", hi: "तना", en: "Stem" } },
  { id: "root", image: "/images/part_root.png", label: { te: "వేరు", hi: "जड़", en: "Root" } },
  { id: "boll", image: "/images/part_boll.png", label: { te: "కాయ", hi: "टिंडा", en: "Boll" } },
  { id: "seed", image: "/images/part_seed.png", label: { te: "విత్తనం", hi: "बीज", en: "Seed" } },
  { id: "seedling", image: "/images/part_seedling.png", label: { te: "మొక్క", hi: "नन्हा पौधा", en: "Seedling" } },
];

export const UI_PROMPTS = {
  unlockAudio: {
    en: "Tap the big speaker to start Cotton Sahayak.",
  },
  chooseLanguageIntro: "తెలుగు. हिन्दी. English.",
  homePrompt: {
    te: "నమస్కారం. కాటన్ సహాయక్. కాల్ చేయడానికి ఫోన్ నొక్కండి. మాట్లాడటానికి మైక్ నొక్కండి. ఫోటో తీయడానికి కెమెరా నొక్కండి.",
    hi: "नमस्कार। कॉटन सहायक। कॉल के लिए फोन दबाएँ। बोलने के लिए माइक दबाएँ। फोटो के लिए कैमरा दबाएँ।",
    en: "Welcome to Cotton Sahayak. Tap Call for a phone helpline, Speak to talk, or Photo to show a plant picture.",
  },
  pickPartPrompt: {
    te: "మీ పత్తి మొక్కలో ఏ భాగంలో సమస్య ఉంది? ఆకు, కాండం, వేరు, కాయ, విత్తనం లేదా మొక్క ఫోటోను నొక్కండి లేదా చెప్పండి.",
    hi: "आपके कपास के पौधे के किस हिस्से में समस्या है? पत्ता, तना, जड़, टिंडा, बीज या पौधे की फोटो दबाएँ या बोलें।",
    en: "Which part of your cotton plant has the problem? Tap or say Leaf, Stem, Root, Boll, Seed, or Seedling.",
  },
  cameraPrompt: {
    te: "సమస్య ఉన్న ఆకు లేదా కాయను వెలుగులో స్పష్టంగా చూపించి ఫోటో తీయండి.",
    hi: "खराब पत्ते या टिंडे को धूप में साफ़ दिखाकर फोटो लें।",
    en: "Hold the damaged plant part in bright light and tap the big camera button.",
  },
  confirmPhotoPrompt: {
    te: "ఫోటో స్పష్టంగా ఉందా? పంపడానికి ఆకుపచ్చ టిక్ నొక్కండి. మళ్ళీ తీయడానికి కెమెరా నొక్కండి.",
    hi: "क्या फोटो साफ़ है? भेजने के लिए हरा निशान दबाएँ। फिर से लेने के लिए कैमरा दबाएँ।",
    en: "Is the photo clear? Tap the green tick to check it, or tap retake.",
  },
  thinkingPrompt: {
    te: "దయచేసి ఆగండి. నేను చూస్తున్నాను.",
    hi: "कृपया रुकें। मैं जाँच रहा हूँ।",
    en: "Please wait. I am checking your plant.",
  },
  safetyPrompt: {
    te: "మందు వాడే ముందు ఈ ఆరు భద్రతా నియమాలను తప్పక పాటించండి.",
    hi: "दवाई इस्तेमाल करने से पहले ये छह सुरक्षा नियम ज़रूर मानें।",
    en: "Follow these six safety rules before using any spray.",
  },
  kccCallPrompt: {
    te: "కిసాన్ కాల్ సెంటర్ 1800-180-1551 కు కాల్ చేస్తున్నాము.",
    hi: "किसान कॉल सेंटर 1800-180-1551 पर कॉल कर रहे हैं।",
    en: "Calling Kisan Call Centre 1800-180-1551.",
  },
  yesNoHint: {
    te: "అవును అయితే ఆకుపచ్చ టిక్. కాదు అయితే ఎరుపు క్రాస్ నొక్కండి. లేదా మాట్లాడండి.",
    hi: "हाँ के लिए हरा निशान। नहीं के लिए लाल क्रॉस दबाएँ। या बोलकर बताएँ।",
    en: "Tap the green tick for Yes, the red cross for No, or speak your answer.",
  },
};

export const UI_LABELS = {
  repeat: { te: "మళ్ళీ", hi: "दोहराएँ", en: "Repeat" },
  call: { te: "కాల్", hi: "कॉल", en: "Call" },
  speak: { te: "మాట్లాడండి", hi: "बोलें", en: "Speak" },
  photo: { te: "ఫోటో", hi: "फोटो", en: "Photo" },
  yes: { te: "అవును", hi: "हाँ", en: "Yes" },
  no: { te: "కాదు", hi: "नहीं", en: "No" },
  skip: { te: "తెలియదు", hi: "पता नहीं", en: "Skip" },
  usePhoto: { te: "ఈ ఫోటో వాడండి", hi: "यह फोटो भेजें", en: "Use Photo" },
  retake: { te: "మళ్ళీ తీయండి", hi: "फिर से लें", en: "Retake" },
  pickFile: { te: "గ్యాలరీ", hi: "गैलरी", en: "Gallery" },
  disease: { te: "వ్యాధి", hi: "रोग", en: "DISEASE" },
  pest: { te: "పురుగు", hi: "कीट", en: "PEST" },
  urgencyGreen: { te: "తక్కువ ప్రమాదం", hi: "कम खतरा", en: "LOW" },
  urgencyYellow: { te: "మధ్యస్థ ప్రమాదం", hi: "मध्यम खतरा", en: "MEDIUM" },
  urgencyRed: { te: "అత్యవసరం", hi: "अत्यंत ज़रूरी", en: "URGENT" },
  safetyRules: { te: "భద్రతా నియమాలు", hi: "सुरक्षा नियम", en: "Safety Rules" },
  anotherPhoto: { te: "మరొక ఫోటో", hi: "दूसरी फोटो", en: "New Photo" },
  home: { te: "హోమ్", hi: "होम", en: "Home" },
  listening: { te: "వింటున్నాను...", hi: "सुन रहा हूँ...", en: "Listening..." },
  thinking: { te: "ఆలోచిస్తున్నాను...", hi: "सोच रहा हूँ...", en: "Thinking..." },
  speaking: { te: "చెబుతున్నాను...", hi: "बोल रहा हूँ...", en: "Speaking..." },
  expertDosageTitle: {
    te: "మోతాదు కోసం అధికారిని అడగండి",
    hi: "मात्रा के लिए अधिकारी से पूछें",
    en: "Ask Expert For Dose",
  },
  callExpert: {
    te: "1800-180-1551",
    hi: "1800-180-1551",
    en: "1800-180-1551",
  },
  tapToStart: {
    te: "వినడానికి నొక్కండి",
    hi: "सुनने के लिए दबाएँ",
    en: "Tap to Listen",
  },
  step: { te: "దశ", hi: "कदम", en: "STEP" },
};

export const VOICE_WORDS = {
  yes: ["yes", "yeah", "yep", "haan", "ha", "ji", "avunu", "ounu", "అవును", "हाँ", "हां"],
  no: ["no", "nope", "nah", "nahi", "nahin", "kadu", "kaadu", "ledu", "కాదు", "లేదు", "नहीं"],
  call: ["call", "phone", "helpline", "కాల్", "ఫోన్", "कॉल", "फोन"],
  speak: ["speak", "talk", "mic", "voice", "మాట్లాడు", "बोल", "माइक"],
  photo: ["photo", "camera", "picture", "ఫోటో", "కెమెరా", "फोटो", "कैमरा"],
  parts: {
    leaf: ["leaf", "leaves", "aaku", "patta", "patte", "ఆకు", "पत्ता", "पत्ते"],
    stem: ["stem", "stalk", "kandam", "kaandam", "tana", "కాండం", "तना"],
    root: ["root", "roots", "veru", "jad", "వేరు", "जड़"],
    boll: ["boll", "pod", "fruit", "kaya", "kaaya", "tinda", "కాయ", "टिंडा"],
    seed: ["seed", "seeds", "vithanam", "beej", "విత్తనం", "बीज"],
    seedling: ["seedling", "sprout", "mokka", "naaru", "paudha", "మొక్క", "నారు", "पौधा"],
  } as Record<PlantPart, string[]>,
};
