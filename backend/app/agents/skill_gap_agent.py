"""
CareerOS — Skill Gap Agent
Identifies matched skills and skill gaps between user profile and target careers.
"""
import json
import logging
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

SKILL_GAP_PROMPT = """You are the Skill Gap Agent for CareerOS, an AI career guidance system.

Analyze the skill gaps between a student's current skills and the skills needed for their top career matches.

USER PROFILE:
{profile}

TOP CAREER MATCHES:
{top_careers}

For each career, identify:
1. Which of the user's existing skills are directly applicable (matched_skills)
2. Which required skills the user is missing (skill_gaps)
3. A brief bridging note about the most important skill to develop first

Return JSON:
{{
  "skill_analysis": [
    {{
      "career_id": "",
      "matched_skills": [],
      "skill_gaps": [],
      "transferable_skills": [],
      "priority_gap": "",
      "gap_severity": "low" | "medium" | "high"
    }}
  ]
}}

Be generous in identifying transferable skills — e.g., "problem solving" transfers to most technical roles,
"communication" transfers to business roles, "creativity" transfers to design roles.
"""


async def run_skill_gap_agent(profile: dict, top_careers: list, career_paths_map: dict) -> dict:
    """
    Identify matched skills and gaps for top career matches.
    """
    # Build context with career skill requirements
    career_skill_context = []
    for career in top_careers[:3]:
        career_id = career["career_id"]
        career_data = career_paths_map.get(career_id, {})
        career_skill_context.append({
            "career_id": career_id,
            "career_name": career_data.get("career_name", career_id),
            "required_skills": career_data.get("required_skills", []),
            "optional_skills": career_data.get("optional_skills", []),
        })

    prompt = SKILL_GAP_PROMPT.format(
        profile=json.dumps(profile, indent=2),
        top_careers=json.dumps(career_skill_context, indent=2),
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        return {**result, "provider": provider}
    except Exception as e:
        logger.error(f"Skill gap agent error: {e}")
        # Fallback skill gap analysis
        user_skills = [s.lower() for s in profile.get("current_skills", [])]
        skill_analysis = []
        for career in top_careers[:3]:
            career_id = career["career_id"]
            career_data = career_paths_map.get(career_id, {})
            required = career_data.get("required_skills", [])
            matched = [s for s in required if any(us in s.lower() or s.lower() in us for us in user_skills)]
            gaps = [s for s in required if s not in matched]
            skill_analysis.append({
                "career_id": career_id,
                "matched_skills": matched[:5],
                "skill_gaps": gaps[:5],
                "transferable_skills": [],
                "priority_gap": gaps[0] if gaps else "None",
                "gap_severity": "medium",
            })
        return {
            "skill_analysis": skill_analysis,
            "provider": "none",
        }
