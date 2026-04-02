"""First Formation: end-to-end patent grammar smoke test.

Run: .venv/Scripts/python.exe scripts/first_formation.py

This script executes the patent application grammar end-to-end:
1. Create stage
2. Load and parse grammar
3. Generate target skeleton (choke prims)
4. Evaluate axiom -> spawn agents
5. Run tick cycle until completion or max ticks
6. Report results

Uses placeholder LLM responses for V1 smoke test.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys

# Add project root to path so `src` is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


async def run_first_formation() -> bool:
    from src.agent.loop import create_agent
    from src.grammar.evaluator import evaluate_axiom
    from src.grammar.parser import parse_grammar_from_usda
    from src.grammar.skeleton import generate_skeleton
    from src.immune.macrophage import record_write, reset_history, sweep
    from src.mcp.tools import get_artifact_content, get_formation_status, inspect_stage
    from src.resolvin.emitter import emit_resolvin
    from src.stage.topology import create_stage, register_agent
    from src.tick.orchestrator import FormationState, run_tick

    print("=" * 60)
    print("OCTAVIUS -- FIRST FORMATION")
    print("Patent Application Grammar -- End-to-End Smoke Test")
    print("=" * 60)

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
    print(f"  Phases: {grammar.variant_sets}")
    print(f"  Growth mode: {grammar.growth_mode}")

    # 3. Generate skeleton
    print("\n=== Mile 3 of ~8: Generate target skeleton ===")
    schema_paths = generate_skeleton(grammar, stage)
    print(f"  Choke prims created: {len(schema_paths)}")
    for p in schema_paths:
        print(f"    {p}")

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
        print(f"    {spec.agent_id} -> targets: {spec.target_paths}")

    # 5. Create formation state
    print("\n=== Mile 5 of ~8: Initialize formation ===")
    formation = FormationState(
        stage=stage,
        grammar=grammar,
        agents=agents,
        agent_layers=agent_layers,
        schema_paths=schema_paths,
    )

    # Stage inspection
    stage_info = inspect_stage(stage)
    print(f"  Artifact paths: {len(stage_info['artifact_paths'])}")
    print(f"  Resolvins: {stage_info['resolvin_count']}")

    # 6. Run ticks
    print("\n=== Mile 6 of ~8: Run tick cycle ===")
    max_ticks = 10
    reset_history()

    # Define immune callback
    def immune_callback(stg, agts):
        report = sweep(stg, agts)
        if report.has_findings:
            logger.info(
                "Macrophage findings: orphans=%d, bz=%d, reentrant=%d",
                len(report.orphans_cleaned),
                len(report.bz_oscillations),
                len(report.reentrant_agents),
            )

    for tick in range(max_ticks):
        print(f"\n  --- Tick {tick} ---")
        formation = await run_tick(formation, immune_callable=immune_callback)

        # Emit resolvins for active agents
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

        for a_status in status["agents"]:
            print(
                f"    Agent {a_status['agent_id'][:30]:30s} "
                f"status={a_status['status']:12s} "
                f"v={a_status['cadence_v']:.1f} "
                f"w={a_status['cadence_w']:.1f} "
                f"refr={a_status['refractory']}"
            )

        if formation.completed:
            print("\n  *** FORMATION COMPLETE ***")
            break

    # 7. Results
    print("\n=== Mile 7 of ~8: Report results ===")
    content = get_artifact_content(stage)
    print(f"  Artifact content entries: {len(content)}")
    for path, text in content.items():
        preview = text[:80] + "..." if len(text) > 80 else text
        print(f"    {path}: {preview}")

    # 8. Summary
    print("\n=== Mile 8 of ~8: Summary ===")
    final_status = get_formation_status(
        agents=agents,
        tick_count=formation.tick_count,
        phase_index=formation.phase_index,
        total_resolvins=formation.total_resolvins,
        schema_paths=schema_paths,
        stage=stage,
    )
    print(f"  Total ticks: {final_status['tick']}")
    print(f"  Final gradient: {final_status['gradient']:.3f}")
    print(f"  Total resolvins: {final_status['total_resolvins']}")
    print(f"  Active agents remaining: {final_status['n_active']}")
    print(f"  Formation completed: {formation.completed}")

    concrescent = sum(1 for a in agents if a.status.value == "concrescence")
    print(f"  Concrescent agents: {concrescent}")

    print("\n" + "=" * 60)
    print("FIRST FORMATION COMPLETE")
    print("=" * 60)

    return True


def main() -> int:
    try:
        success = asyncio.run(run_first_formation())
        return 0 if success else 1
    except Exception as e:
        logger.error("First formation failed: %s", e, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
