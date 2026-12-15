#!/usr/bin/env bash
# Creates the Timber goal and one tracking issue per plan task in Paperclip.
set -euo pipefail
export PATH=$HOME/.local/bin:$PATH; . "$HOME/.nvm/nvm.sh" >/dev/null
C=970f3754-5f76-420e-b7ef-412eec277bb5
A=(--api-base http://127.0.0.1:3100 -C "$C")
GOAL=$(paperclipai goal create "${A[@]}" --json --title "Chùa Một Cột end to end by Dec 20, 22:00 VN" \
  --description "Ship Timber · Mộc Bản: procedural 3D Chùa Một Cột, timeline, exploded joinery, cited AI guide via Nexus auto, bilingual, README, demo. Plan: docs/plans/2026-12-15-timber-chua-mot-cot.md. Engineering is executed by Gas Town (beads ti-t1..ti-t12)." \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
echo "goal $GOAL"
while IFS='|' read -r bead title; do
  paperclipai issue create "${A[@]}" --standalone --goal-id "$GOAL" --priority high --status todo \
    --title "$title" --description "Tracked here; executed by Gas Town bead $bead (rig timber). Plan task: docs/plans/2026-12-15-timber-chua-mot-cot.md" \
    --kv "bead=$bead" --json | python3 -c 'import sys,json;d=json.load(sys.stdin);print(d.get("identifier") or d.get("id"), d["title"])'
done <<'LIST'
ti-t1|T1: Scaffold, CI and docs
ti-t2|T2: Data contracts, sources and cited parameters
ti-t3|T3: Timeline data and view store
ti-t4|T4: Geometry - pond, steps, pillar, struts, floor
ti-t5|T5: Geometry - pavilion body
ti-t6|T6: Geometry - roof with đầu đao and ridge ornament
ti-t7|T7: Scene, assembly and page shell
ti-t8|T8: Exploded joinery view and part info panel
ti-t9|T9: Timeline UI and era scenes
ti-t10|T10: AI guide - facts, prompt, rate limit, Nexus route, fallback
ti-t11|T11: Guide panel UI
ti-t12|T12: End-to-end, accessibility, performance and README
LIST
