from __future__ import annotations

from ..schemas import ConfidenceTier, Language, PlantPart

KCC_NUMBER = "1800-180-1551"

CONFIDENCE_SPOKEN: dict[ConfidenceTier, dict[Language, str]] = {
    "high": {
        "te": "ఈ సమస్య గురించి నేను చాలా ఖచ్చితంగా ఉన్నాను.",
        "hi": "मैं इस समस्या के बारे में काफी पक्का हूँ।",
        "en": "I am very sure about this problem.",
    },
    "medium": {
        "te": "ఇది ఈ సమస్యలా కనిపిస్తోంది. కానీ నిపుణుడిని అడగడం మంచిది.",
        "hi": "यह इस समस्या जैसा लग रहा है। फिर भी विशेषज्ञ से पूछना अच्छा होगा।",
        "en": "This looks like this problem, though checking with an expert is good.",
    },
    "low": {
        "te": "నేను ఖచ్చితంగా చెప్పలేకపోతున్నాను. దయచేసి మరొక స్పష్టమైన ఫోటో తీయండి లేదా నిపుణుడికి కాల్ చేయండి.",
        "hi": "मैं पक्का नहीं कह सकता। कृपया एक और साफ़ फोटो लें या विशेषज्ञ को कॉल करें।",
        "en": "I am not sure. Please take another clear photo or call the expert.",
    },
}

URGENCY_SPOKEN: dict[str, dict[Language, str]] = {
    "green": {
        "te": "ప్రమాదం తక్కువగా ఉంది. పంటను రోజూ గమనించండి.",
        "hi": "खतरा कम है। फसल पर रोज़ नज़र रखें।",
        "en": "Low urgency. Keep watching the crop.",
    },
    "yellow": {
        "te": "మధ్యస్థ ప్రమాదం. త్వరలో చర్య తీసుకోండి.",
        "hi": "मध्यम खतरा। जल्दी कदम उठाएँ।",
        "en": "Medium urgency. Take action soon.",
    },
    "red": {
        "te": "అత్యవసర సమస్య! వెంటనే చర్య తీసుకోండి మరియు వ్యవసాయ నిపుణుడికి కాల్ చేయండి.",
        "hi": "अत्यंत ज़रूरी समस्या! तुरंत कदम उठाएँ और कृषि विशेषज्ञ को कॉल करें।",
        "en": "Urgent problem! Act right away and call the expert.",
    },
}

TYPE_SPOKEN: dict[str, dict[Language, str]] = {
    "disease": {
        "te": "ఇది పంట వ్యాధి.",
        "hi": "यह फसल का रोग है।",
        "en": "This is a plant disease.",
    },
    "pest": {
        "te": "ఇది పురుగు దాడి.",
        "hi": "यह कीट हमला है।",
        "en": "This is a pest attack.",
    },
}

DOSAGE_WITHHELD_PROMPT: dict[Language, str] = {
    "te": "మందు మోతాదు కోసం దయచేసి కిసాన్ కాల్ సెంటర్ 1800-180-1551 కు కాల్ చేసి వ్యవసాయ అధికారిని అడగండి.",
    "hi": "दवाई की सही मात्रा के लिए कृपया किसान कॉल सेंटर 1800-180-1551 पर कॉल करके कृषि अधिकारी से पूछें।",
    "en": "For the exact dose, please call Kisan Call Centre 1800-180-1551 and ask the agricultural officer.",
}

SAFETY_INTRO: dict[Language, str] = {
    "te": "మందు వాడే ముందు ఈ భద్రతా నియమాలను తప్పక పాటించండి.",
    "hi": "दवाई इस्तेमाल करने से पहले ये सुरक्षा नियम ज़रूर मानें।",
    "en": "Before using any spray, follow these safety steps carefully.",
}

UNKNOWN_RESULT_NAME: dict[Language, str] = {
    "te": "స్పష్టంగా గుర్తించలేకపోయాము",
    "hi": "साफ़ पहचान नहीं हो सकी",
    "en": "Could not identify clearly",
}

UNKNOWN_RESULT_SUMMARY: dict[Language, str] = {
    "te": "దయచేసి దగ్గర నుండి మరొక స్పష్టమైన ఫోటో తీయండి లేదా 1800-180-1551 కు కాల్ చేయండి.",
    "hi": "कृपया पास से एक और साफ़ फोटो लें या 1800-180-1551 पर कॉल करें।",
    "en": "Please take another close, clear photo in sunlight, or call 1800-180-1551 for help.",
}

PLANT_PART_NAMES: dict[PlantPart, dict[Language, str]] = {
    "leaf": {"te": "ఆకు", "hi": "पत्ता", "en": "Leaf"},
    "stem": {"te": "కాండం", "hi": "तना", "en": "Stem"},
    "root": {"te": "వేరు", "hi": "जड़", "en": "Root"},
    "boll": {"te": "కాయ", "hi": "टिंडा", "en": "Boll"},
    "seed": {"te": "విత్తనం", "hi": "बीज", "en": "Seed"},
    "seedling": {"te": "మొక్క", "hi": "नन्हा पौधा", "en": "Seedling"},
}

IVR_PROMPTS: dict[str, dict[Language, str]] = {
    "welcome_multilingual": {
        "en": (
            "Namaskaram. Cotton Sahayak. "
            "Telugu kosam 1 nokkandi. "
            "Hindi ke liye 2 dabayein. "
            "For English, press 3."
        ),
        "te": (
            "నమస్కారం. కాటన్ సహాయక్. "
            "తెలుగు కోసం 1 నొక్కండి. "
            "హిందీ కోసం 2 నొక్కండి. "
            "ఇంగ్లీష్ కోసం 3 నొక్కండి."
        ),
        "hi": (
            "नमस्कार। कॉटन सहायक। "
            "तेलुगु के लिए 1 दबाएँ। "
            "हिन्दी के लिए 2 दबाएँ। "
            "अंग्रेज़ी के लिए 3 दबाएँ।"
        ),
    },
    "ask_part": {
        "te": (
            "మీ పత్తి మొక్కలో ఏ భాగంలో సమస్య ఉంది? "
            "ఆకు కోసం 1, కాండం కోసం 2, వేరు కోసం 3, "
            "కాయ కోసం 4, విత్తనం కోసం 5, నారుమొక్క కోసం 6 నొక్కండి. "
            "లేదా నిపుణుడి కోసం 0 నొక్కండి."
        ),
        "hi": (
            "आपके कपास के पौधे के किस हिस्से में समस्या है? "
            "पत्ते के लिए 1, तने के लिए 2, जड़ के लिए 3, "
            "टिंडे के लिए 4, बीज के लिए 5, नन्हे पौधे के लिए 6 दबाएँ। "
            "विशेषज्ञ के लिए 0 दबाएँ।"
        ),
        "en": (
            "Which part of your cotton plant has the problem? "
            "Press 1 for leaf, 2 for stem, 3 for root, "
            "4 for boll, 5 for seed, or 6 for seedling. "
            "Press 0 to speak to an expert."
        ),
    },
    "yes_no_hint": {
        "te": "అవును కోసం 1 నొక్కండి. కాదు కోసం 2 నొక్కండి. మళ్ళీ వినడానికి 9 నొక్కండి.",
        "hi": "हाँ के लिए 1 दबाएँ। नहीं के लिए 2 दबाएँ। फिर से सुनने के लिए 9 दबाएँ।",
        "en": "Press 1 for Yes, 2 for No, or 9 to repeat.",
    },
    "escalate_transfer": {
        "te": f"మిమ్మల్ని కిసాన్ కాల్ సెంటర్ {KCC_NUMBER} నిపుణులతో కలుపుతున్నాము. దయచేసి లైన్‌లో ఉండండి.",
        "hi": f"आपको किसान कॉल सेंटर {KCC_NUMBER} के विशेषज्ञ से जोड़ रहे हैं। कृपया लाइन पर रहें।",
        "en": f"Connecting you to a Kisan Call Centre expert at {KCC_NUMBER}. Please stay on the line.",
    },
    "after_result": {
        "te": "మళ్ళీ వినడానికి 9 నొక్కండి. కొత్త సమస్య కోసం 1 నొక్కండి. నిపుణుడితో మాట్లాడటానికి 0 నొక్కండి.",
        "hi": "फिर से सुनने के लिए 9 दबाएँ। नई समस्या के लिए 1 दबाएँ। विशेषज्ञ से बात करने के लिए 0 दबाएँ।",
        "en": "Press 9 to repeat, 1 for a new problem, or 0 to call the Kisan Call Centre expert.",
    },
    "did_not_understand": {
        "te": "క్షమించండి, నాకు అర్థం కాలేదు. మళ్ళీ ప్రయత్నించండి.",
        "hi": "माफ़ करें, मैं समझ नहीं पाया। फिर से कोशिश करें।",
        "en": "Sorry, I did not understand. Please try again.",
    },
}

VOICE_YES_WORDS = {"yes", "yeah", "yep", "haan", "ha", "ji", "avunu", "ounu", "1", "true", "అవును", "हाँ", "हां"}
VOICE_NO_WORDS = {"no", "nope", "nah", "nahi", "nahin", "kadu", "kaadu", "ledu", "2", "false", "కాదు", "లేదు", "नहीं"}
VOICE_EXPERT_WORDS = {"expert", "doctor", "officer", "call", "help", "kcc", "0", "నిపుణుడు", "विशेषज्ञ", "मदद"}
VOICE_REPEAT_WORDS = {"repeat", "again", "malli", "phir", "9", "మళ్ళీ", "फिर"}

VOICE_PART_KEYWORDS: dict[PlantPart, set[str]] = {
    "leaf": {"leaf", "leaves", "aaku", "aku", "patta", "patte", "patti", "ఆకు", "पत्ता", "पत्ते", "1"},
    "stem": {"stem", "stalk", "kaandam", "kandam", "tana", "కాండం", "तना", "2"},
    "root": {"root", "roots", "veru", "verlu", "jad", "jadh", "వేరు", "जड़", "3"},
    "boll": {"boll", "bolls", "fruit", "pod", "kaaya", "kaya", "tinda", "కాయ", "टिंडा", "4"},
    "seed": {"seed", "seeds", "vitthanam", "vithanam", "beej", "bij", "విత్తనం", "बीज", "5"},
    "seedling": {"seedling", "sprout", "baby", "mokka", "naaru", "paudha", "మొక్క", "నారు", "पौधा", "6"},
}
