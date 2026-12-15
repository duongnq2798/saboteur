#!/usr/bin/env bash
# Creates one bead per plan task in rig "timber", then wires the dependencies.
set -euo pipefail
export PATH=/usr/local/go/bin:$HOME/go/bin:$HOME/.local/bin:$PATH
chmod 700 ~/gt/timber/.beads 2>/dev/null || true
cd ~/gt/timber
# Use the same store Gas Town reads (gt sets these when it calls bd).
export BEADS_DOLT_DATA_DIR=$HOME/gt/.dolt-data BEADS_DIR=$HOME/gt/timber/.beads

PLAN="docs/plans/2026-12-15-timber-chua-mot-cot.md"
mk() { # id title
  local id="$1" title="$2" n="${1#ti-t}"
  if bd show "$id" >/dev/null 2>&1; then echo "exists $id"; return; fi
  bd create --id "$id" --type task -p 1 "$title" \
    -d "Implement Task ${n} of ${PLAN} (read docs/spec.md and the plan's Global Constraints and Review Focus first). Follow the task's steps exactly: failing test first, then code, then the verification commands. Only touch the files the task lists. Commit with the message the task gives." \
    --acceptance "All steps of Task ${n} checked; npm run lint && npm run typecheck && npm test pass; the task's own tests exist and match the plan." \
    -l timber,plan >/dev/null
  echo "created $id"
}
mk ti-t1  "T1: Scaffold, CI and docs"
mk ti-t2  "T2: Data contracts, sources and cited parameters"
mk ti-t3  "T3: Timeline data and view store"
mk ti-t4  "T4: Geometry - pond, steps, pillar, struts, floor"
mk ti-t5  "T5: Geometry - pavilion body"
mk ti-t6  "T6: Geometry - roof with dau dao and ridge ornament"
mk ti-t7  "T7: Scene, assembly and page shell"
mk ti-t8  "T8: Exploded joinery view and part info panel"
mk ti-t9  "T9: Timeline UI and era scenes"
mk ti-t10 "T10: AI guide - facts, prompt, rate limit, Nexus route, fallback"
mk ti-t11 "T11: Guide panel UI"
mk ti-t12 "T12: End-to-end, accessibility, performance and README"

dep() { bd dep add "$1" "$2" >/dev/null 2>&1 && echo "dep $1 <- $2" || echo "dep exists/failed $1 <- $2"; }
dep ti-t2 ti-t1
for t in ti-t3 ti-t4 ti-t5 ti-t6 ti-t10; do dep "$t" ti-t2; done
for d in ti-t3 ti-t4 ti-t5 ti-t6; do dep ti-t7 "$d"; done
for t in ti-t8 ti-t9; do dep "$t" ti-t3; dep "$t" ti-t7; done
dep ti-t11 ti-t7; dep ti-t11 ti-t10
for d in ti-t8 ti-t9 ti-t11; do dep ti-t12 "$d"; done

echo "--- ready now:"
bd ready 2>/dev/null | grep -E "ti-t" || true
