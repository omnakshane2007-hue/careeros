"""
CareerOS — Learning Path Agent
Selects and personalizes course/certification recommendations
based on user budget, available time, and skill gaps.
"""
import json
import logging
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

LEARNING_PATH_PROMPT = """You are the Learning Path Agent for CareerOS, an AI career guidance system.

Select and personalize learning recommendations for each of the user's top career matches.
Consider the user's budget, available time per week, and identified skill gaps.

USER CONSTRAINTS:
- Budget: {budget}
- Available time per week: {available_time}
- Key skill gaps per career: {skill_gaps}

AVAILABLE COURSES FOR TOP CAREERS:
{career_courses}

For each career, select the BEST 2-3 courses/certifications and estimate:
- How long it would take given their available time
- Whether it fits their budget
- What specific skill gap it addresses

Return JSON:
{{
  "learning_recommendations": [
    {{
      "career_id": "",
      "selected_courses": [
        {{
          "name": "",
          "provider": "",
          "type": "course" | "certification",
          "cost_category": "free" | "paid",
          "approximate_cost": "",
          "url": "",
          "relevance_reason": "",
          "estimated_duration": "",
          "addresses_skill": ""
        }}
      ],
      "time_estimate": "",
      "budget_note": "",
      "priority_action": ""
    }}
  ]
}}

Budget interpretation:
- "free only" or "limited" → prioritize free courses heavily, only include paid if essential
- "willing to invest" → include best courses regardless of cost
- "no constraint" → recommend best quality regardless of price
"""


async def run_learning_agent(profile: dict, top_careers: list, career_paths_map: dict, skill_gaps: list) -> dict:
    """
    Select and personalize learning recommendations for top careers.
    """
    # Build course context
    career_courses_context = []
    for career in top_careers[:3]:
        career_id = career["career_id"]
        career_data = career_paths_map.get(career_id, {})
        career_courses_context.append({
            "career_id": career_id,
            "career_name": career_data.get("career_name", career_id),
            "available_courses": career_data.get("courses", []),
        })

    # Simplify skill gaps for prompt
    skill_gap_summary = {
        sg["career_id"]: sg.get("skill_gaps", [])[:4]
        for sg in skill_gaps
        if "career_id" in sg
    }

    prompt = LEARNING_PATH_PROMPT.format(
        budget=profile.get("budget", "not specified"),
        available_time=profile.get("available_time_per_week", "not specified"),
        skill_gaps=json.dumps(skill_gap_summary, indent=2),
        career_courses=json.dumps(career_courses_context, indent=2),
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        return {**result, "provider": provider}
    except Exception as e:
        logger.error(f"Learning path agent error: {e}")
        # Fallback — return all courses unfiltered
        budget = profile.get("budget", "").lower()
        is_budget_limited = any(kw in budget for kw in ["free", "limited", "low", "no money", "broke"])

        learning_recommendations = []
        for career in top_careers[:3]:
            career_id = career["career_id"]
            career_data = career_paths_map.get(career_id, {})
            courses = career_data.get("courses", [])
            # Filter by budget if needed
            if is_budget_limited:
                selected = [c for c in courses if c.get("cost_category") == "free"][:2]
                if not selected:
                    selected = courses[:1]  # at least one
            else:
                selected = courses[:3]

            learning_recommendations.append({
                "career_id": career_id,
                "selected_courses": [
                    {**c, "relevance_reason": "Recommended for skill development", "estimated_duration": "3-6 months", "addresses_skill": "Core requirements"}
                    for c in selected
                ],
                "time_estimate": "3-6 months",
                "budget_note": "Budget-appropriate selection" if is_budget_limited else "Best available resources",
                "priority_action": f"Start with {selected[0]['name'] if selected else 'foundational courses'}",
            })

        return {
            "learning_recommendations": learning_recommendations,
            "provider": "none",
        }
