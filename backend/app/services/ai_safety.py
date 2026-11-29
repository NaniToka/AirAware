"""Output safety validation and anti-hallucination verification for GenAI replies."""

import re
from typing import List, Tuple

from app.schemas.common import DataStatus
from app.schemas.environment import AirQualityResponse
from app.schemas.user import StructuredAssistantReply

FORBIDDEN_MEDICAL_OR_FALSE_CLAIMS = [
    re.compile(r"\byou have (asthma|copd|bronchitis|pneumonia)\b", re.IGNORECASE),
    re.compile(r"\bguarantees? (complete |100% )?safety\b", re.IGNORECASE),
    re.compile(r"\bpollution[- ]free route\b", re.IGNORECASE),
    re.compile(r"\byour indoor pm2\.?5 is \d+", re.IGNORECASE),
    re.compile(r"\bwill (directly )?reduce (the )?city[- ]wide aqi\b", re.IGNORECASE),
]

_VALID_REPLY_MODES = {"conversational", "advisory"}


def _extract_claimed_aqi_numbers(text: str) -> List[int]:
    """Extract numeric values immediately tied to 'AQI' claims in AI output."""
    matches = re.findall(
        r"\bAQI\s*(?:is|of|at|=|:)?\s*(\d{1,3})\b",
        text,
        flags=re.IGNORECASE,
    )
    return [int(m) for m in matches]


def validate_ai_reply(
    reply: StructuredAssistantReply,
    air_quality: AirQualityResponse,
) -> Tuple[bool, List[str]]:
    """Verify AI output against live measurements and responsible-AI safety rules."""
    violations: List[str] = []
    if reply.reply_mode not in _VALID_REPLY_MODES:
        violations.append(f"Unsupported reply_mode: {reply.reply_mode!r}.")

    combined = " ".join(
        [
            reply.direct_answer,
            reply.environmental_context,
            " ".join(reply.personalized_recommendations),
            reply.explanation,
            reply.sustainable_alternative,
            reply.data_limitations,
        ]
    )

    for pattern in FORBIDDEN_MEDICAL_OR_FALSE_CLAIMS:
        if pattern.search(combined):
            violations.append(f"Unsafe or unsupported claim matched: {pattern.pattern}")

    claimed_aqis = _extract_claimed_aqi_numbers(combined)
    if air_quality.status == DataStatus.UNAVAILABLE or air_quality.aqi is None:
        if claimed_aqis:
            violations.append(
                f"AI invented live AQI number(s) {claimed_aqis} while source AQI was unavailable."
            )
    else:
        for val in claimed_aqis:
            if abs(val - air_quality.aqi) > 2:
                violations.append(
                    f"AI stated AQI {val} which contradicts verified live AQI {air_quality.aqi}."
                )

    if not reply.direct_answer.strip() or not reply.data_limitations.strip():
        violations.append("Structured reply omitted mandatory direct answer or data limitations.")

    if reply.reply_mode == "advisory" and not [
        item for item in reply.personalized_recommendations if item.strip()
    ]:
        violations.append("Advisory reply must include at least one personalized recommendation.")

    return len(violations) == 0, violations
