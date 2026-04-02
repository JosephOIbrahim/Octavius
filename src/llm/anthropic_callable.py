"""Anthropic API callable — real LLM integration for Octavius.

Matches the llm_callable interface: async callable(prompt, model, max_tokens) → str.
Drop-in replacement for the placeholder in src/tick/invoker.py.

Requires ANTHROPIC_API_KEY environment variable.
"""

from __future__ import annotations

import os
import logging

from anthropic import AsyncAnthropic

logger = logging.getLogger(__name__)

# Model name mapping: grammar shorthand → Anthropic model string
MODEL_MAP: dict[str, str] = {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-20250514",
    "opus": "claude-opus-4-6",
}

# Singleton client (reused across all agent invocations)
_client: AsyncAnthropic | None = None


def _get_client() -> AsyncAnthropic:
    """Get or create the Anthropic async client."""
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY environment variable not set. "
                "Set it before running a live formation."
            )
        _client = AsyncAnthropic(api_key=api_key)
    return _client


def resolve_model(model_shorthand: str) -> str:
    """Resolve a grammar's model shorthand to an Anthropic model string.

    Args:
        model_shorthand: Short name from grammar rule (e.g., "haiku", "sonnet").

    Returns:
        Full Anthropic model string.

    Raises:
        ValueError: If the shorthand is not recognized.
    """
    resolved = MODEL_MAP.get(model_shorthand.lower())
    if resolved is None:
        # If it looks like a full model string already, pass through
        if "claude" in model_shorthand.lower():
            return model_shorthand
        raise ValueError(
            f"Unknown model shorthand: '{model_shorthand}'. "
            f"Valid options: {list(MODEL_MAP.keys())}"
        )
    return resolved


async def anthropic_callable(prompt: str, model: str, max_tokens: int) -> str:
    """Invoke the Anthropic API — matches the llm_callable interface.

    Args:
        prompt: The full agent prompt (system context + task + stage view).
        model: Model shorthand from grammar rule (e.g., "haiku", "sonnet").
        max_tokens: Maximum tokens to generate (CFL condition).

    Returns:
        The LLM response text.
    """
    client = _get_client()
    model_id = resolve_model(model)

    logger.debug("Invoking %s (max_tokens=%d)", model_id, max_tokens)

    response = await client.messages.create(
        model=model_id,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )

    # Extract text from response content blocks
    text_parts = []
    for block in response.content:
        if block.type == "text":
            text_parts.append(block.text)

    result = "\n".join(text_parts)
    logger.debug(
        "Response from %s: %d chars, stop=%s",
        model_id, len(result), response.stop_reason,
    )
    return result
