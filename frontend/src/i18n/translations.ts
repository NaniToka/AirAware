import type { NavSection, SupportedLanguage } from "../types/api";

export interface TranslationBundle {
  tagline: string;
  nav: Record<NavSection, string>;
  dashboardGreeting: string;
  dashboardSubtitle: string;
  selectedLocation: string;
  liveAqi: string;
  askQuickLabel: string;
  askQuickPlaceholder: string;
  generatePlan: string;
  useMyLocation: string;
  searchPlaceholder: string;
  languageName: string;
}

export const TRANSLATIONS: Record<SupportedLanguage, TranslationBundle> = {
  en: {
    tagline: "Understand the air. Make smarter choices. Breathe better.",
    nav: {
      overview: "Overview",
      "air-quality": "Air Quality",
      "location-map": "Location Map",
      "daily-planner": "Daily Planner",
      "indoor-air": "Indoor Air",
      "sustainable-living": "Sustainable Living",
      "environmental-impact": "Environmental Impact",
      assistant: "AI Assistant",
      settings: "Settings",
    },
    dashboardGreeting: "Environmental Intelligence",
    dashboardSubtitle: "Context-aware air quality decisions, winter smog guidance, and low-emission habits.",
    selectedLocation: "Selected Location",
    liveAqi: "Live Air Quality Index",
    askQuickLabel: "Ask AirAware AI",
    askQuickPlaceholder: "Should I jog outdoors or open windows today?",
    generatePlan: "Generate Daily Plan",
    useMyLocation: "Use My Location",
    searchPlaceholder: "Search any city or neighborhood...",
    languageName: "English",
  },
  hi: {
    tagline: "हवा को समझें। स्मार्ट विकल्प चुनें। बेहतर सांस लें।",
    nav: {
      overview: "अवलोकन",
      "air-quality": "वायु गुणवत्ता",
      "location-map": "स्थान मानचित्र",
      "daily-planner": "दैनिक योजना",
      "indoor-air": "इनडोर वायु",
      "sustainable-living": "टिकाऊ जीवनशैली",
      "environmental-impact": "पर्यावरण प्रभाव",
      assistant: "AI सहायक",
      settings: "सेटिंग्स",
    },
    dashboardGreeting: "पर्यावरण इंटेलिजेंस",
    dashboardSubtitle: "सर्दियों के स्मॉग से सुरक्षा, इनडोर सुझाव और कम उत्सर्जन वाली दैनिक दिनचर्या।",
    selectedLocation: "चयनित स्थान",
    liveAqi: "लाइव वायु गुणवत्ता सूचकांक",
    askQuickLabel: "AirAware AI से पूछें",
    askQuickPlaceholder: "क्या आज सुबह बाहर दौड़ना या खिड़की खोलना सुरक्षित है?",
    generatePlan: "दैनिक योजना बनाएं",
    useMyLocation: "मेरा स्थान उपयोग करें",
    searchPlaceholder: "शहर या क्षेत्र खोजें...",
    languageName: "हिन्दी",
  },
  te: {
    tagline: "గాలిని అర్థం చేసుకోండి. తెలివైన నిర్ణయాలు తీసుకోండి. ఆరోగ్యంగా శ్వాసించండి.",
    nav: {
      overview: "సారాంశం",
      "air-quality": "గాలి నాణ్యత",
      "location-map": "ప్రాంత పటం",
      "daily-planner": "దినచర్య ప్లానర్",
      "indoor-air": "ఇండోర్ గాలి",
      "sustainable-living": "స్థిరమైన జీవనం",
      "environmental-impact": "పర్యావరణ ప్రభావం",
      assistant: "AI సహాయకుడు",
      settings: "సెట్టింగ్‌లు",
    },
    dashboardGreeting: "పర్యావరణ మేధస్సు",
    dashboardSubtitle: "శీతాకాలపు పొగమంచు మార్గదర్శనం, ఇంటి లోపలి గాలి చిట్కాలు మరియు తక్కువ ఉద్గార అలవాట్లు.",
    selectedLocation: "ఎంచుకున్న ప్రాంతం",
    liveAqi: "ప్రస్తుత గాలి నాణ్యత సూచిక",
    askQuickLabel: "AirAware AI ని అడగండి",
    askQuickPlaceholder: "ఈరోజు బయట జాగింగ్ చేయవచ్చా లేదా కిటికీలు తెరవవచ్చా?",
    generatePlan: "దినచర్య రూపొందించండి",
    useMyLocation: "నా స్థానాన్ని ఉపయోగించు",
    searchPlaceholder: "నగరం లేదా ప్రాంతాన్ని వెతకండి...",
    languageName: "తెలుగు",
  },
};
