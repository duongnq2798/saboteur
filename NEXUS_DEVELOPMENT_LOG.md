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

1. Can a Nexus key make runtime calls from a CLI or hook, and what is the cap? — **answered yes (see below); cap not measured yet**
2. Does `auto` accept a JSON `response_format`, and how fast/reliable is it? — **answered (see the Day 1 probe below: all four modes, 0.9–2.3 s, all parsed)**
3. Do turns served by Claude show up in Nexus Analytics? — **open, user checks the Analytics panel**

Runtime key status (Dec 15, corrected): `SABOTEUR_API_KEY` in the user environment
holds the **Nexus API key** (`saboteur-buildathon`, created on the Nexus web "API Keys"
page under the registered account). It is **not** a Fireworks serverless key; no
serverless key was created. The key never sits in a tracked file.

Open question 1 (can a Nexus key make runtime calls from a CLI or hook?): **answered,
yes.** The probe below ran from a plain Python script with the Nexus key and
`model = "auto"`, and every call succeeded. On the Pro plan only `auto` is accepted
(the Nexus docs say naming an open model directly returns HTTP 403). The cap is not
measured yet.

## Day 1 probe (2026-12-15, `uv run python scripts/probe_fireworks.py`)

`model = "auto"`, `base_url = https://api.fireworks.ai/inference/v1`, key from
`SABOTEUR_API_KEY` (the Nexus API key). Facts as printed:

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
Open question 3 (Claude-served turns in Nexus Analytics): still open. Checked
2026-12-15 on the Nexus Analytics page (Usage, last 14 days, grouped by model): 2.47M
tokens on Dec 15, all served by open models (`glm-5p3`, `deepseek-v4p1-flash-1017`,
`glm-5p3-flash`). No Claude model appeared, so it is not yet known whether Claude-served
turns are listed. Two probe calls were served by `deepseek-v4p1-flash-1017-ultrafast`,
and the Nexus sidebar showed "Ultra-fast is on".

## Runtime LLM calls (2026-12-15, Task 12 live test)

The first real runtime calls from Saboteur's own LLM client (Fireworks OpenAI-compatible
endpoint, `model = "auto"`, Nexus key, `response_format = "json_schema"`):

- `uv run pytest tests/test_llm.py -m live -v` → **1 passed** in 3.69 s.
- `served_model` observed: `deepseek-v4p1-flash-1017-ultrafast`.
- A separate json_schema probe call: error None, 115 tokens in, 104 tokens out, 1731 ms.
- These calls are runtime usage (planted-bug/proof generation), separate from the
  development usage made through the coding agent.

## Day-2 pivot check (2026-12-15, engine plan Part 2 Task 14 Step 6)

Scratch repo, `model = "auto"`, `Budget(10, 0.0)`, five lenses, one live run:

```
20 {'valid': 13, 'outside the change': 5, 'duplicate': 2}
```

13 of 20 LLM planted bugs were `valid` (65%) — well above the one-third pivot trigger.
**No pivot:** LLM bugs stay enabled; operator bugs run alongside them.

## response_format re-measure (2026-12-15, controller ruling 11)

10 calls per mode on the same probe prompt (`auto`, Nexus key):

```
json_object    n=10 parsed=10/10 median_ms=1242 min=964  max=1562 models=['deepseek-v4p1-flash-1017-ultrafast', 'glm-5p3-flash']
json_schema    n=10 parsed=10/10 median_ms=1111 min=912  max=1413 models=['deepseek-v4p1-flash-1017-ultrafast', 'glm-5p3-flash']
```

Both modes parse 10/10; json_schema was not slower (median 1111 ms vs 1242 ms) and
enforces the schema. The default stays `response_format = "json_schema"`.
