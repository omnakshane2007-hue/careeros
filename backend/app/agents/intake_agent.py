"""
CareerOS — Intake Agent
Structures raw user input into a persistent career profile with deep natural language intent extraction.
"""
import json
import logging
import re
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

INTAKE_PROMPT = """You are the Intake Agent for CareerOS, an intelligent Agentic AI Career Counselor.

Your job is to analyze the user's natural language message, extract explicit and implicit career preferences, and update their structured profile.

USER MESSAGE:
{message}

CURRENT ACCUMULATED PROFILE:
{existing_profile}

CONVERSATION HISTORY:
{history}

Extraction Rules:
1. Infer underlying interests and career goals even from natural questions (e.g. "how to be an ethical hacker" -> interests: ["Cybersecurity", "Ethical Hacking"], career_goals: ["Ethical Hacker"]).
2. "I want to work with AI" -> interests: ["Artificial Intelligence", "Machine Learning"], career_goals: ["AI / Machine Learning Engineer"].
3. "I love designing apps" -> interests: ["UI/UX Design", "Product Design"].
4. "I don't know coding but I like technology" -> interests: ["Technology"], coding_preference: "low".
5. "I want a high salary job with less coding" -> constraints: ["high salary"], coding_preference: "low".
6. DO NOT return empty arrays if the user expressed a clear intent or query about a field.
7. Only return newly extracted fields (we will merge them additively).

Return ONLY valid JSON matching this schema:
{{
  "extracted": {{
    "interests": [],
    "current_skills": [],
    "career_goals": [],
    "academic_background": "",
    "education_level": "",
    "preferred_work_style": "",
    "budget": "",
    "available_time_per_week": "",
    "coding_preference": "",
    "constraints": []
  }},
  "detected_missing": [],
  "profile_completeness_score": 0,
  "extraction_notes": "Summary of extracted intent"
}}
"""


async def run_intake_agent(
    message: str,
    existing_profile: dict,
    conversation_history: list,
) -> dict:
    """
    Extract intent and merge with existing profile.
    """
    prompt = INTAKE_PROMPT.format(
        message=message,
        existing_profile=json.dumps(existing_profile, indent=2),
        history=json.dumps(conversation_history[-6:], indent=2) if conversation_history else "[]",
    )

    try:
        result, provider = await llm_generate(prompt, expect_json=True)
        extracted = result.get("extracted", {})
        
        # If LLM returned empty interests/skills despite clear keywords, apply heuristic enrichment
        if not extracted.get("interests") and not extracted.get("career_goals"):
            heuristic = _heuristic_extract(message, {})
            if heuristic.get("profile", {}).get("interests"):
                extracted["interests"] = heuristic["profile"]["interests"]
            if heuristic.get("profile", {}).get("career_goals"):
                extracted["career_goals"] = heuristic["profile"]["career_goals"]
            if heuristic.get("profile", {}).get("current_skills"):
                extracted["current_skills"] = heuristic["profile"]["current_skills"]

        merged_profile = _merge_profiles(existing_profile, extracted)
        completeness = _calculate_completeness(merged_profile)

        return {
            "merged_profile": merged_profile,
            "detected_missing": _find_missing_fields(merged_profile),
            "completeness_score": max(completeness, result.get("profile_completeness_score", 0)),
            "extraction_notes": result.get("extraction_notes", ""),
            "provider": provider,
        }
    except Exception as e:
        logger.warning(f"Intake agent LLM fallback: {e}")
        heuristic = _heuristic_extract(message, existing_profile)
        merged = heuristic["profile"]
        return {
            "merged_profile": merged,
            "detected_missing": heuristic["missing"],
            "completeness_score": heuristic["score"],
            "extraction_notes": "Extracted via pattern & intent analysis",
            "provider": "heuristic",
        }


def _merge_profiles(existing: dict, newly_extracted: dict) -> dict:
    """Additive merge that guarantees no historical profile information is lost."""
    merged = dict(existing)
    
    # List fields: append and deduplicate preserving case
    list_fields = ["interests", "current_skills", "career_goals", "constraints", "work_preferences"]
    for field in list_fields:
        existing_items = merged.get(field, [])
        if isinstance(existing_items, str):
            existing_items = [existing_items] if existing_items else []
            
        new_items = newly_extracted.get(field, [])
        if isinstance(new_items, str):
            new_items = [new_items] if new_items else []
            
        if new_items:
            combined = existing_items + [item for item in new_items if item and item not in existing_items]
            merged[field] = combined

    # Scalar fields: only overwrite if new value is non-empty string
    scalar_fields = [
        "academic_background", "education_level", "preferred_work_style",
        "budget", "available_time_per_week", "coding_preference", "location_preference"
    ]
    for field in scalar_fields:
        val = newly_extracted.get(field)
        if val and isinstance(val, str) and val.strip():
            merged[field] = val.strip()
            
    return merged


def _calculate_completeness(profile: dict) -> int:
    """Compute weighted profile completeness."""
    score = 0
    if profile.get("interests"): score += 30
    if profile.get("career_goals"): score += 25
    if profile.get("current_skills"): score += 20
    if profile.get("academic_background"): score += 15
    if profile.get("education_level"): score += 5
    if profile.get("budget"): score += 5
    if profile.get("available_time_per_week"): score += 10
    if profile.get("coding_preference"): score += 5
    return min(score, 100)


def _find_missing_fields(profile: dict) -> list:
    """Find essential missing fields for targeted follow-up."""
    missing = []
    if not profile.get("current_skills"): missing.append("current_skills")
    if not profile.get("academic_background") and not profile.get("education_level"): missing.append("academic_background")
    if not profile.get("available_time_per_week"): missing.append("available_time_per_week")
    if not profile.get("budget"): missing.append("budget")
    return missing


def _heuristic_extract(message: str, existing_profile: dict) -> dict:
    """Semantic intent & keyword fallback extractor."""
    profile = dict(existing_profile)
    msg_lower = message.lower()

    # 1. Cybersecurity & Ethical Hacking
    if any(kw in msg_lower for kw in ["ethical hack", "ethical hacker", "ethical hacking", "hacker", "hacking", "cybersecurity", "cyber security", "penetration test", "soc analyst", "infosec"]):
        _add_list_items(profile, "interests", ["Cybersecurity", "Ethical Hacking"])
        _add_list_items(profile, "career_goals", ["Ethical Hacker"])

    # 2. AI & Machine Learning
    if any(kw in msg_lower for kw in ["ai", "artificial intelligence", "machine learning", "deep learning", "neural network", "llm", "nlp"]):
        _add_list_items(profile, "interests", ["Artificial Intelligence", "Machine Learning"])
        if "engineer" in msg_lower or "want to work" in msg_lower or "become" in msg_lower:
            _add_list_items(profile, "career_goals", ["AI / Machine Learning Engineer"])

    # 3. Data Science & Analytics
    if any(kw in msg_lower for kw in ["data scientist", "data science", "data analyst", "analytics", "data analysis", "big data"]):
        _add_list_items(profile, "interests", ["Data Science", "Analytics"])
        if "analyst" in msg_lower:
            _add_list_items(profile, "career_goals", ["Data Analyst"])
        elif "scientist" in msg_lower:
            _add_list_items(profile, "career_goals", ["Data Scientist"])

    # 4. Design / UX / UI
    if any(kw in msg_lower for kw in ["design", "ui", "ux", "ui/ux", "product design", "figma", "user experience"]):
        _add_list_items(profile, "interests", ["UI/UX Design", "Product Design"])
        _add_list_items(profile, "career_goals", ["UX/UI Designer"])

    # 5. Software & Web Development
    if any(kw in msg_lower for kw in ["software developer", "software engineer", "web dev", "full stack", "frontend", "backend"]):
        _add_list_items(profile, "interests", ["Software Development"])
        _add_list_items(profile, "career_goals", ["Software Developer"])

    # 6. Business & Product Management
    if any(kw in msg_lower for kw in ["product manager", "pm", "product management"]):
        _add_list_items(profile, "interests", ["Product Strategy", "Technology"])
        _add_list_items(profile, "career_goals", ["Product Manager"])
    elif "business analyst" in msg_lower:
        _add_list_items(profile, "interests", ["Business Analysis"])
        _add_list_items(profile, "career_goals", ["Business Analyst"])

    # 7. Cloud & DevOps
    if any(kw in msg_lower for kw in ["cloud", "devops", "aws", "azure", "kubernetes"]):
        _add_list_items(profile, "interests", ["Cloud Computing", "DevOps"])

    # Technical Skills Detection
    skill_map = {
        "python": "Python",
        "javascript": "JavaScript",
        "js": "JavaScript",
        "linux": "Linux",
        "bash": "Bash",
        "networking": "Networking",
        "tcp": "Networking",
        "sql": "SQL",
        "react": "React",
        "html": "HTML",
        "css": "CSS",
        "c++": "C++",
        "java": "Java",
        "docker": "Docker",
        "git": "Git",
        "figma": "Figma",
        "excel": "Excel",
        "statistics": "Statistics",
    }
    for kw, skill_name in skill_map.items():
        # Match whole words to avoid sub-word false positives
        if re.search(rf'\b{re.escape(kw)}\b', msg_lower):
            _add_list_items(profile, "current_skills", [skill_name])

    # Academic background
    if any(kw in msg_lower for kw in ["cs student", "computer science", "studying cs"]):
        profile["academic_background"] = "Computer Science"
        profile["education_level"] = "Undergraduate Student"
    elif "second year" in msg_lower or "2nd year" in msg_lower:
        profile["education_level"] = "2nd Year Undergraduate"

    # Budget
    if any(kw in msg_lower for kw in ["limited budget", "free", "no money", "cheap", "affordable", "free options", "mostly free"]):
        profile["budget"] = "free / limited budget"

    # Time available
    time_match = re.search(r'(\d+)\s*(?:hours|hrs|hr)\s*(?:per|a)?\s*(?:week|wk)?', msg_lower)
    if time_match:
        profile["available_time_per_week"] = f"{time_match.group(1)} hours/week"

    # Coding preference
    if any(kw in msg_lower for kw in ["don't want coding", "no coding", "hate coding", "without coding", "less coding", "not coding-heavy"]):
        profile["coding_preference"] = "low"
    elif any(kw in msg_lower for kw in ["love coding", "enjoy programming", "python", "high coding"]):
        profile["coding_preference"] = "high"

    score = _calculate_completeness(profile)
    return {
        "profile": profile,
        "missing": _find_missing_fields(profile),
        "score": score,
    }


def _add_list_items(profile: dict, field: str, items: list):
    current = profile.get(field, [])
    if isinstance(current, str):
        current = [current] if current else []
    for it in items:
        if it not in current:
            current.append(it)
    profile[field] = current
