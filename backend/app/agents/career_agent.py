"""
CareerOS — Career Matching Agent
Scores and ranks career paths from the local knowledge base against user profile.
"""
import json
import logging
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

CAREER_MATCHING_PROMPT = """You are the Career Matching Agent for CareerOS, an AI career guidance system.

Rank the top matching careers for this student from the available options.

USER PROFILE:
{profile}

AVAILABLE CAREER PATHS:
{careers}

Evaluation Criteria:
- Interest alignment (interests vs career domain)
- Skill alignment (current skills vs requirements)
- Coding intensity preference (if user dislikes/prefers low coding, penalize high coding careers; if user likes coding/AI, boost technical paths)
- Budget feasibility & available learning time

Return a JSON object with the TOP 5-7 best matching careers in descending order of compatibility score (0-100):
{{
  "ranked_careers": [
    {{
      "career_id": "exact_id_from_list",
      "score": 92,
      "ranking_rationale": "1-2 sentences explaining why this matches their specific interests and skills"
    }}
  ],
  "total_evaluated": {total_careers},
  "relevant_count": 7,
  "matching_notes": "Summary of matching rationale"
}}
"""


async def run_career_agent(profile: dict, career_paths: list) -> dict:
    """
    Score and rank career paths against the user profile.
    Returns ranked list with scores.
    """
    # Compact representation to keep tokens low and responses ultra fast
    compact_careers = [
        {
            "id": c["id"],
            "name": c["career_name"],
            "intensity": c.get("coding_intensity", "medium"),
            "skills": c.get("required_skills", [])[:5],
            "interests": c.get("interests", [])[:5],
        }
        for c in career_paths
    ]

    prompt = CAREER_MATCHING_PROMPT.format(
        profile=json.dumps(profile, indent=2),
        careers=json.dumps(compact_careers, indent=2),
        total_careers=len(career_paths),
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        ranked = result.get("ranked_careers", [])
        if not ranked:
            ranked = _fallback_rank(profile, career_paths)
            result["ranked_careers"] = ranked
        return {**result, "provider": provider}
    except Exception as e:
        logger.error(f"Career matching agent error: {e}")
        ranked = _fallback_rank(profile, career_paths)
        return {
            "ranked_careers": ranked,
            "total_evaluated": len(career_paths),
            "relevant_count": len([r for r in ranked if r["score"] >= 50]),
            "matching_notes": "Ranked using fallback keyword matching",
            "provider": "none",
        }


def _fallback_rank(profile: dict, careers: list) -> list:
    """Keyword and goal-aware fallback ranking."""
    interests = [i.lower() for i in profile.get("interests", [])]
    goals = [g.lower() for g in profile.get("career_goals", [])]
    skills = [s.lower() for s in profile.get("current_skills", [])]
    coding_pref = profile.get("coding_preference", "medium").lower()

    ranked = []
    for career in careers:
        score = 40
        c_name = career.get("career_name", "").lower()
        c_id = career.get("id", "").lower()
        career_interests = [i.lower() for i in career.get("interests", [])]
        career_skills = [s.lower() for s in career.get("required_skills", [])]

        # Explicit Goal match (highest weight)
        if any(g in c_name or g in c_id or any(g in ci for ci in career_interests) for g in goals):
            score += 30

        # Interest overlap
        overlap = sum(1 for i in interests if any(i in ci or ci in i or i in c_name for ci in career_interests))
        score += min(overlap * 10, 25)

        # Skill overlap
        skill_overlap = sum(1 for s in skills if any(s in cs.lower() for cs in career_skills))
        score += min(skill_overlap * 7, 20)

        # Coding preference alignment
        ci = career.get("coding_intensity", "medium")
        if coding_pref in ["none", "low"] and ci == "high":
            score -= 30
        elif coding_pref in ["none", "low"] and ci in ["none", "low"]:
            score += 15
        elif coding_pref == "high" and ci == "high":
            score += 15

        ranked.append({
            "career_id": career["id"],
            "score": min(max(score, 15), 98),
            "ranking_rationale": f"Strong alignment with your profile interests in {', '.join(interests[:2]) or c_name} and goals.",
        })

    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked
