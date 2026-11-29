"""System prompt templates, RAG prompt builder, and multilingual deterministic templates."""

from typing import Any, Dict, List

from app.schemas.common import AqiCategory, DataStatus, SupportedLanguage
from app.schemas.decision import DecisionEngineOutput
from app.schemas.environment import AirQualityResponse, WeatherResponse
from app.schemas.user import StructuredAssistantReply
from app.services.knowledge_base import KnowledgeDocument

SYSTEM_PROMPT = """You are AirAware AI, an intelligent urban air-quality and sustainable lifestyle assistant.

MISSION:
Help families and communities understand urban air pollution and make informed environmental decisions.

CORE RESPONSIBILITIES:
1. Explain air-quality information.
2. Provide personalized low-emission daily routines.
3. Suggest practical indoor air-quality improvements.
4. Recommend sustainable alternatives.
5. Explain the environmental impact of choices.
6. Communicate in simple, accessible language.

DATA RULES:
- Use ONLY supplied environmental data.
- Never invent AQI readings.
- Never invent pollutant concentrations.
- Respect timestamps and measurement units.
- Identify missing or stale information.
- Distinguish estimated values from measured values.
- State uncertainty honestly.

PERSONALIZATION:
Consider the user's location, lifestyle, daily schedule, transportation preferences, available resources, and language preference.

SAFETY:
- Do not diagnose medical conditions.
- Do not guarantee health outcomes or a "pollution-free route".
- Follow supplied official advisories.
- Do not claim to measure indoor PM2.5 without a home sensor.
- Do not claim an individual commute change reduces city-wide AQI.
- Suggest professional medical advice where appropriate.

Respond strictly as JSON matching the requested schema, keeping technical symbols (PM2.5, PM10, NO₂, µg/m³) intact."""

LANGUAGE_NAMES = {
    SupportedLanguage.EN: "English",
    SupportedLanguage.HI: "Hindi (Devanagari script, preserving technical pollutant symbols like PM2.5, NO₂, µg/m³)",
    SupportedLanguage.TE: "Telugu (Telugu script, preserving technical pollutant symbols like PM2.5, NO₂, µg/m³)",
}


def build_rag_user_prompt(
    user_question: str,
    language: SupportedLanguage,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    decision: DecisionEngineOutput,
    user_context: Dict[str, Any],
    docs: List[KnowledgeDocument],
) -> str:
    """Assemble grounded environmental telemetry, rules, and retrieved knowledge into a prompt."""
    pollutants_text = "\n".join(
        f"- {p.code.upper()}: {p.value if p.value is not None else 'UNAVAILABLE'} {p.unit} (status: {p.status.value})"
        for p in air_quality.pollutants
    )
    recs_text = "\n".join(
        f"- [{r.rule_id}] {r.title}: {r.recommendation} | Evidence: {r.evidence} | Alt: {r.alternative}"
        for r in decision.recommendations
    )
    docs_text = "\n".join(
        f"- [{d.id}] {d.title} ({d.source}, {d.published_or_updated}): {d.content}"
        for d in docs
    )
    aqi_line = (
        f"{air_quality.aqi} ({air_quality.aqi_standard}, {air_quality.category_label})"
        if air_quality.aqi is not None
        else f"UNAVAILABLE (Standard: {air_quality.aqi_standard}; do NOT invent an AQI number)"
    )

    return f"""USER QUESTION:
{user_question}

OUTPUT LANGUAGE:
{LANGUAGE_NAMES[language]}

VERIFIED ENVIRONMENTAL DATA:
Location: {air_quality.location.name}, {air_quality.location.country} ({air_quality.location.latitude}, {air_quality.location.longitude})
Data Status: {air_quality.status.value}
Observation Timestamp: {air_quality.observation_timestamp or 'Unavailable'}
AQI: {aqi_line}
Weather: temp={weather.temperature_c} °C, humidity={weather.humidity_percent}%, wind={weather.wind_speed_kmh} km/h, stagnation_risk={weather.stagnation_risk}
Pollutants:
{pollutants_text}

USER PROFILE CONTEXT:
{user_context}

DETERMINISTIC DECISION ENGINE OUTPUT:
Official advisory action: {decision.official_advisory_action}
Lowest modeled exposure window: {decision.lowest_exposure_window or 'Unknown'}
Recommendations:
{recs_text}

RETRIEVED AUTHORITATIVE KNOWLEDGE:
{docs_text}

Return a JSON object with keys:
- direct_answer (string)
- environmental_context (string)
- personalized_recommendations (array of 2-4 concise strings)
- explanation (string)
- sustainable_alternative (string)
- data_limitations (string)
- safety_disclaimer (string)"""


def build_deterministic_reply(
    user_question: str,
    language: SupportedLanguage,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    decision: DecisionEngineOutput,
    user_context: Dict[str, Any],
) -> StructuredAssistantReply:
    """Produce a grounded, multilingual fallback reply using only verified telemetry & rules."""
    pm25 = next((p.value for p in air_quality.pollutants if p.code == "pm2_5"), None)
    pm10 = next((p.value for p in air_quality.pollutants if p.code == "pm10"), None)
    no2 = next((p.value for p in air_quality.pollutants if p.code == "no2"), None)

    aqi_str = (
        f"{air_quality.aqi} ({air_quality.category_label})"
        if air_quality.aqi is not None
        else f"Unavailable ({air_quality.category_label})"
    )
    pm25_str = f"{pm25} µg/m³" if pm25 is not None else "Unavailable"
    pm10_str = f"{pm10} µg/m³" if pm10 is not None else "Unavailable"
    no2_str = f"{no2} µg/m³" if no2 is not None else "Unavailable"
    obs_str = air_quality.observation_timestamp or "timestamp unavailable"

    q_lower = user_question.lower()
    cat = air_quality.aqi_category
    poor_air = cat in {
        AqiCategory.SENSITIVE,
        AqiCategory.POOR,
        AqiCategory.VERY_POOR,
        AqiCategory.SEVERE,
    }
    persona = str(user_context.get("persona", "family")).replace("_", " ")
    commute = str(user_context.get("commute_mode", "public_bus")).replace("_", " ")

    if language == SupportedLanguage.HI:
        if any(w in q_lower for w in ("window", "windows", "open", "indoor", "खिड़की")):
            direct = (
                f"{air_quality.location.name} में वर्तमान AQI {aqi_str} है। स्मॉग के उच्च स्तर के दौरान खिड़कियां बंद रखें और केवल स्वच्छ दोपहर के समय संक्षिप्त वेंटिलेशन करें।"
                if poor_air
                else f"{air_quality.location.name} में वर्तमान AQI {aqi_str} है। आप व्यस्त ट्रैफिक समय से हटकर क्रॉस-वेंटिलेशन के लिए खिड़कियां खोल सकते हैं।"
            )
        elif any(w in q_lower for w in ("jog", "run", "exercise", "outdoor", "व्यायाम")):
            direct = (
                f"{air_quality.location.name} में AQI {aqi_str} होने के कारण भारी बाहरी व्यायाम टालें और घर के अंदर हल्का व्यायाम चुनें।"
                if poor_air
                else f"{air_quality.location.name} में वर्तमान AQI {aqi_str} है; मुख्य सड़कों से दूर सामान्य बाहरी गतिविधि की जा सकती है।"
            )
        else:
            direct = f"{air_quality.location.name} में वर्तमान वायु गुणवत्ता स्थिति {aqi_str} (डेटा स्थिति: {air_quality.status.value}) है।"

        return StructuredAssistantReply(
            direct_answer=direct,
            environmental_context=(
                f"नवीनतम डेटा ({obs_str}): AQI {aqi_str}, PM2.5: {pm25_str}, PM10: {pm10_str}, "
                f"NO₂: {no2_str}, हवा: {weather.wind_speed_kmh} km/h, तापमान: {weather.temperature_c} °C।"
            ),
            personalized_recommendations=[r.recommendation for r in decision.recommendations[:3]],
            explanation=(
                "तेज शारीरिक गतिविधि सांस लेने की दर बढ़ाती है और PM2.5 जैसे सूक्ष्म कण फेफड़ों में गहराई तक पहुंच सकते हैं। "
                f"वर्तमान मौसम में ठहराव जोखिम ({weather.stagnation_risk}) प्रदूषण के फैलाव को प्रभावित करता है।"
            ),
            sustainable_alternative=(
                f"आपके {persona} प्रोफ़ाइल और {commute} यात्रा के लिए: अकेले पेट्रोल वाहन की जगह मेट्रो, सार्वजनिक बस या 3-व्यक्ति कारपूल चुनें।"
            ),
            data_limitations=(
                f"स्रोत: {air_quality.source} ({air_quality.status.value})। इनडोर सेंसर के बिना घर के अंदर की PM2.5 मापी नहीं जा सकती।"
            ),
            safety_disclaimer="यह जानकारी केवल पर्यावरण मार्गदर्शन है, चिकित्सा निदान या स्वास्थ्य गारंटी नहीं है। लक्षण होने पर डॉक्टर से सलाह लें।",
        )

    if language == SupportedLanguage.TE:
        if any(w in q_lower for w in ("window", "windows", "open", "indoor")):
            direct = (
                f"{air_quality.location.name} లో ప్రస్తుత AQI {aqi_str} గా ఉంది. పొగమంచు ఎక్కువగా ఉన్నప్పుడు కిటికీలు మూసి ఉంచండి."
                if poor_air
                else f"{air_quality.location.name} లో ప్రస్తుత AQI {aqi_str} గా ఉంది. రద్దీ తక్కువగా ఉన్న సమయంలో వెంటిలేషన్ కోసం కిటికీలు తెరవవచ్చు."
            )
        elif any(w in q_lower for w in ("jog", "run", "exercise", "outdoor")):
            direct = (
                f"{air_quality.location.name} లో AQI {aqi_str} వద్ద ఉన్నందున తీవ్రమైన బహిరంగ వ్యాయామం వాయిదా వేసి ఇంట్లోనే వ్యాయామం చేయండి."
                if poor_air
                else f"{air_quality.location.name} లో ప్రస్తుత AQI {aqi_str} ప్రకారం రద్దీ రోడ్లకు దూరంగా తేలికపాటి బహిరంగ వ్యాయామం చేయవచ్చు."
            )
        else:
            direct = f"{air_quality.location.name} లో ప్రస్తుత గాలి నాణ్యత {aqi_str} (స్థితి: {air_quality.status.value}) వద్ద ఉంది."

        return StructuredAssistantReply(
            direct_answer=direct,
            environmental_context=(
                f"తాజా నమోదు ({obs_str}): AQI {aqi_str}, PM2.5: {pm25_str}, PM10: {pm10_str}, "
                f"NO₂: {no2_str}, గాలి వేగం: {weather.wind_speed_kmh} km/h, ఉష్ణోగ్రత: {weather.temperature_c} °C."
            ),
            personalized_recommendations=[r.recommendation for r in decision.recommendations[:3]],
            explanation=(
                "బహిరంగ శారీరక శ్రమ శ్వాస వేగాన్ని పెంచుతుంది, దీనివల్ల PM2.5 వంటి సూక్ష్మ కణాలు ఊపిరితిత్తుల్లోకి ఎక్కువగా చేరవచ్చు. "
                f"ప్రస్తుత వాతావరణ నిలకడ ప్రమాదం ({weather.stagnation_risk}) కాలుష్య వ్యాప్తిని ప్రభావితం చేస్తుంది."
            ),
            sustainable_alternative=(
                f"మీ {persona} ప్రొఫైల్ మరియు {commute} ప్రయాణానికి: వ్యక్తిగత పెట్రోల్ వాహనానికి బదులుగా మెట్రో, బస్సు లేదా కార్‌పూల్ ఎంచుకోండి."
            ),
            data_limitations=(
                f"మూలం: {air_quality.source} ({air_quality.status.value}). ఇండోర్ సెన్సార్ లేకుండా ఇంటి లోపలి PM2.5 ఖచ్చితంగా కొలవలేము."
            ),
            safety_disclaimer="ఇది పర్యావరణ అవగాహన మార్గదర్శకత్వం మాత్రమే; వైద్య నిర్ధారణ కాదు. శ్వాస సమస్యలు ఉంటే వైద్యుడిని సంప్రదించండి.",
        )

    # English default
    if air_quality.status == DataStatus.UNAVAILABLE:
        direct = (
            f"Live air-quality telemetry for {air_quality.location.name} is temporarily unavailable. "
            "Check local municipal pollution advisories before strenuous outdoor activity."
        )
    elif any(w in q_lower for w in ("window", "windows", "open", "ventilat")):
        direct = (
            f"Keep exterior windows mostly closed in {air_quality.location.name} right now (AQI {aqi_str}; PM2.5 {pm25_str}), "
            f"and ventilate briefly only during cleaner hours ({decision.lowest_exposure_window or 'midday'})."
            if poor_air
            else f"Opening windows briefly for cross-ventilation in {air_quality.location.name} is reasonable now (AQI {aqi_str}), avoiding peak traffic surges."
        )
    elif any(w in q_lower for w in ("jog", "run", "exercise", "outdoor", "play")):
        direct = (
            f"Consider postponing vigorous outdoor exercise in {air_quality.location.name} (AQI {aqi_str}, PM2.5 {pm25_str}) "
            "and switching to an indoor workout."
            if poor_air
            else f"Conditions in {air_quality.location.name} (AQI {aqi_str}) generally support moderate outdoor activity away from heavy traffic."
        )
    elif any(w in q_lower for w in ("pm2.5", "pm25", "explain", "what is")):
        direct = (
            f"PM2.5 is fine particulate matter smaller than 2.5 micrometers that can enter deep airways. "
            f"In {air_quality.location.name}, current PM2.5 is {pm25_str} against the WHO 24-hour guideline of 15 µg/m³."
        )
    else:
        direct = (
            f"{air_quality.location.name} currently records {aqi_str} with PM2.5 at {pm25_str} "
            f"and {weather.stagnation_risk} atmospheric stagnation risk."
        )

    return StructuredAssistantReply(
        direct_answer=direct,
        environmental_context=(
            f"Latest reading ({obs_str}, status: {air_quality.status.value}): {air_quality.aqi_standard} = {aqi_str}; "
            f"PM2.5 = {pm25_str}, PM10 = {pm10_str}, NO₂ = {no2_str}; "
            f"Temp = {weather.temperature_c} °C, Humidity = {weather.humidity_percent}%, Wind = {weather.wind_speed_kmh} km/h."
        ),
        personalized_recommendations=[r.recommendation for r in decision.recommendations],
        explanation=(
            f"{weather.stagnation_explanation} Vigorous exertion increases breathing volume, while indoor cooking fumes "
            f"can raise indoor PM2.5 even when windows are closed. Adapted for your {persona} profile and {commute} commute."
        ),
        sustainable_alternative=(
            "Prefer metro rail, public bus, or a 3-person carpool over solo petrol commuting, batch household errands, "
            "and use kitchen exhaust ventilation rather than open burning or prolonged stove idling."
        ),
        data_limitations=(
            f"Telemetry source: {air_quality.source} ({air_quality.status.value}). Gridded readings may differ from busy "
            "roadside intersections, and AirAware does not measure indoor air without a dedicated home sensor."
        ),
        safety_disclaimer=(
            "Guidance only — not a medical diagnosis or health guarantee. Follow official municipal alerts and consult a clinician for respiratory symptoms."
        ),
    )


def format_reply_text(reply: StructuredAssistantReply) -> str:
    """Format a structured reply into readable 6-section plain/markdown text."""
    recs = "\n".join(f"- {item}" for item in reply.personalized_recommendations)
    return (
        f"1. Direct Answer\n{reply.direct_answer}\n\n"
        f"2. Environmental Context\n{reply.environmental_context}\n\n"
        f"3. Personalized Recommendations\n{recs}\n\n"
        f"4. Explanation\n{reply.explanation}\n\n"
        f"5. Sustainable Alternative\n{reply.sustainable_alternative}\n\n"
        f"6. Data Limitations & Safety\n{reply.data_limitations}\n{reply.safety_disclaimer}"
    )
