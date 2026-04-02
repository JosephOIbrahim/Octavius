"""First Formation LIVE: real LLM agents on the patent grammar.

Run: ANTHROPIC_API_KEY=sk-... .venv/Scripts/python.exe scripts/first_formation_live.py

Same structure as first_formation.py but with:
- Real Anthropic API calls via anthropic_callable
- Rich prompts via build_agent_prompt
- Cost tracking per tick

Set OCTAVIUS_MODEL_OVERRIDE=haiku to force all agents to Haiku (cheapest).
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


async def run_live_formation() -> bool:
    from src.agent.loop import create_agent
    from src.grammar.evaluator import evaluate_axiom
    from src.grammar.parser import parse_grammar_from_usda
    from src.grammar.skeleton import generate_skeleton
    from src.immune.macrophage import record_write, reset_history, sweep
    from src.llm.anthropic_callable import anthropic_callable
    from src.mcp.tools import get_artifact_content, get_formation_status, inspect_stage
    from src.resolvin.emitter import emit_resolvin
    from src.stage.topology import create_stage, register_agent
    from src.tick.orchestrator import FormationState, run_tick

    # Check API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: Set ANTHROPIC_API_KEY environment variable.")
        print("  Windows:  set ANTHROPIC_API_KEY=sk-ant-...")
        print("  Linux:    export ANTHROPIC_API_KEY=sk-ant-...")
        return False

    # Cost tracking
    total_input_tokens = 0
    total_output_tokens = 0
    tick_costs: list[dict] = []

    # Wrap the callable to track costs
    from anthropic import AsyncAnthropic
    from src.llm.anthropic_callable import resolve_model, _get_client

    async def tracked_callable(prompt: str, model: str, max_tokens: int) -> str:
        nonlocal total_input_tokens, total_output_tokens
        client = _get_client()
        model_id = resolve_model(model)

        response = await client.messages.create(
            model=model_id,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )

        # Track usage
        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens

        text_parts = [b.text for b in response.content if b.type == "text"]
        return "\n".join(text_parts)

    print("=" * 60)
    print("OCTAVIUS -- FIRST LIVE FORMATION")
    print("Patent Application Grammar -- Real LLM Agents")
    print("=" * 60)

    # Check for model override (cost control)
    model_override = os.environ.get("OCTAVIUS_MODEL_OVERRIDE")
    if model_override:
        print(f"\n  MODEL OVERRIDE: All agents using '{model_override}'")

    # 1. Create stage
    print("\n=== Mile 1 of ~8: Create stage ===")
    stage = create_stage()
    print("  Stage created (in-memory)")

    # 2. Load grammar
    print("\n=== Mile 2 of ~8: Load grammar ===")
    grammar_path = os.path.join(
        os.path.dirname(__file__), "..", "grammars", "patent_application", "grammar.usda"
    )
    grammar_path = os.path.abspath(grammar_path)
    grammar = parse_grammar_from_usda(grammar_path)
    print(f"  Grammar: {grammar.name}")
    print(f"  Rules: {[r.name for r in grammar.rules]}")

    # Apply model override if set
    if model_override:
        for rule in grammar.rules:
            rule.agent_model = model_override

    # 3. Generate skeleton
    print("\n=== Mile 3 of ~8: Generate target skeleton ===")
    schema_paths = generate_skeleton(grammar, stage)
    print(f"  Choke prims created: {len(schema_paths)}")

    # 4. Evaluate axiom -> spawn agents
    print("\n=== Mile 4 of ~8: Evaluate axiom -> spawn agents ===")
    branch_specs = evaluate_axiom(grammar)
    print(f"  Agents to spawn: {len(branch_specs)}")

    agents = []
    agent_layers = {}
    for spec in branch_specs:
        layer = register_agent(stage, spec.agent_id)
        agent = create_agent(spec.agent_id, spec.rule, layer, spec.target_paths)
        agents.append(agent)
        agent_layers[spec.agent_id] = layer
        print(f"    {spec.agent_id} -> {agent.rule.agent_model} -> {spec.target_paths}")

    # 5. Create formation state
    print("\n=== Mile 5 of ~8: Initialize formation ===")
    formation = FormationState(
        stage=stage,
        grammar=grammar,
        agents=agents,
        agent_layers=agent_layers,
        schema_paths=schema_paths,
    )

    # 6. Run ticks
    print("\n=== Mile 6 of ~8: Run tick cycle (LIVE) ===")
    max_ticks = 25  # Slightly more than placeholder — real LLMs may take more ticks
    reset_history()

    def immune_callback(stg, agts):
        report = sweep(stg, agts)
        if report.has_findings:
            logger.info(
                "Macrophage: orphans=%d, bz=%d, reentrant=%d",
                len(report.orphans_cleaned),
                len(report.bz_oscillations),
                len(report.reentrant_agents),
            )

    for tick in range(max_ticks):
        tick_input_before = total_input_tokens
        tick_output_before = total_output_tokens

        print(f"\n  --- Tick {tick} ---")
        formation = await run_tick(
            formation,
            llm_callable=tracked_callable,
            immune_callable=immune_callback,
        )

        # Emit resolvins
        for agent in agents:
            if agent.cadence.v > 0:
                emit_resolvin(
                    stage, agent.agent_id, tick,
                    agent.cadence.v, agent.rule.resolvin_rate,
                )
                record_write(
                    agent.agent_id,
                    agent.target_paths[0] if agent.target_paths else "",
                )

        # Cost for this tick
        tick_input = total_input_tokens - tick_input_before
        tick_output = total_output_tokens - tick_output_before
        tick_costs.append({
            "tick": tick,
            "input_tokens": tick_input,
            "output_tokens": tick_output,
        })

        status = get_formation_status(
            agents=agents,
            tick_count=formation.tick_count,
            phase_index=formation.phase_index,
            total_resolvins=formation.total_resolvins,
            schema_paths=schema_paths,
            stage=stage,
        )
        print(
            f"    Active: {status['n_active']} | "
            f"Gradient: {status['gradient']:.3f} | "
            f"Resolvins: {status['total_resolvins']} | "
            f"Phase: {status['phase']}"
        )
        print(
            f"    Tokens this tick: {tick_input} in / {tick_output} out"
        )

        for a_status in status["agents"]:
            print(
                f"    {a_status['agent_id'][:30]:30s} "
                f"status={a_status['status']:12s} "
                f"v={a_status['cadence_v']:.1f} w={a_status['cadence_w']:.1f}"
            )

        if formation.completed:
            print("\n  *** FORMATION COMPLETE ***")
            break

    # 7. Results
    print("\n=== Mile 7 of ~8: Artifact content ===")
    content = get_artifact_content(stage)
    print(f"  Sections populated: {len(content)}")
    for path, text in content.items():
        preview = text[:120] + "..." if len(text) > 120 else text
        print(f"\n  [{path}]")
        print(f"  {preview}")

    # 8. Cost summary
    print("\n=== Mile 8 of ~8: Summary & Cost ===")
    print(f"  Total ticks: {formation.tick_count}")
    print(f"  Final gradient: {compute_gradient_final(stage, schema_paths):.3f}")
    print(f"  Formation completed: {formation.completed}")

    concrescent = sum(1 for a in agents if a.status.value == "concrescence")
    satiated = sum(1 for a in agents if a.status.value == "satiated")
    print(f"  Concrescent agents: {concrescent}")
    print(f"  Satiated agents: {satiated}")

    print(f"\n  COST:")
    print(f"    Input tokens:  {total_input_tokens:,}")
    print(f"    Output tokens: {total_output_tokens:,}")

    # Estimate cost (approximate pricing)
    haiku_input = 0.25 / 1_000_000  # per token
    haiku_output = 1.25 / 1_000_000
    sonnet_input = 3.0 / 1_000_000
    sonnet_output = 15.0 / 1_000_000

    # Use override model for estimate, or assume mix
    if model_override == "haiku":
        est_cost = (total_input_tokens * haiku_input +
                    total_output_tokens * haiku_output)
        print(f"    Estimated cost (Haiku): ${est_cost:.4f}")
    else:
        est_low = (total_input_tokens * haiku_input +
                   total_output_tokens * haiku_output)
        est_high = (total_input_tokens * sonnet_input +
                    total_output_tokens * sonnet_output)
        print(f"    Estimated cost range: ${est_low:.4f} (all Haiku) — ${est_high:.4f} (all Sonnet)")

    print("\n" + "=" * 60)
    print("FIRST LIVE FORMATION COMPLETE")
    print("=" * 60)

    return True


def compute_gradient_final(stage, schema_paths):
    """Import and compute gradient for final report."""
    from src.stage.gradient import compute_gradient
    return compute_gradient(stage, schema_paths)


def main() -> int:
    try:
        success = asyncio.run(run_live_formation())
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\nInterrupted. Partial results may be available.")
        return 1
    except Exception as e:
        logger.error("Live formation failed: %s", e, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
