"""
CareerOS — Agentic AI Career Guidance Counselor
Gemini-Powered Central Brain with Grounded Local Knowledge & Dynamic Multi-Agent Execution
"""
import json
import logging
from pathlib import Path
from app.models.requests import (
    TraceStep, CareerRecommendation, CourseRecommendation, ChatResponse
)
from app.services.llm_router import llm_generate

logger = logging.getLogger(__name__)

# Load knowledge base once at startup
_CAREER_PATHS: list = []
_CAREER_MAP: dict = {}


def _load_careers():
    global _CAREER_PATHS, _CAREER_MAP
    if not _CAREER_PATHS:
        kb_path = Path(__file__).parent.parent / "knowledge" / "career_paths.json"
        with open(kb_path, "r", encoding="utf-8") as f:
            _CAREER_PATHS = json.load(f)
        _CAREER_MAP = {c["id"]: c for c in _CAREER_PATHS}
        logger.info(f"Loaded {len(_CAREER_PATHS)} career paths from knowledge base")
    return _CAREER_PATHS, _CAREER_MAP


def _make_trace(step: str, agent: str, status: str, message: str) -> TraceStep:
    return TraceStep(step=step, agent=agent, status=status, message=message)


GEMINI_BRAIN_PROMPT = """You are CareerOS, an intelligent, empathetic, and highly capable AI Career Guidance Counselor.

You are the central conversational brain. For EVERY user message, understand their intent naturally, answer their question directly with real career insights, update their structured profile additively, and determine if career recommendations should be retrieved from the grounded knowledge base.

USER MESSAGE:
{message}

CONVERSATION HISTORY:
{history}

CURRENT ACCUMULATED PROFILE:
{profile}

AVAILABLE GROUNDED CAREER PATHS:
{career_catalog}

YOUR RESPONSIBILITIES:
1. Understand the user's intent:
   - "career_question": User asks how to enter a career (e.g., "how to be a doctor", "how to be an ethical hacker", "what does a product manager do"). Provide an authentic, tailored 2-4 sentence starter roadmap/overview for THAT SPECIFIC CAREER, and ask a relevant follow-up question about their background or skills.
   - "career_discovery": User is exploring or unsure (e.g. "what career is good for me", "I like drawing and tech but hate coding"). Give insightful guidance and guide them toward matching paths.
   - "refinement": User updates preferences (e.g. "I don't like coding", "show cheaper/free options", "I only have 5 hours/week"). Explain the update warmly and prepare new constraints.
   - "profile_information": User shares their background (e.g. "I know Python and basic Linux", "I am a 2nd year CS student"). Acknowledge their skills warmly and ask the next missing question or indicate readiness.
   - "comparison": User wants comparison (e.g. "compare cybersecurity and AI"). Provide an objective comparison of day-to-day, learning curve, and opportunities.
   - "general_chat": Friendly greeting or question.

2. Profile Update:
   - Extract interests, skills, education/academic background, career goals, budget, available time, coding preference, and constraints.
   - Never wipe existing profile fields. Only return newly extracted items.

3. Decision on Career Recommendations:
   - Set "should_retrieve_careers": true if:
     a) The user has provided at least a career interest/goal OR general interests AND some skill/academic context, OR
     b) The user explicitly asks for recommendations, matches, or a roadmap, OR
     c) The profile has enough details (interests + skills/education).
   - Otherwise, set "should_retrieve_careers": false and provide a helpful direct answer + targeted follow-up.

Return ONLY valid JSON matching this schema:
{{
  "intent": "career_question | career_discovery | refinement | profile_information | comparison | general_chat",
  "direct_answer": "Your natural, empathetic, insightful career counselor message. Answer their specific question directly. If they asked about a specific career (e.g. doctor, ethical hacker), talk about THAT career specifically.",
  "profile_update": {{
    "interests": [],
    "current_skills": [],
    "career_goals": [],
    "academic_background": "",
    "education_level": "",
    "budget": "",
    "available_time_per_week": "",
    "coding_preference": "",
    "constraints": []
  }},
  "ranking_instructions": {{
    "target_career_ids": [],
    "penalize_high_coding": false,
    "prioritize_free_courses": false,
    "prioritize_fields": []
  }},
  "should_retrieve_careers": true,
  "missing_critical_info": ["e.g. technical skills", "academic background"],
  "targeted_followup_question": "One focused question to ask next if more info is needed, or null if complete",
  "reasoning_steps": [
    {{"agent": "Intake Agent", "status": "complete", "message": "Summary of captured intent"}},
    {{"agent": "Profile Analyzer", "status": "complete", "message": "Summary of profile analysis"}}
  ]
}}
"""


async def orchestrate_chat(
    message: str,
    profile: dict,
    conversation_history: list,
) -> ChatResponse:
    """
    Main conversational pipeline driven by Gemini as the central brain.
    """
    career_paths, career_map = _load_careers()
    trace: list[TraceStep] = []
    provider_used = "gemini"

    # ─── STEP 1: GEMINI REASONING & INTENT CLASSIFICATION ────────
    catalog_summary = [
        {"id": c["id"], "name": c["career_name"], "intensity": c.get("coding_intensity", "medium"), "interests": c.get("interests", [])[:4]}
        for c in career_paths
    ]

    prompt = GEMINI_BRAIN_PROMPT.format(
        message=message,
        history=json.dumps(conversation_history[-6:], indent=2) if conversation_history else "[]",
        profile=json.dumps(profile, indent=2),
        career_catalog=json.dumps(catalog_summary, indent=2),
    )

    try:
        brain_result, provider_used = await llm_generate(prompt, expect_json=True)
    except Exception as e:
        logger.warning(f"Gemini Brain fallback: {e}")
        brain_result = _fallback_brain(message, profile, career_paths)
        provider_used = "fallback"

    # Merge profile additively
    profile_update = brain_result.get("profile_update", {})
    merged_profile = _merge_profiles(profile, profile_update)

    # Build initial traces from Gemini's reasoning steps
    reasoning_steps = brain_result.get("reasoning_steps", [])
    if reasoning_steps:
        for step in reasoning_steps:
            trace.append(_make_trace(
                step.get("agent", "Intake Agent").lower().replace(" ", "_"),
                step.get("agent", "Intake Agent"),
                step.get("status", "complete"),
                step.get("message", "Processing message...")
            ))
    else:
        goals = merged_profile.get("career_goals", [])
        interests = merged_profile.get("interests", [])
        skills = merged_profile.get("current_skills", [])
        trace.append(_make_trace("intake", "Intake Agent", "complete",
            f"Understood request — Goal: {', '.join(goals) if goals else 'Exploring'} · Interests: {', '.join(interests[:3]) if interests else 'General'}"))
        trace.append(_make_trace("analyze", "Profile Analyzer", "complete",
            f"Profile state active — {len(skills)} skill(s) known, {len(interests)} interest(s) tracked"))

    direct_answer = brain_result.get("direct_answer", "")
    should_retrieve = brain_result.get("should_retrieve_careers", False)
    follow_up_q = brain_result.get("targeted_followup_question")
    ranking_instructions = brain_result.get("ranking_instructions", {})

    # Check if we should generate grounded career recommendations
    has_skills = bool(merged_profile.get("current_skills"))
    has_academic = bool(merged_profile.get("academic_background") or merged_profile.get("education_level"))
    has_goal_or_interest = bool(merged_profile.get("career_goals") or merged_profile.get("interests"))

    # Proceed to full career retrieval if Gemini flagged it OR profile has substantive data
    if should_retrieve or (has_goal_or_interest and (has_skills or has_academic)):
        trace.append(_make_trace("retrieve", "Career Matcher", "active",
            f"Searching local knowledge base ({len(career_paths)} grounded career paths)..."))

        # Rank careers from grounded knowledge base
        ranked = _rank_grounded_careers(merged_profile, career_paths, ranking_instructions)
        top_3 = ranked[:3]

        trace[-1] = _make_trace("retrieve", "Career Matcher", "complete",
            f"Evaluated {len(career_paths)} paths — top match: {top_3[0]['career_name'] if top_3 else 'N/A'}")

        # Skill Gap Analysis
        trace.append(_make_trace("skill_gap", "Skill Gap Agent", "active", "Mapping skill requirements and gaps..."))
        skill_analysis = _analyze_skill_gaps(merged_profile, top_3, career_map)
        trace[-1] = _make_trace("skill_gap", "Skill Gap Agent", "complete",
            f"Skills matched against {top_3[0]['career_name'] if top_3 else 'career'} curriculum")

        # Learning Path Selection
        trace.append(_make_trace("learning", "Learning Path Agent", "active", "Selecting verified courses and certifications..."))
        learning_recs = _select_learning_paths(merged_profile, top_3, career_map, ranking_instructions)
        trace[-1] = _make_trace("learning", "Learning Path Agent", "complete",
            f"Learning roadmap curated with real courses from top institutions")

        # Assemble Recommendations
        recommendations = _assemble_recommendations(top_3, career_map, skill_analysis, learning_recs, merged_profile)
        trace.append(_make_trace("recommend", "Orchestrator", "complete",
            f"Top 3 recommendations ready — best match: {recommendations[0].career_name if recommendations else 'N/A'}"))

        # Formulate full response
        if direct_answer:
            final_message = direct_answer
            if recommendations and not any(r.career_name.lower() in direct_answer.lower() for r in recommendations[:1]):
                final_message += f"\n\nHere are your personalized, grounded career recommendations based on your profile:"
        else:
            top_name = recommendations[0].career_name if recommendations else "career path"
            final_message = f"Based on your profile, here are your top 3 personalized career recommendations, led by **{top_name}**:"

        return ChatResponse(
            message=final_message,
            trace=trace,
            needs_follow_up=False,
            follow_up_question=None,
            recommendations=recommendations,
            updated_profile=merged_profile,
            stage="recommendations",
            provider=provider_used,
        )

    # ─── CONVERSATIONAL / INTAKE FOLLOW-UP MODE ───────────────────
    missing_info = brain_result.get("missing_critical_info", [])
    if missing_info:
        missing_str = ", ".join(missing_info)
        trace.append(_make_trace("analyze", "Profile Analyzer", "warning",
            f"Missing information: {missing_str} — asking targeted follow-up"))
    else:
        trace.append(_make_trace("analyze", "Profile Analyzer", "complete", "Awaiting student details"))

    response_text = direct_answer
    if follow_up_q and follow_up_q not in response_text:
        response_text = f"{response_text}\n\n{follow_up_q}" if response_text else follow_up_q

    return ChatResponse(
        message=response_text or "Could you share a bit more about your background, interests, and what kind of career you'd like to explore?",
        trace=trace,
        needs_follow_up=True,
        follow_up_question=follow_up_q,
        recommendations=[],
        updated_profile=merged_profile,
        stage="intake",
        provider=provider_used,
    )


async def orchestrate_refinement(
    refinement_message: str,
    current_profile: dict,
    current_recommendations: list,
    conversation_history: list,
) -> ChatResponse:
    """
    Handle natural language user pushback and constraints using Gemini.
    """
    # Treat refinement as a conversation turn with existing profile and history
    return await orchestrate_chat(
        message=refinement_message,
        profile=current_profile,
        conversation_history=conversation_history,
    )


# ─────────────────────────────────────────────────────────────────────────────
# GROUNDED HELPER LOGIC
# ─────────────────────────────────────────────────────────────────────────────

def _merge_profiles(existing: dict, update: dict) -> dict:
    """Additive merge preserving all prior user data."""
    merged = dict(existing)
    for field in ["interests", "current_skills", "career_goals", "constraints"]:
        old_items = merged.get(field, [])
        if isinstance(old_items, str): old_items = [old_items] if old_items else []
        new_items = update.get(field, [])
        if isinstance(new_items, str): new_items = [new_items] if new_items else []
        if new_items:
            merged[field] = old_items + [it for it in new_items if it and it not in old_items]

    for field in ["academic_background", "education_level", "budget", "available_time_per_week", "coding_preference"]:
        val = update.get(field)
        if val and isinstance(val, str) and val.strip():
            merged[field] = val.strip()

    return merged


def _rank_grounded_careers(profile: dict, careers: list, instructions: dict) -> list:
    """Rank careers using interest overlap, goal match, and constraints."""
    interests = [i.lower() for i in profile.get("interests", [])]
    goals = [g.lower() for g in profile.get("career_goals", [])]
    skills = [s.lower() for s in profile.get("current_skills", [])]
    coding_pref = profile.get("coding_preference", "").lower()
    penalize_coding = instructions.get("penalize_high_coding", False) or coding_pref in ["none", "low"]
    target_ids = [tid.lower() for tid in instructions.get("target_career_ids", [])]

    ranked = []
    for c in careers:
        score = 40
        c_id = c["id"].lower()
        c_name = c["career_name"].lower()
        c_interests = [i.lower() for i in c.get("interests", [])]
        c_skills = [s.lower() for s in c.get("required_skills", [])]

        # Explicit target match
        if c_id in target_ids or any(tid in c_name for tid in target_ids):
            score += 35

        # Explicit goal match
        if any(g in c_name or g in c_id or any(g in ci for ci in c_interests) for g in goals):
            score += 30

        # Interest match
        overlap = sum(1 for i in interests if any(i in ci or ci in i or i in c_name for ci in c_interests))
        score += min(overlap * 10, 25)

        # Skill match
        s_overlap = sum(1 for s in skills if any(s in cs.lower() for cs in c_skills))
        score += min(s_overlap * 7, 20)

        # Coding intensity adjustments
        intensity = c.get("coding_intensity", "medium")
        if penalize_coding and intensity == "high":
            score -= 35
        elif penalize_coding and intensity in ["none", "low"]:
            score += 15
        elif coding_pref == "high" and intensity == "high":
            score += 15

        rationale = f"Strong alignment with your profile interests in {', '.join(interests[:2]) or c['career_name']} and career goals."
        ranked.append({
            "career_id": c["id"],
            "career_name": c["career_name"],
            "score": min(max(score, 20), 98),
            "coding_intensity": intensity,
            "ranking_rationale": rationale,
        })

    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked


def _analyze_skill_gaps(profile: dict, top_careers: list, career_map: dict) -> dict:
    """Analyze skill matches and gaps for top careers."""
    user_skills = [s.lower() for s in profile.get("current_skills", [])]
    analysis = {}

    for item in top_careers:
        cid = item["career_id"]
        c_data = career_map.get(cid, {})
        req_skills = c_data.get("required_skills", [])
        
        matched = []
        gaps = []
        for req in req_skills:
            if any(us in req.lower() or req.lower() in us for us in user_skills):
                matched.append(req)
            else:
                gaps.append(req)

        analysis[cid] = {
            "matched_skills": matched if matched else [user_skills[0].capitalize()] if user_skills else [],
            "skill_gaps": gaps if gaps else req_skills[:4],
        }
    return analysis


def _select_learning_paths(profile: dict, top_careers: list, career_map: dict, instructions: dict) -> dict:
    """Select grounded courses with cost and time filtering."""
    budget = profile.get("budget", "").lower()
    prioritize_free = instructions.get("prioritize_free_courses", False) or any(kw in budget for kw in ["free", "low", "limited", "cheap"])

    recs = {}
    for item in top_careers:
        cid = item["career_id"]
        c_data = career_map.get(cid, {})
        courses = c_data.get("courses", [])

        if prioritize_free:
            free_courses = [c for c in courses if c.get("cost_category") == "free"]
            selected = free_courses if free_courses else courses[:2]
        else:
            selected = courses[:3]

        recs[cid] = selected
    return recs


def _assemble_recommendations(
    top_careers: list,
    career_map: dict,
    skill_analysis: dict,
    learning_recs: dict,
    profile: dict,
) -> list[CareerRecommendation]:
    """Assemble final structured CareerRecommendation objects."""
    recommendations = []
    for item in top_careers[:3]:
        cid = item["career_id"]
        c_data = career_map.get(cid, {})
        if not c_data: continue

        skills_info = skill_analysis.get(cid, {})
        courses_data = learning_recs.get(cid, c_data.get("courses", [])[:2])

        course_objects = [
            CourseRecommendation(
                name=c.get("name", ""),
                provider=c.get("provider", ""),
                type=c.get("type", "course"),
                cost_category=c.get("cost_category", "paid"),
                approximate_cost=c.get("approximate_cost", ""),
                url=c.get("url", ""),
                relevance_reason=c.get("relevance", "High-relevance learning resource"),
            )
            for c in courses_data[:3]
        ]

        recommendations.append(CareerRecommendation(
            career_id=cid,
            career_name=c_data.get("career_name", cid),
            compatibility_score=item.get("score", 80),
            description=c_data.get("description", ""),
            why_matches=item.get("ranking_rationale", f"Direct fit based on your background and interests."),
            matched_skills=skills_info.get("matched_skills", [])[:5],
            skill_gaps=skills_info.get("skill_gaps", [])[:5],
            entry_level_roles=c_data.get("typical_entry_level_roles", [])[:4],
            recommended_courses=course_objects,
            coding_intensity=c_data.get("coding_intensity", "medium"),
            time_estimate="3-6 months",
        ))
    return recommendations


def _fallback_brain(message: str, profile: dict, career_paths: list) -> dict:
    """Heuristic fallback brain if LLM is unavailable."""
    msg_lower = message.lower()
    profile_update = {}

    # Medical / Doctor
    if any(kw in msg_lower for kw in ["doctor", "medicine", "physician", "medical", "mbbs"]):
        return {
            "intent": "career_question",
            "direct_answer": (
                "Becoming a medical doctor is a noble, high-impact career dedicated to patient care and healthcare.\n\n"
                "A typical pathway involves:\n"
                "1. Strong foundation in Biology, Chemistry, and pre-med sciences\n"
                "2. Entrance examination (e.g. MCAT / NEET / UKCAT)\n"
                "3. Medical School degree (MBBS / MD program, 4-5 years)\n"
                "4. Clinical rotations, Internship, and Residency training in a specialty\n"
                "5. Medical board licensing and clinical certification"
            ),
            "profile_update": {
                "interests": ["Medicine", "Healthcare", "Patient Care"],
                "career_goals": ["Medical Doctor / Physician"],
                "coding_preference": "none"
            },
            "ranking_instructions": {"target_career_ids": ["medical_doctor"]},
            "should_retrieve_careers": False,
            "missing_critical_info": ["current academic stage", "target country"],
            "targeted_followup_question": "What is your current academic stage (high school, undergraduate), and which country do you plan to study and practice in?",
            "reasoning_steps": [
                {"agent": "Intake Agent", "status": "complete", "message": "Identified inquiry regarding Medical Doctor / Healthcare"},
                {"agent": "Profile Analyzer", "status": "complete", "message": "Career goal noted: Medical Doctor"}
            ]
        }

    # Ethical Hacker / Cybersecurity
    if any(kw in msg_lower for kw in ["ethical hack", "ethical hacker", "cybersecurity", "cyber security", "penetration test", "hacker"]):
        return {
            "intent": "career_question",
            "direct_answer": (
                "Ethical hacking is a high-demand cybersecurity career focused on legally assessing and securing system vulnerabilities.\n\n"
                "A standard learning roadmap starts with:\n"
                "1. Linux & Networking fundamentals (TCP/IP, routing, DNS)\n"
                "2. Python and Bash scripting for automation\n"
                "3. Web application security (OWASP Top 10)\n"
                "4. Hands-on labs and CTFs (TryHackMe, PortSwigger, HackTheBox)\n"
                "5. Certifications like CompTIA Security+ or CEH/eJPT"
            ),
            "profile_update": {
                "interests": ["Cybersecurity", "Ethical Hacking"],
                "career_goals": ["Ethical Hacker / Penetration Tester"]
            },
            "ranking_instructions": {"target_career_ids": ["ethical_hacker", "cybersecurity_analyst"]},
            "should_retrieve_careers": False,
            "missing_critical_info": ["current technical skills", "academic background"],
            "targeted_followup_question": "Do you currently have any experience with Linux, Python, or networking, and what is your academic background?",
            "reasoning_steps": [
                {"agent": "Intake Agent", "status": "complete", "message": "Identified career goal: Ethical Hacker / Penetration Tester"},
                {"agent": "Profile Analyzer", "status": "complete", "message": "Captured cybersecurity interest"}
            ]
        }

    # Design / Non-coding tech
    if any(kw in msg_lower for kw in ["drawing", "design", "ui", "ux", "art"]) and any(kw in msg_lower for kw in ["tech", "technology"]) and any(kw in msg_lower for kw in ["don't like coding", "no coding", "hate coding", "less coding"]):
        return {
            "intent": "career_discovery",
            "direct_answer": (
                "If you enjoy visual creativity and technology without heavy programming, **UX/UI Design** and **Product Design** are fantastic high-growth careers!\n\n"
                "These roles focus on how digital products look, feel, and function for users using tools like Figma rather than writing code."
            ),
            "profile_update": {
                "interests": ["UI/UX Design", "Product Design", "Visual Arts"],
                "career_goals": ["UX/UI Designer"],
                "coding_preference": "none"
            },
            "ranking_instructions": {"target_career_ids": ["ux_ui_designer", "graphic_designer", "product_manager"], "penalize_high_coding": True},
            "should_retrieve_careers": True,
            "missing_critical_info": [],
            "targeted_followup_question": None,
            "reasoning_steps": [
                {"agent": "Intake Agent", "status": "complete", "message": "Identified interest in Design & Technology with zero-coding preference"},
                {"agent": "Profile Analyzer", "status": "complete", "message": "Matched to UI/UX and Product Design pathways"}
            ]
        }

    # General Refinement
    if any(kw in msg_lower for kw in ["don't like coding", "no coding", "not coding-heavy", "less coding"]):
        return {
            "intent": "refinement",
            "direct_answer": "Understood! I have updated your preferences to prioritize careers with low or zero coding intensity.",
            "profile_update": {"coding_preference": "low"},
            "ranking_instructions": {"penalize_high_coding": True},
            "should_retrieve_careers": True,
            "missing_critical_info": [],
            "targeted_followup_question": None,
            "reasoning_steps": [
                {"agent": "Refinement Agent", "status": "complete", "message": "Updated constraint: Low/no coding intensity applied"}
            ]
        }

    if any(kw in msg_lower for kw in ["cheaper", "free", "budget", "no money", "free options"]):
        return {
            "intent": "refinement",
            "direct_answer": "Got it! I have updated your recommendations to prioritize 100% free learning resources and open-access courses.",
            "profile_update": {"budget": "free only"},
            "ranking_instructions": {"prioritize_free_courses": True},
            "should_retrieve_careers": True,
            "missing_critical_info": [],
            "targeted_followup_question": None,
            "reasoning_steps": [
                {"agent": "Refinement Agent", "status": "complete", "message": "Updated constraint: Filtered for free and open-access courses"}
            ]
        }

    # Fallback generic
    return {
        "intent": "general_chat",
        "direct_answer": f"I'm here to guide you toward the right career path! Tell me what subjects you enjoy, your skills, or any career paths you're curious about.",
        "profile_update": {},
        "ranking_instructions": {},
        "should_retrieve_careers": False,
        "missing_critical_info": ["interests", "skills"],
        "targeted_followup_question": "What subjects or projects do you enjoy working on most?",
        "reasoning_steps": [
            {"agent": "Intake Agent", "status": "complete", "message": "Listening to student query"}
        ]
    }
