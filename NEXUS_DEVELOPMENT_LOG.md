# Nexus development log

One entry per task group, Dec 14–20. Prompts stay private. Numbers come from runs only.

Entry template:

```
## YYYY-MM-DD — <task group>

- Objective:
- Files changed:
- Result:
- Verified by:
- served_model values seen:
```

Note (Dec 15): the Day-1 setup ran one day late (Dec 15, not Dec 14). The buildathon
deadline (Dec 21, 07:59 UTC) is unchanged; the buffer day on Dec 20 shrinks by one day.

## Open questions from spec §12 (to resolve Day 1)

1. Can a Nexus key make runtime calls from a CLI or hook, and what is the cap? — **open, needs a key**
2. Does `auto` accept a JSON `response_format`, and how fast/reliable is it? — **open, needs the probe run (`scripts/probe_fireworks.py`, Task 1 Step 5)**
3. Do turns served by Claude show up in Nexus Analytics? — **open, user checks the Analytics panel**

Runtime key status (Dec 15): the user created a Fireworks serverless key and set
`SABOTEUR_API_KEY` in the user environment (never in a file). Open question 1 is
therefore resolved by the planned fallback: runtime calls use the Fireworks
serverless key, not the Nexus key.

## Day 1 probe (2026-12-15, `uv run python scripts/probe_fireworks.py`)

`model = "auto"`, `base_url = https://api.fireworks.ai/inference/v1`, key from
`SABOTEUR_API_KEY` (Fireworks serverless). Facts as printed:

```
none               ok   served_model=deepseek-v4p1-flash-1017-ultrafast ms=2336 parsed_json=yes tokens_in=74 tokens_out=304
json_object        ok   served_model=deepseek-v4p1-flash-1017-ultrafast ms=879  parsed_json=yes tokens_in=95 tokens_out=219
json_schema        ok   served_model=glm-5p3-flash ms=2133 parsed_json=yes tokens_in=57 tokens_out=53
json_object_schema ok   served_model=glm-5p3-flash ms=1849 parsed_json=yes tokens_in=57 tokens_out=64
```

Ruling (recorded): default `[llm] response_format = "json_schema"` — schema-enforced
JSON, both structured modes parsed; ~2 s latency per call is acceptable against
`max_calls = 60`. `served_model` differs per mode (routing): deepseek-v4p1-flash for
plain/json_object, glm-5p3-flash for the schema modes.

Open question 2 (auto + response_format): **answered** — `auto` accepts all four
modes; short structured calls came back 0.9–2.3 s and parsed as JSON in every mode.
Open question 3 (Claude-served turns in Nexus Analytics): still open, user checks
the Analytics panel.
