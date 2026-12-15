"""report.html: one self-contained file. The verdict and events are embedded; the Day-4 web app replaces TEMPLATE."""
from __future__ import annotations

import html
import json
from pathlib import Path

from saboteur.events import read_events, redact
from saboteur.models import Verdict
from saboteur.verdict import ranges

HONESTY = ("Saboteur plants bugs on purpose, in memory only, to test your tests. "
           "A caught bug means a test noticed it. Your files were never changed.")

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Saboteur report: __TITLE__</title>
<style>
body{font:16px/1.6 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#16130f;background:#f6f1e7}
h1{font-size:1.6rem;line-height:1.25}.honesty{font:13px/1.5 ui-monospace,monospace;color:#5e574c}
code,pre{font:14px/1.5 ui-monospace,monospace;background:#fffdf8;padding:.1rem .3rem;border-radius:4px}
li{margin:.4rem 0}.count{font-size:2.2rem;font-variant-numeric:tabular-nums}
</style></head><body>
<p class="honesty">__HONESTY__</p>
__BODY__
<script type="application/json" id="saboteur-data">__DATA__</script>
</body></html>
"""


def _e(s: object) -> str:
    return html.escape(str(s), quote=True)


def _body(v: Verdict) -> str:
    out = [f"<h1>{_e(v.headline)}</h1>"]
    if v.planted:
        out.append(f'<p class="count">{v.caught} of {v.planted}</p><p>planted bugs were caught by your tests.</p>')
    if v.newly_failing:
        out.append("<h2>Tests that passed before and fail now</h2><ul>"
                   + "".join(f"<li><code>{_e(n)}</code></li>" for n in v.newly_failing) + "</ul>")
    if v.holes:
        out.append("<h2>Bugs that slipped through, with proof</h2><ul>")
        for h in v.holes:
            m = h.mutant
            out.append(f"<li>{_e(m.bug_description)}<br><code>{_e(m.path)}:{m.start_line}</code>"
                       f"<pre>was: {_e(m.original_snippet)}\nbug: {_e(m.mutated_snippet)}</pre>"
                       + (f"<pre>{_e(h.proof.test_code)}</pre>" if h.proof.test_code else "")
                       + (f"<p>With the bug, the proof fails: <code>{_e(h.proof.bug_output)}</code></p>"
                          if h.proof.bug_output else "") + "</li>")
        out.append("</ul>")
    if v.unproven:
        out.append("<h2>Slipped through, but we couldn't show this matters</h2><ul>"
                   + "".join(f"<li>{_e(m.bug_description)} <code>{_e(m.path)}:{m.start_line}</code></li>"
                             for m in v.unproven) + "</ul>")
    if v.inert:
        out.append("<h2>New tests that pass even without the change</h2><ul>"
                   + "".join(f"<li><code>{_e(n)}</code></li>" for n in v.inert) + "</ul>")
    if v.uncovered:
        out.append("<h2>Changed lines no test runs</h2><ul>"
                   + "".join(f"<li><code>{_e(u.path)}</code>: lines {_e(ranges(u.lines))}</li>" for u in v.uncovered)
                   + "</ul>")
    if v.skip_reason:
        out.append(f"<p>{_e(v.skip_reason)}</p>")
    return "\n".join(out)


def write_report(run_dir: Path, verdict: Verdict, events_path: Path) -> Path:
    # Redact the verdict before it is rendered or embedded, so the body and the data blob are both clean.
    verdict = Verdict.model_validate(redact(verdict.model_dump(mode="json")))
    data = {"verdict": verdict.model_dump(mode="json"), "events": read_events(events_path)}
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = (TEMPLATE.replace("__TITLE__", _e(verdict.headline)).replace("__HONESTY__", _e(HONESTY))
            .replace("__BODY__", _body(verdict)).replace("__DATA__", blob))
    out = Path(run_dir) / "report.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    return out
