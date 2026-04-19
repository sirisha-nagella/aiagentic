"""
Vitals Agent — interprets patient vital signs using Claude's tool-use capability.
"""
import json
import logging
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import Message, ToolUseBlock

logger = logging.getLogger(__name__)

MODEL = "claude-opus-4-5"

# ---------------------------------------------------------------------------
# Pure-Python tool implementations
# ---------------------------------------------------------------------------


def interpret_blood_glucose(value_mgdl: float, measurement_type: str = "fasting") -> dict:
    """
    Interpret a blood glucose reading.

    measurement_type: "fasting" | "post_meal"
    """
    measurement_type = measurement_type.lower().strip()

    if measurement_type in ("post_meal", "postmeal", "post-meal", "2hr", "2 hr", "postprandial"):
        if value_mgdl < 140:
            status = "normal"
            interpretation = (
                f"Your post-meal blood glucose of {value_mgdl} mg/dL is within the normal range "
                f"(below 140 mg/dL). This indicates good glucose regulation after eating."
            )
        elif value_mgdl < 200:
            status = "concern"
            interpretation = (
                f"Your post-meal blood glucose of {value_mgdl} mg/dL is elevated (140–199 mg/dL). "
                f"This may indicate impaired glucose tolerance or prediabetes. "
                f"Consider discussing this with your healthcare provider."
            )
        else:
            status = "critical"
            interpretation = (
                f"Your post-meal blood glucose of {value_mgdl} mg/dL is significantly elevated "
                f"(≥200 mg/dL). This level may indicate diabetes or poor glucose control and "
                f"requires prompt medical attention."
            )
        normal_range = "Below 140 mg/dL (post-meal)"
    else:
        # Default: fasting
        if value_mgdl < 70:
            status = "critical"
            interpretation = (
                f"Your fasting blood glucose of {value_mgdl} mg/dL is too low (hypoglycaemia, "
                f"below 70 mg/dL). Immediate action may be required — consume fast-acting glucose "
                f"and contact your healthcare provider."
            )
        elif value_mgdl <= 99:
            status = "normal"
            interpretation = (
                f"Your fasting blood glucose of {value_mgdl} mg/dL is within the normal range "
                f"(70–99 mg/dL). Continue your current management plan."
            )
        elif value_mgdl <= 125:
            status = "concern"
            interpretation = (
                f"Your fasting blood glucose of {value_mgdl} mg/dL is in the prediabetes range "
                f"(100–125 mg/dL). Lifestyle modifications and close monitoring are recommended."
            )
        else:
            status = "critical"
            interpretation = (
                f"Your fasting blood glucose of {value_mgdl} mg/dL is in the diabetes range "
                f"(≥126 mg/dL). Please consult your healthcare provider promptly for evaluation "
                f"and management."
            )
        normal_range = "70–99 mg/dL (fasting)"

    return {
        "status": status,
        "interpretation": interpretation,
        "normal_range": normal_range,
        "value_mgdl": value_mgdl,
        "measurement_type": measurement_type,
    }


def interpret_hba1c(percentage: float) -> dict:
    """Interpret an HbA1c percentage reading."""
    if percentage < 5.7:
        status = "normal"
        interpretation = (
            f"Your HbA1c of {percentage}% is within the normal range (below 5.7%). "
            f"This reflects good average blood glucose control over the past 2–3 months."
        )
    elif percentage < 6.5:
        status = "concern"
        interpretation = (
            f"Your HbA1c of {percentage}% falls in the prediabetes range (5.7–6.4%). "
            f"Lifestyle changes such as diet improvement and increased physical activity "
            f"can help bring this back to normal. Regular monitoring is important."
        )
    elif percentage < 8.0:
        status = "critical"
        interpretation = (
            f"Your HbA1c of {percentage}% indicates diabetes (≥6.5%). "
            f"This level requires active management. Please work with your healthcare "
            f"provider to adjust your treatment plan."
        )
    else:
        status = "critical"
        interpretation = (
            f"Your HbA1c of {percentage}% is significantly elevated, indicating poorly "
            f"controlled diabetes. This level is associated with increased risk of "
            f"complications. Immediate consultation with your healthcare provider is strongly "
            f"recommended."
        )

    return {
        "status": status,
        "interpretation": interpretation,
        "normal_range": "Below 5.7%",
        "value_percent": percentage,
    }


def interpret_blood_pressure(systolic: int, diastolic: int) -> dict:
    """Interpret a blood pressure reading."""
    if systolic < 120 and diastolic < 80:
        status = "normal"
        interpretation = (
            f"Your blood pressure of {systolic}/{diastolic} mmHg is normal (below 120/80 mmHg). "
            f"Keep up your healthy habits."
        )
    elif systolic < 130 and diastolic < 80:
        status = "concern"
        interpretation = (
            f"Your blood pressure of {systolic}/{diastolic} mmHg is elevated (120–129/<80 mmHg). "
            f"While not yet hypertension, this warrants lifestyle attention — reduce sodium, "
            f"increase physical activity, and maintain a healthy weight."
        )
    elif systolic < 140 and diastolic < 90:
        status = "concern"
        interpretation = (
            f"Your blood pressure of {systolic}/{diastolic} mmHg indicates Stage 1 hypertension "
            f"(130–139/80–89 mmHg). Lifestyle changes and possibly medication are recommended. "
            f"Discuss with your healthcare provider."
        )
    else:
        status = "critical"
        interpretation = (
            f"Your blood pressure of {systolic}/{diastolic} mmHg indicates Stage 2 hypertension "
            f"(≥140/90 mmHg) or higher. For diabetic patients this significantly increases "
            f"cardiovascular risk. Please seek medical attention promptly."
        )

    return {
        "status": status,
        "interpretation": interpretation,
        "normal_range": "Below 120/80 mmHg",
        "systolic": systolic,
        "diastolic": diastolic,
    }


def calculate_bmi(weight_kg: float, height_cm: float) -> dict:
    """Calculate BMI and return category and status."""
    if height_cm <= 0:
        return {"error": "Height must be greater than zero."}

    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m ** 2), 1)

    if bmi < 18.5:
        category = "Underweight"
        status = "concern"
        advice = (
            "Being underweight can affect your overall health. "
            "Consult a nutritionist or healthcare provider for guidance."
        )
    elif bmi < 25.0:
        category = "Normal weight"
        status = "normal"
        advice = "Your BMI is in the healthy range. Maintain your current lifestyle."
    elif bmi < 30.0:
        category = "Overweight"
        status = "concern"
        advice = (
            "Being overweight increases insulin resistance and diabetes-related risks. "
            "Gradual weight loss through diet and exercise is recommended."
        )
    else:
        category = "Obese"
        status = "critical"
        advice = (
            f"Obesity (BMI ≥30) significantly increases the risk of diabetes complications "
            f"including cardiovascular disease and neuropathy. "
            f"A structured weight management programme is strongly advised."
        )

    return {
        "bmi": bmi,
        "category": category,
        "status": status,
        "advice": advice,
        "weight_kg": weight_kg,
        "height_cm": height_cm,
    }


# ---------------------------------------------------------------------------
# Tool schemas (Anthropic format)
# ---------------------------------------------------------------------------

VITALS_TOOLS = [
    {
        "name": "interpret_blood_glucose",
        "description": (
            "Interpret a blood glucose measurement and return its clinical status, "
            "a human-readable interpretation, and the normal reference range."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "value_mgdl": {
                    "type": "number",
                    "description": "Blood glucose value in mg/dL.",
                },
                "measurement_type": {
                    "type": "string",
                    "description": (
                        "Type of measurement: 'fasting' (default) or 'post_meal'."
                    ),
                    "enum": ["fasting", "post_meal"],
                },
            },
            "required": ["value_mgdl"],
        },
    },
    {
        "name": "interpret_hba1c",
        "description": "Interpret an HbA1c percentage and return its clinical status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "percentage": {
                    "type": "number",
                    "description": "HbA1c value as a percentage (e.g. 6.5).",
                }
            },
            "required": ["percentage"],
        },
    },
    {
        "name": "interpret_blood_pressure",
        "description": "Interpret a blood pressure reading and return its clinical status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "systolic": {
                    "type": "integer",
                    "description": "Systolic blood pressure in mmHg.",
                },
                "diastolic": {
                    "type": "integer",
                    "description": "Diastolic blood pressure in mmHg.",
                },
            },
            "required": ["systolic", "diastolic"],
        },
    },
    {
        "name": "calculate_bmi",
        "description": "Calculate BMI from weight and height and return the health category.",
        "input_schema": {
            "type": "object",
            "properties": {
                "weight_kg": {
                    "type": "number",
                    "description": "Body weight in kilograms.",
                },
                "height_cm": {
                    "type": "number",
                    "description": "Height in centimetres.",
                },
            },
            "required": ["weight_kg", "height_cm"],
        },
    },
]

# ---------------------------------------------------------------------------
# Dispatch helper
# ---------------------------------------------------------------------------

_TOOL_FUNCTIONS: dict[str, Any] = {
    "interpret_blood_glucose": interpret_blood_glucose,
    "interpret_hba1c": interpret_hba1c,
    "interpret_blood_pressure": interpret_blood_pressure,
    "calculate_bmi": calculate_bmi,
}


def _dispatch_tool(name: str, tool_input: dict) -> dict:
    fn = _TOOL_FUNCTIONS.get(name)
    if fn is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        return fn(**tool_input)
    except TypeError as exc:
        logger.error("Tool %s raised TypeError: %s", name, exc)
        return {"error": str(exc)}


# ---------------------------------------------------------------------------
# VitalsAgent
# ---------------------------------------------------------------------------


class VitalsAgent:
    """
    Interprets patient vital signs using an agentic tool-use loop with Claude.
    """

    def __init__(self, client: AsyncAnthropic) -> None:
        self.client = client

    async def analyze(self, vitals: dict) -> dict:
        """
        Analyse the supplied vitals dict and return a structured interpretation.

        Expected keys (all optional):
            blood_glucose_mgdl, blood_glucose_type, hba1c_percent,
            systolic_bp, diastolic_bp, weight_kg, height_cm
        """
        # Build a user message describing what to analyse
        vitals_lines = []
        if vitals.get("blood_glucose_mgdl") is not None:
            bg_type = vitals.get("blood_glucose_type", "fasting")
            vitals_lines.append(
                f"- Blood glucose: {vitals['blood_glucose_mgdl']} mg/dL ({bg_type})"
            )
        if vitals.get("hba1c_percent") is not None:
            vitals_lines.append(f"- HbA1c: {vitals['hba1c_percent']}%")
        if vitals.get("systolic_bp") is not None and vitals.get("diastolic_bp") is not None:
            vitals_lines.append(
                f"- Blood pressure: {vitals['systolic_bp']}/{vitals['diastolic_bp']} mmHg"
            )
        if vitals.get("weight_kg") is not None and vitals.get("height_cm") is not None:
            vitals_lines.append(
                f"- Weight: {vitals['weight_kg']} kg, Height: {vitals['height_cm']} cm"
            )

        if not vitals_lines:
            return {"summary": "No vital signs were provided for analysis.", "interpretations": []}

        user_content = (
            "Please analyse the following patient vitals and use the available tools "
            "to provide a full clinical interpretation for each reading:\n\n"
            + "\n".join(vitals_lines)
        )

        messages: list[dict] = [{"role": "user", "content": user_content}]
        interpretations: list[dict] = []
        summary: str = ""

        while True:
            response: Message = await self.client.messages.create(
                model=MODEL,
                max_tokens=2048,
                system=(
                    "You are a clinical decision-support assistant specialising in diabetes care. "
                    "For each vital sign provided, call the appropriate tool to interpret it. "
                    "After all tools have been called, provide a concise overall summary "
                    "for the patient (no more than three sentences per vital)."
                ),
                tools=VITALS_TOOLS,
                messages=messages,
            )

            logger.debug("VitalsAgent stop_reason=%s", response.stop_reason)
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                for block in response.content:
                    if hasattr(block, "text"):
                        summary = block.text
                break

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if isinstance(block, ToolUseBlock):
                        result = _dispatch_tool(block.name, block.input)
                        interpretations.append({"tool": block.name, "result": result})
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": json.dumps(result),
                            }
                        )
                messages.append({"role": "user", "content": tool_results})
                continue

            logger.warning("VitalsAgent unexpected stop_reason: %s", response.stop_reason)
            break

        return {"summary": summary, "interpretations": interpretations}
