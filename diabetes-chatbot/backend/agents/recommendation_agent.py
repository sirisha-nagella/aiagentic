"""
Recommendation Agent — provides personalised diabetes care recommendations
using Claude's tool-use capability.
"""
import json
import logging
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import Message, ToolUseBlock

logger = logging.getLogger(__name__)

MODEL = "claude-opus-4-5"

DISCLAIMER = (
    "\n\n⚠️ Always consult your healthcare provider before making any changes "
    "to your treatment plan."
)

# ---------------------------------------------------------------------------
# Pure-Python tool implementations
# ---------------------------------------------------------------------------


def get_dietary_advice(condition: str, hba1c: float | None = None) -> dict:
    """
    Return dietary recommendations tailored to the patient's condition and HbA1c.
    """
    condition_lower = condition.lower()

    base_advice = [
        "Choose complex carbohydrates with a low glycaemic index (e.g., oats, legumes, whole grains).",
        "Fill half your plate with non-starchy vegetables at each meal.",
        "Limit added sugars and refined carbohydrates (white bread, sugary drinks, sweets).",
        "Include lean proteins (chicken, fish, tofu, legumes) at every meal.",
        "Use healthy fats such as olive oil, avocado, and nuts instead of saturated fats.",
        "Eat at regular intervals — skipping meals can destabilise blood glucose.",
        "Limit sodium intake to reduce blood pressure risk (aim for <2 300 mg/day).",
        "Stay hydrated with water; avoid sugary beverages and limit alcohol.",
    ]

    hba1c_advice: list[str] = []
    if hba1c is not None:
        if hba1c >= 8.0:
            hba1c_advice = [
                "Your HbA1c is significantly elevated. Strict carbohydrate counting is advised.",
                "Consider working with a registered dietitian for a personalised meal plan.",
                "Aim for consistent carbohydrate portions at each meal (e.g., 45–60 g per meal).",
            ]
        elif hba1c >= 6.5:
            hba1c_advice = [
                "Monitor your carbohydrate intake carefully — aim for 45–60 g per meal.",
                "Track your meals using a food diary or app to identify glucose-spiking foods.",
            ]
        elif hba1c >= 5.7:
            hba1c_advice = [
                "Your prediabetes risk can be reduced significantly through diet. "
                "The CDC Diabetes Prevention Programme recommends reducing calories and fat.",
            ]

    condition_specific: list[str] = []
    if "kidney" in condition_lower or "nephropathy" in condition_lower:
        condition_specific = [
            "Limit potassium-rich foods (bananas, oranges, potatoes) if advised by your nephrologist.",
            "Restrict phosphorus intake — avoid processed foods with phosphate additives.",
            "Reduce protein intake if instructed by your care team.",
        ]
    elif "heart" in condition_lower or "cardiovascular" in condition_lower:
        condition_specific = [
            "Follow a heart-healthy diet rich in omega-3 fatty acids (oily fish, flaxseed).",
            "Limit saturated fat to <7% of daily calories and avoid trans fats.",
            "Increase soluble fibre (oats, barley, apples) to help lower LDL cholesterol.",
        ]

    all_advice = base_advice + hba1c_advice + condition_specific
    return {
        "condition": condition,
        "hba1c": hba1c,
        "recommendations": all_advice,
        "disclaimer": DISCLAIMER.strip(),
    }


def get_exercise_recommendations(condition: str, glucose_level: float | None = None) -> dict:
    """
    Return exercise recommendations tailored to the patient's condition and glucose level.
    """
    condition_lower = condition.lower()

    base_advice = [
        "Aim for at least 150 minutes of moderate-intensity aerobic exercise per week "
        "(e.g., brisk walking, cycling, swimming).",
        "Include resistance or strength training at least 2–3 times per week.",
        "Break up prolonged sitting with 5-minute movement breaks every 30 minutes.",
        "Always warm up for 5–10 minutes and cool down after exercise.",
        "Carry fast-acting glucose (glucose tablets, juice) in case of hypoglycaemia during exercise.",
        "Check your blood glucose before, during (if >30 min), and after exercise.",
        "Stay well hydrated during exercise.",
    ]

    glucose_advice: list[str] = []
    if glucose_level is not None:
        if glucose_level < 100:
            glucose_advice = [
                "Your glucose is on the lower side before exercise. "
                "Have a small carbohydrate snack (15–30 g) before beginning.",
                "Avoid high-intensity exercise until glucose is above 100 mg/dL.",
            ]
        elif glucose_level > 250:
            glucose_advice = [
                "Blood glucose above 250 mg/dL: avoid vigorous exercise until levels improve.",
                "Check for ketones if glucose is >300 mg/dL. If ketones present, postpone exercise.",
                "Light walking may be acceptable — consult your care team.",
            ]
        else:
            glucose_advice = [
                f"Your glucose of {glucose_level} mg/dL is in a safe range for exercise. "
                f"Monitor for any symptoms of hypoglycaemia during activity."
            ]

    condition_specific: list[str] = []
    if "neuropathy" in condition_lower:
        condition_specific = [
            "Inspect feet daily and after exercise for blisters or injuries.",
            "Choose low-impact activities (swimming, cycling) to reduce foot stress.",
            "Wear well-fitting, cushioned shoes during all physical activity.",
        ]
    elif "retinopathy" in condition_lower:
        condition_specific = [
            "Avoid high-intensity or jarring exercises (heavy lifting, contact sports) "
            "that may increase intraocular pressure.",
            "Consult your ophthalmologist before starting a new exercise programme.",
        ]
    elif "heart" in condition_lower or "cardiovascular" in condition_lower:
        condition_specific = [
            "Get cardiac clearance before starting a new exercise programme.",
            "Start slowly and gradually increase intensity over several weeks.",
            "Stop and seek medical help immediately if you experience chest pain, "
            "shortness of breath, or dizziness.",
        ]

    all_advice = base_advice + glucose_advice + condition_specific
    return {
        "condition": condition,
        "glucose_level_mgdl": glucose_level,
        "recommendations": all_advice,
        "disclaimer": DISCLAIMER.strip(),
    }


def get_medication_reminders(medications: list[str]) -> dict:
    """
    Return medication adherence tips for the listed medications.
    """
    general_tips = [
        "Set daily phone alarms to remind you to take each medication on time.",
        "Use a weekly pill organiser to track whether doses have been taken.",
        "Keep a small supply of your medication with you when travelling.",
        "Never skip doses without consulting your healthcare provider.",
        "Store insulin and other temperature-sensitive medications as directed on the label.",
        "Refill prescriptions a week before they run out to avoid gaps.",
        "Inform your pharmacist about all supplements and over-the-counter medications you take.",
    ]

    medication_specific: list[str] = []
    for med in medications:
        med_lower = med.lower()
        if "insulin" in med_lower:
            medication_specific += [
                f"[{med}] Rotate injection sites to prevent lipohypertrophy.",
                f"[{med}] Check expiry dates and never use cloudy rapid-acting insulin.",
                f"[{med}] Store unopened vials/pens in the refrigerator; opened insulin can be kept at room temperature for up to 28–30 days.",
            ]
        elif "metformin" in med_lower:
            medication_specific += [
                f"[{med}] Take with food to minimise gastrointestinal side effects.",
                f"[{med}] Stay well hydrated and inform your doctor before any contrast imaging procedures.",
            ]
        elif any(x in med_lower for x in ["glipizide", "glyburide", "glimepiride", "sulfonylurea"]):
            medication_specific += [
                f"[{med}] This medication can cause hypoglycaemia — always carry a fast-acting glucose source.",
                f"[{med}] Take as directed relative to meals to optimise glucose control.",
            ]
        elif any(x in med_lower for x in ["sglt2", "empagliflozin", "dapagliflozin", "canagliflozin"]):
            medication_specific += [
                f"[{med}] Drink plenty of water — this class of drug increases urination.",
                f"[{med}] Monitor for signs of urinary tract or genital infections.",
            ]
        elif any(x in med_lower for x in ["glp", "semaglutide", "liraglutide", "dulaglutide", "ozempic", "trulicity"]):
            medication_specific += [
                f"[{med}] Inject on the same day each week (for weekly formulations).",
                f"[{med}] Nausea is common initially — start with a low dose as prescribed and eat smaller meals.",
            ]

    all_tips = general_tips + medication_specific
    return {
        "medications": medications,
        "reminders": all_tips,
        "disclaimer": DISCLAIMER.strip(),
    }


# ---------------------------------------------------------------------------
# Tool schemas (Anthropic format)
# ---------------------------------------------------------------------------

RECOMMENDATION_TOOLS = [
    {
        "name": "get_dietary_advice",
        "description": (
            "Provide personalised dietary recommendations for a diabetes patient "
            "based on their condition and HbA1c level."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "condition": {
                    "type": "string",
                    "description": (
                        "The patient's primary condition or concern "
                        "(e.g., 'type 2 diabetes', 'diabetes with nephropathy')."
                    ),
                },
                "hba1c": {
                    "type": "number",
                    "description": "The patient's HbA1c percentage (optional).",
                },
            },
            "required": ["condition"],
        },
    },
    {
        "name": "get_exercise_recommendations",
        "description": (
            "Provide personalised exercise recommendations for a diabetes patient "
            "based on their condition and current glucose level."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "condition": {
                    "type": "string",
                    "description": "The patient's primary condition or concern.",
                },
                "glucose_level": {
                    "type": "number",
                    "description": "Current blood glucose in mg/dL (optional).",
                },
            },
            "required": ["condition"],
        },
    },
    {
        "name": "get_medication_reminders",
        "description": "Return medication adherence tips for the patient's listed medications.",
        "input_schema": {
            "type": "object",
            "properties": {
                "medications": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of medication names the patient is currently taking.",
                }
            },
            "required": ["medications"],
        },
    },
]

# ---------------------------------------------------------------------------
# Dispatch helper
# ---------------------------------------------------------------------------

_TOOL_FUNCTIONS: dict[str, Any] = {
    "get_dietary_advice": get_dietary_advice,
    "get_exercise_recommendations": get_exercise_recommendations,
    "get_medication_reminders": get_medication_reminders,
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
# RecommendationAgent
# ---------------------------------------------------------------------------


class RecommendationAgent:
    """
    Generates personalised diabetes care recommendations using an agentic
    tool-use loop with Claude.
    """

    def __init__(self, client: AsyncAnthropic) -> None:
        self.client = client

    async def recommend(
        self,
        condition: str,
        vitals: dict | None = None,
        medications: list[str] | None = None,
    ) -> dict:
        """
        Generate recommendations for a patient.

        Args:
            condition:    Free-text description of the patient's condition / query.
            vitals:       Optional vitals dict (same schema as VitalsAgent).
            medications:  Optional list of medication name strings.

        Returns:
            {
                "recommendations": str,   # synthesised narrative
                "raw_tool_outputs": list  # each tool's structured output
            }
        """
        vitals = vitals or {}
        medications = medications or []

        # Build context string
        context_lines = [f"Condition / query: {condition}"]
        if vitals.get("hba1c_percent") is not None:
            context_lines.append(f"HbA1c: {vitals['hba1c_percent']}%")
        if vitals.get("blood_glucose_mgdl") is not None:
            context_lines.append(
                f"Blood glucose: {vitals['blood_glucose_mgdl']} mg/dL "
                f"({vitals.get('blood_glucose_type', 'fasting')})"
            )
        if medications:
            context_lines.append(f"Current medications: {', '.join(medications)}")

        user_content = (
            "Using the available tools, provide comprehensive personalised recommendations "
            "for a diabetes patient with the following profile:\n\n"
            + "\n".join(context_lines)
            + "\n\nCall all relevant tools and then synthesise a clear, friendly summary."
        )

        messages: list[dict] = [{"role": "user", "content": user_content}]
        raw_tool_outputs: list[dict] = []
        recommendations: str = ""

        while True:
            response: Message = await self.client.messages.create(
                model=MODEL,
                max_tokens=3000,
                system=(
                    "You are a certified diabetes care and education specialist (CDCES). "
                    "Use the tools available to generate evidence-based, personalised recommendations "
                    "covering diet, exercise, and medication adherence. "
                    "After calling all relevant tools, synthesise the results into a warm, "
                    "encouraging, and actionable patient-friendly response. "
                    "Always append the standard disclaimer about consulting a healthcare provider."
                ),
                tools=RECOMMENDATION_TOOLS,
                messages=messages,
            )

            logger.debug("RecommendationAgent stop_reason=%s", response.stop_reason)
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                for block in response.content:
                    if hasattr(block, "text"):
                        recommendations = block.text
                # Ensure disclaimer is always present
                if DISCLAIMER.strip() not in recommendations:
                    recommendations += DISCLAIMER
                break

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if isinstance(block, ToolUseBlock):
                        result = _dispatch_tool(block.name, block.input)
                        raw_tool_outputs.append({"tool": block.name, "result": result})
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": json.dumps(result),
                            }
                        )
                messages.append({"role": "user", "content": tool_results})
                continue

            logger.warning("RecommendationAgent unexpected stop_reason: %s", response.stop_reason)
            break

        return {"recommendations": recommendations, "raw_tool_outputs": raw_tool_outputs}
