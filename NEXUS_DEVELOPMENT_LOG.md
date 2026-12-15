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

Runtime key status (Dec 15): no `SABOTEUR_API_KEY` / `FIREWORKS_API_KEY` in the
environment yet. Per the Day-1 fallback, the user creates a Fireworks serverless key
and sets `SABOTEUR_API_KEY` in the user environment if the Nexus key can't be used
at runtime. Until then the probe and the live tests are deferred; they never block
the offline engine work.
