"""Day-1 probe: what does the Fireworks `auto` model accept?

Prints facts only and never prints the key. Run it by hand:
    uv run python scripts/probe_fireworks.py
Copy the printed lines (no key) into NEXUS_DEVELOPMENT_LOG.md, then set
`[llm] response_format` in saboteur.toml to the best mode that parsed.
"""
from __future__ import annotations

import json
import os
import sys
import time

from openai import OpenAI

SCHEMA = {
    "type": "object",
    "properties": {
        "bugs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"original": {"type": "string"}, "mutated": {"type": "string"}},
                "required": ["original", "mutated"],
            },
        }
    },
    "required": ["bugs"],
}

MESSAGES = [
    {"role": "system", "content": "Reply with JSON only."},
    {
        "role": "user",
        "content": (
            "Function:\ndef shipping(total):\n    return 0 if total >= 50 else 5\n"
            'Give 2 plausible bugs as {"bugs":[{"original":"...","mutated":"..."}]}.'
        ),
    },
]

MODES = {
    "none": None,
    "json_object": {"type": "json_object"},
    "json_schema": {"type": "json_schema", "json_schema": {"name": "bugs", "schema": SCHEMA}},
    "json_object_schema": {"type": "json_object", "schema": SCHEMA},
}


def main() -> int:
    key = os.environ.get("SABOTEUR_API_KEY") or os.environ.get("FIREWORKS_API_KEY")
    if not key:
        print("Set SABOTEUR_API_KEY (or FIREWORKS_API_KEY) first.")
        return 2
    model = os.environ.get("SABOTEUR_MODEL", "auto")
    client = OpenAI(api_key=key, base_url="https://api.fireworks.ai/inference/v1", timeout=60)
    for name, rf in MODES.items():
        kwargs = {"response_format": rf} if rf else {}
        t0 = time.perf_counter()
        try:
            r = client.chat.completions.create(
                model=model, messages=MESSAGES, max_tokens=800, temperature=0.7, **kwargs
            )
            ms = int((time.perf_counter() - t0) * 1000)
            text = r.choices[0].message.content or ""
            try:
                json.loads(text)
                parsed = "yes"
            except ValueError:
                parsed = "no"
            u = r.usage
            print(
                f"{name:18} ok   served_model={r.model} ms={ms} parsed_json={parsed} "
                f"tokens_in={getattr(u, 'prompt_tokens', None)} tokens_out={getattr(u, 'completion_tokens', None)}"
            )
        except Exception as e:  # noqa: BLE001 - a probe reports every failure
            ms = int((time.perf_counter() - t0) * 1000)
            print(f"{name:18} FAIL ms={ms} {type(e).__name__}: {str(e)[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
