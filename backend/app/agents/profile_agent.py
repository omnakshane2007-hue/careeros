"""
CareerOS — Profile Analysis Agent
Analyzes profile completeness, detects specific gaps, provides starter roadmap insights,
and asks targeted, non-repetitive follow-up questions.
"""
import json
import logging
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

PROFILE_ANALYSIS_PROMPT = """You are the Profile Analysis Agent for CareerOS, an Agentic AI Career Counselor.

Analyze the accumulated student profile and decide whether we have enough information to generate top 3 recommendations, or what specific, targeted follow-up question to ask.

ACCUMULATED PROFILE:
{profile}

COMPLETENESS SCORE: {completeness_score}
MISSING FIELDS: {missing_fields}

Decision Guidelines:
1. "proceed" if completeness_score >= 60 OR (interests/goals exist AND skills/background are known).
2. "follow_up" if key information is missing (e.g. only career interest stated without skills, or skills stated without career direction).

Follow-up Rules:
- If a career goal or strong interest is detected (e.g. Ethical Hacking, AI, Design), give an encouraging 1-2 sentence roadmap starter and ask specifically about their current knowledge (e.g. Linux, Python) and background.
- If skills are known (e.g. Python, Linux), acknowledge them and ask ONLY about remaining gaps (e.g. academic background, hours per week).
- NEVER ask a generic 5-part questionnaire.
- NEVER repeat a question the user already answered.

Return ONLY valid JSON:
{{
  "decision": "proceed" or "follow_up",
  "rationale": "Brief internal explanation",
  "conflicts_detected": [],
  "strengths_identified": [],
  "follow_up_question": "Targeted, conversational question or null",
  "analysis_summary": "1-2 sentence profile summary for display in the visible reasoning trace",
  "identified_intent": "Summary of primary career direction"
}}
"""


async def run_profile_agent(profile: dict, completeness_score: int, missing_fields: list) -> dict:
    """
    Analyze profile sufficiency and return next step.
    """
    prompt = PROFILE_ANALYSIS_PROMPT.format(
        profile=json.dumps(profile, indent=2),
        completeness_score=completeness_score,
        missing_fields=json.dumps(missing_fields),
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        # Ensure follow-up question is non-empty if decision is follow_up
        if result.get("decision") == "follow_up" and not result.get("follow_up_question"):
            result["follow_up_question"] = _generate_targeted_followup(profile)
        return {**result, "provider": provider}
    except Exception as e:
        logger.warning(f"Profile agent LLM fallback: {e}")
        return _fallback_profile_analysis(profile, completeness_score)


def _generate_targeted_followup(profile: dict) -> str:
    """Generate dynamic, contextual follow-up questions tailored to exact missing info."""
    goals = profile.get("career_goals", [])
    interests = profile.get("interests", [])
    skills = profile.get("current_skills", [])
    academic = profile.get("academic_background", "")
    time_avail = profile.get("available_time_per_week", "")

    # Case 1: Ethical Hacking / Cybersecurity goal with no skills yet
    if any("hack" in g.lower() or "cyber" in g.lower() for g in goals + interests) and not skills:
        return (
            "Great choice! Ethical hacking is a high-demand cybersecurity field focused on finding and fixing security vulnerabilities.\n\n"
            "A standard learning roadmap starts with:\n"
            "1. Linux & Networking fundamentals\n"
            "2. Python or Bash scripting basics\n"
            "3. Web application security (OWASP)\n"
            "4. Hands-on labs (TryHackMe / PortSwigger)\n\n"
            "To personalize this path for you:\n"
            "• Do you currently have any experience with Linux, Python, or networking?\n"
            "• What is your academic background?"
        )

    # Case 2: AI / Machine Learning goal with no skills yet
    if any("ai" in g.lower() or "machine learning" in g.lower() for g in goals + interests) and not skills:
        return (
            "Artificial Intelligence is an exciting, high-growth field! A typical roadmap spans Python, data analysis, math/statistics, and machine learning models.\n\n"
            "To tailor the best path for you:\n"
            "• What is your current experience with programming (Python, math, etc.)?\n"
            "• What is your academic background?"
        )

    # Case 3: Skills exist, but academic background or time is missing
    if skills and not academic:
        skills_str = ", ".join(skills[:3])
        return (
            f"Great foundation! Knowing **{skills_str}** will help you progress quickly.\n\n"
            "To finalize your recommendations:\n"
            "• What is your academic background or current education level?\n"
            "• How many hours per week can you dedicate to learning?"
        )

    # Case 4: Academic background exists, but skills or time is missing
    if academic and not time_avail:
        return (
            f"Understood! With your **{academic}** background, how many hours per week can you dedicate to learning, and do you prefer mostly free learning resources?"
        )

    # General fallback
    return "Could you tell me a bit about your current technical skills and how many hours per week you have available for learning?"


def _fallback_profile_analysis(profile: dict, score: int) -> dict:
    """Heuristic rule-based profile evaluator."""
    has_goals = bool(profile.get("career_goals") or profile.get("interests"))
    has_skills = bool(profile.get("current_skills"))
    has_academic = bool(profile.get("academic_background") or profile.get("education_level"))
    
    # Ready to proceed if we have (goals/interests AND skills) OR score >= 60
    if (has_goals and has_skills and has_academic) or score >= 60:
        return {
            "decision": "proceed",
            "rationale": "Sufficient profile data collected to generate precision matches",
            "conflicts_detected": [],
            "strengths_identified": profile.get("current_skills", []),
            "follow_up_question": None,
            "analysis_summary": f"Profile complete with {len(profile.get('interests', []))} interests, {len(profile.get('current_skills', []))} skills.",
            "identified_intent": ", ".join(profile.get("career_goals", profile.get("interests", []))),
            "provider": "heuristic",
        }
    else:
        return {
            "decision": "follow_up",
            "rationale": "Gathering key missing profile data",
            "conflicts_detected": [],
            "strengths_identified": profile.get("current_skills", []),
            "follow_up_question": _generate_targeted_followup(profile),
            "analysis_summary": f"Career direction noted: {', '.join(profile.get('career_goals', profile.get('interests', ['Exploring'])))}; checking skills and background.",
            "identified_intent": ", ".join(profile.get("career_goals", profile.get("interests", []))),
            "provider": "heuristic",
        }
