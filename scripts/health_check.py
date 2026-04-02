"""Health check: verify USD, venv, and all module imports.

Run: .venv/Scripts/python.exe scripts/health_check.py
"""

from __future__ import annotations

import os
import sys

# Add project root to path so `src` is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def check_usd() -> bool:
    try:
        from pxr import Sdf, Usd, UsdGeom  # noqa: F401
        print(f"  USD version: {Usd.GetVersion()}")
        return True
    except ImportError as e:
        print(f"  USD FAILED: {e}")
        return False


def check_modules() -> bool:
    modules = [
        "src.stage",
        "src.grammar",
        "src.agent",
        "src.tick",
        "src.immune",
        "src.resolvin",
        "src.mcp",
    ]
    all_ok = True
    for mod in modules:
        try:
            __import__(mod)
            print(f"  {mod}: OK")
        except ImportError as e:
            print(f"  {mod}: FAILED — {e}")
            all_ok = False
    return all_ok


def check_grammar() -> bool:
    import os
    grammar_path = os.path.join(
        os.path.dirname(__file__), "..", "grammars", "patent_application", "grammar.usda"
    )
    grammar_path = os.path.abspath(grammar_path)
    if not os.path.exists(grammar_path):
        print(f"  Grammar file missing: {grammar_path}")
        return False

    from src.grammar.parser import parse_grammar_from_usda
    grammar = parse_grammar_from_usda(grammar_path)
    print(f"  Grammar: {grammar.name} ({len(grammar.rules)} rules, "
          f"{len(grammar.target_skeleton)} skeleton sections)")
    return True


def main() -> int:
    print("=" * 60)
    print("OCTAVIUS HEALTH CHECK")
    print("=" * 60)

    checks = [
        ("USD", check_usd),
        ("Modules", check_modules),
        ("Grammar", check_grammar),
    ]

    all_ok = True
    for name, check in checks:
        print(f"\n[{name}]")
        if not check():
            all_ok = False

    print("\n" + "=" * 60)
    if all_ok:
        print("ALL CHECKS PASSED")
    else:
        print("SOME CHECKS FAILED")
    print("=" * 60)

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
