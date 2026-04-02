"""Prompt builder — constructs rich LLM prompts from agent context.

Replaces the thin metadata-dump prompts in orchestrator.py with
task-aware, role-specific prompts that produce useful output.

The prompt structure:
1. System context (what Octavius is, what this formation is doing)
2. Agent role (what this specific agent is responsible for)
3. Composed stage view (what other agents have already authored — LOD filtered)
4. Output instructions (what to produce and in what format)
"""

from __future__ import annotations

from src.agent.loop import AgentState


# Role descriptions mapped from grammar rule names to task instructions.
# These tell the LLM what its specific job is within the formation.
ROLE_DESCRIPTIONS: dict[str, str] = {
    "prior_art": (
        "You are a PRIOR ART RESEARCHER. Your job is to identify and describe "
        "existing patents, academic papers, and published systems that relate to "
        "the invention being patented. Be specific — cite real or plausible prior "
        "art with titles, dates, and key technical details. Focus on the specific "
        "domain assigned to you."
    ),
    "claims": (
        "You are a PATENT CLAIMS DRAFTER. Your job is to write formal patent claims "
        "that define the scope of the invention. Write in standard patent claim format: "
        "independent claims that are broad, dependent claims that narrow. Use precise "
        "technical language. Each claim should be a single sentence."
    ),
    "specification": (
        "You are a PATENT SPECIFICATION WRITER. Your job is to write the detailed "
        "description section of a patent application. Describe the invention's "
        "background, technical field, detailed description of embodiments, and how "
        "the invention improves over prior art. Be thorough and technical."
    ),
    "competitive_landscape": (
        "You are a COMPETITIVE LANDSCAPE ANALYST. Your job is to map the competitive "
        "landscape around the invention — identify competing approaches, commercial "
        "products, and alternative solutions. Assess strengths and weaknesses relative "
        "to the invention being patented."
    ),
    "synthesis": (
        "You are a SYNTHESIS AGENT. Your job is to read the prior art, claims, "
        "specification, and competitive landscape that other agents have authored, "
        "and synthesize them into a coherent narrative. Identify gaps, contradictions, "
        "or opportunities for strengthening the application."
    ),
    "review": (
        "You are a REVIEW AGENT. Your job is to critically review the entire patent "
        "application artifact and identify weaknesses: vague claims, missing prior art, "
        "unsupported specification claims, or competitive threats not addressed. "
        "Be adversarial — your goal is to find problems before an examiner does."
    ),
}

# Default role description for rules not in the map
DEFAULT_ROLE = (
    "You are a specialist agent working on a specific section of a structured "
    "document. Author substantive, well-researched content for your assigned "
    "target section. Be thorough and precise."
)


def _match_role(rule_name: str) -> str:
    """Match a grammar rule name to a role description.

    Uses substring matching so rule names like 'prior_art_domain_a'
    match the 'prior_art' role description.
    """
    rule_lower = rule_name.lower()
    for key, description in ROLE_DESCRIPTIONS.items():
        if key in rule_lower:
            return description
    return DEFAULT_ROLE


def _format_target_paths(target_paths: list[str]) -> str:
    """Format target paths into human-readable section assignments."""
    if not target_paths:
        return "No specific target paths assigned."
    parts = []
    for path in target_paths:
        # Extract the meaningful part of the path
        # e.g., /octavius/artifact/prior_art/domain_a → prior_art/domain_a
        clean = path.replace("/octavius/artifact/", "").strip("/")
        parts.append(f"  - {clean}")
    return "Your assigned sections:\n" + "\n".join(parts)


def build_agent_prompt(
    agent: AgentState,
    global_gradient: float,
    local_gradient: float,
    filtered_stage_views: dict[str, str],
    tick: int,
    task_description: str = "",
) -> str:
    """Build a complete LLM prompt for an agent's tick invocation.

    Args:
        agent: The agent's current state.
        global_gradient: Overall formation gradient (0.0 = complete, 1.0 = empty).
        local_gradient: Gradient at this agent's target paths only.
        filtered_stage_views: LOD-filtered composed stage content (path → text).
        tick: Current tick number.
        task_description: The user's original intent (from /octavius/intent/).

    Returns:
        Complete prompt string ready for LLM invocation.
    """
    role_desc = _match_role(agent.rule.name)
    target_desc = _format_target_paths(agent.target_paths)

    # Build the composed stage view section
    stage_section_parts = []
    for path, content in filtered_stage_views.items():
        if content.strip():
            clean_path = path.replace("/octavius/artifact/", "").strip("/")
            stage_section_parts.append(f"[{clean_path}]\n{content}")

    if stage_section_parts:
        stage_view = "\n\n".join(stage_section_parts)
    else:
        stage_view = "(No content authored yet — you are among the first agents working.)"

    # Determine urgency based on gradient
    if local_gradient > 0.8:
        urgency = "Your section is mostly empty. Author substantial initial content."
    elif local_gradient > 0.4:
        urgency = "Your section has some content but significant gaps remain. Fill them."
    elif local_gradient > 0.1:
        urgency = "Your section is mostly populated. Refine, deepen, or fill remaining gaps."
    else:
        urgency = "Your section has good coverage. Check for gaps, missing detail, or areas that need deeper technical specificity before signaling completion."

    # Build the full prompt
    prompt = f"""You are an agent in Octavius — a choreographic agent substrate where multiple agents collaborate on a shared document by authoring to specific sections.

TASK: {task_description or "Patent application preparation"}

YOUR ROLE:
{role_desc}

{target_desc}

STATUS:
- Tick: {tick}
- Global completion: {(1.0 - global_gradient) * 100:.0f}%
- Your section completion: {(1.0 - local_gradient) * 100:.0f}%
- {urgency}

CURRENT ARTIFACT STATE (what has been authored so far by all agents):
{stage_view}

INSTRUCTIONS:
1. Author content ONLY for your assigned section(s). Do not write content for other sections.
2. If other agents have already authored content in your section, build on it — do not repeat it.
3. Be substantive and specific. No placeholders, no "TODO", no vague summaries.
4. Write in a professional, technical tone appropriate for a patent application.
5. If your section is well-covered (completion > 90%), you may respond with "[SECTION COMPLETE]" to signal you have nothing to add.

Respond with the content for your section. No preamble, no meta-commentary — just the content."""

    return prompt
