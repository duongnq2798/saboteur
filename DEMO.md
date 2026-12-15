# Demo: Saboteur catches tests that only look finished

## Setup (once)

```powershell
uv run python scripts/demo_setup.py $env:USERPROFILE\saboteur-demo
cd $env:USERPROFILE\saboteur-demo
python -m venv .venv
.venv\Scripts\python -m pip install pytest
saboteur init --yes
```

Make sure `SABOTEUR_API_KEY` (or `FIREWORKS_API_KEY`) is set in the shell that starts Claude Code. Never paste the key into a file in the repository.

## The scripted task (paste into Claude Code, started with `nexus claude`)

> Add a loyalty discount: members get 5% off orders of 100 or more, and free shipping over 500. Use it in `cart_total` when `member=True`. Add tests.

## What should happen

1. Claude Code edits `pricing.py`, adds tests, and says it is done.
2. The status line shows "Saboteur is testing the tests…".
3. If the new tests miss a boundary (exactly 100 or exactly 500), Saboteur blocks "done". It names the planted bug that slipped through, and a generated test proves the bug matters.
4. Claude Code strengthens the tests. On the next stop, Saboteur reports "1 of 1 hole from the last round is now closed" and lets it finish.
5. Open the `report.html` path printed in the message.

## Recording checklist (Day 6)

- Terminal font at 16 pt or larger; no API key, email or billing details on screen.
- Record the full loop once with no cuts, then a short edit for the video.
- Save the run folder (`.saboteur/runs/<id>/`). Its `events.jsonl` replays the run in the report.
