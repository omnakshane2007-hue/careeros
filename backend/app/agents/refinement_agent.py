"""
CareerOS — Refinement Agent
Interprets user pushback/preferences and updates profile constraints,
then explains what changed to trigger re-ranking.
"""
import json
import logging
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

REFINEMENT_PROMPT = """You are the Refinement Agent for CareerOS, an AI career guidance system.

The user has provided feedback or a new preference that should update their career recommendations.

USER FEEDBACK: {refinement_message}

CURRENT PROFILE:
{current_profile}

CURRENT TOP RECOMMENDATIONS:
{current_recommendations}

Your job:
1. Interpret what preference the user is changing
2. Update the profile accordingly
3. Explain what changed in a clear, human-readable way
4. Determine new constraints that should affect re-ranking

Return JSON:
{{
  "understood_preference": "Human-readable description of what preference changed",
  "profile_updates": {{
    "coding_preference": null,
    "budget": null,
    "available_time_per_week": null,
    "constraints": [],
    "preferred_work_style": null,
    "career_goals": null
  }},
  "ranking_instructions": {{
    "penalize_high_coding": false,
    "prioritize_free_courses": false,
    "prioritize_creative": false,
    "prioritize_business": false,
    "time_constraint_months": null,
    "additional_filters": []
  }},
  "change_explanation": "2-3 sentences explaining what changed and why new results will differ",
  "excluded_career_ids": []
}}

Only update profile fields that the user's feedback actually changes.
Set fields to null if they should not be changed.

Common refinement patterns:
- "no coding" → coding_preference: "none", penalize_high_coding: true
- "cheaper" / "free" → budget: "free only", prioritize_free_courses: true
- "creative" → preferred_work_style: "creative", prioritize_creative: true
- "less time" → reduce available_time_per_week
- "don't like X career" → add to excluded_career_ids
- "business focused" → prioritize_business: true
"""


async def run_refinement_agent(
    refinement_message: str,
    current_profile: dict,
    current_recommendations: list,
) -> dict:
    """
    Process user refinement/pushback and return updated preferences.
    """
    prompt = REFINEMENT_PROMPT.format(
        refinement_message=refinement_message,
        current_profile=json.dumps(current_profile, indent=2),
        current_recommendations=json.dumps(
            [{"career_name": r.get("career_name"), "score": r.get("compatibility_score")}
             for r in current_recommendations[:3]],
            indent=2
        ),
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        return {**result, "provider": provider}
    except Exception as e:
        logger.error(f"Refinement agent error: {e}")
        # Fallback — basic keyword detection
        msg_lower = refinement_message.lower()
        profile_updates = {}
        ranking_instructions = {
            "penalize_high_coding": False,
            "prioritize_free_courses": False,
            "prioritize_creative": False,
            "prioritize_business": False,
        }

        if any(kw in msg_lower for kw in ["no code", "no coding", "don't code", "hate coding", "without coding", "less coding", "not coding-heavy", "don't want a very coding-heavy", "coding-heavy"]):
            profile_updates["coding_preference"] = "low"
            ranking_instructions["penalize_high_coding"] = True

        if any(kw in msg_lower for kw in ["free", "cheap", "budget", "no money", "affordable", "free options", "mostly free"]):
            profile_updates["budget"] = "free only"
            ranking_instructions["prioritize_free_courses"] = True

        if any(kw in msg_lower for kw in ["creative", "art", "design", "visual"]):
            profile_updates["preferred_work_style"] = "creative"
            ranking_instructions["prioritize_creative"] = True

        if any(kw in msg_lower for kw in ["business", "management", "leadership"]):
            profile_updates["preferred_work_style"] = "business"
            ranking_instructions["prioritize_business"] = True

        return {
            "understood_preference": f"Updated preferences based on: {refinement_message[:100]}",
            "profile_updates": profile_updates,
            "ranking_instructions": ranking_instructions,
            "change_explanation": "Your preferences have been updated and recommendations will be re-evaluated.",
            "excluded_career_ids": [],
            "provider": "none",
        }
