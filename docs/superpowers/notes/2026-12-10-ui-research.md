# Web UI research: making a live test run understandable to people (2026-12-10)

Input for spec §5.12 and for the later `DESIGN.md`.

Three limits on this research:
- No polished interactive explainer of mutation testing seems to exist, so Saboteur would be close to the first.
- The Awwwards and Godly gallery picks were only weakly verified.
- Mobbin was skipped by the user's decision on Dec 10 (it needs a login).

## References and the technique each one teaches

### Explanation and storytelling

| Reference | Technique |
|---|---|
| Ciechanowski, *Mechanical Watch* — https://ciechanow.ski/mechanical-watch/ | Adds one concept per figure; you scrub time yourself; each part keeps the same colour everywhere |
| Bret Victor, *Ladder of Abstraction* — https://worrydream.com/LadderOfAbstraction/ | One concrete case, then all cases, then the aggregate |
| Nicky Case, *Evolution of Trust* — https://ncase.me/trust/ | Predict, then reveal; strategies become characters in a tournament |
| Red Blob Games, *A\** — https://www.redblobgames.com/pathfinding/a-star/introduction.html | One persistent stage; the algorithm's real state is drawn |
| Bloomberg, *What's Really Warming the World* — https://www.bloomberg.com/graphics/2015-whats-warming-the-world/ | One suspect at a time against a fixed bar |
| samwho, *Load Balancing* — https://samwho.dev/load-balancing/ | Units shown as dots; failures you can see; side-by-side comparison |
| Josh Comeau, *Flexbox* — https://www.joshwcomeau.com/css/interactive-guide-to-flexbox/ | Animates from the old state to the new one; plain words before the term |
| Distill, *Communicating with Interactive Articles* — https://distill.pub/2020/communicating-with-interactive-articles/ | Stepped "slideshow" layouts beat free scroll for comprehension |
| Hannah Potter, *Mutant explanations* (FSE '25) — https://hannahpotter.github.io/projects/mutantion_testing | Show a mutant as a one-token before/after diff, not as an ID |

### Products that handle live process data well

| Reference | Technique |
|---|---|
| Stryker report — https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/ | State model worth reusing; jargon to avoid |
| Playwright Trace Viewer — https://playwright.dev/docs/trace-viewer | Before/after snapshots; filmstrip |
| Sentry Session Replay — https://docs.sentry.io/product/explore/session-replay/web/replay-details/ | Timeline with chapter marks |
| Temporal UI — https://temporal.io/blog/the-dark-magic-of-workflow-exploration | Three density levels |
| Vercel dashboard — https://vercel.com/blog/dashboard-redesign | Summary first, logs on demand |
| Chromatic — https://www.chromatic.com/docs/test | A reviewable diff accepted by a person |
| Linear redesign — https://linear.app/now/how-we-redesigned-the-linear-ui | Restraint; colours chosen in LCH |

### Product Hunt neighbours and design galleries (checked in the browser, Dec 10)

**How these were found.** Product Hunt ranks by votes and reviews, not by design. So we shortlisted products from its *AI Code Testing* and *Code Review Tools* categories that sit next to Saboteur, opened each live site, and judged the UI ourselves. We then scanned the design galleries the user suggested.

| Product (PH standing) | What it does best | What Saboteur takes |
|---|---|---|
| **Prelint**: "Prevent product drift in AI-written code" (PH #1 Product of the Day and #1 Product of the Week, shown on its site) — https://prelint.com | The hero is the **real output**: a PR review card. It opens "This pull request makes 3 product decisions." Each finding is a bold plain fact, then its consequence for a person, then the rule it breaks. For example: "**Payments do not send the order notification.** The customer does not get the email or the receipt. Your architecture rule says that each order change sends a notification." Each finding has a verdict chip ("Agree", "Agree with concerns"). The whole card has a verdict ("Discuss first") and ends with an "Open question." A 10×10 square grid shows "40%" as units. | **The Story-level card format.** Each slipped bug follows the same pattern: a bold fact ("An order of exactly 40 still pays shipping."), then the request it breaks ("You asked for free shipping from 40."). A chip says "Proven" or "We couldn't show this matters". One verdict sits on top ("Blocked: 1 proven hole"). Bugs we couldn't prove sit under an "Open question" line. **N of M caught** is drawn as one dot per real planted bug, using the same dot as the net's bug tokens, and each dot opens its replay. |
| **CodeRabbit** (code review; PH page shows 4.9 from 16 reviews) — https://www.coderabbit.ai | The hero is a five-step strip: 01 Review, 02 Prioritize, 03 Understand, 04 Secure, 05 Verify. It plays on its own and has a **pause button**. The "Verify" panel shows "Checkout with SAVE20", a passed check ✓, a failed check ✗ marked "Mismatch", then **Expected $80 / Charged $100** as two big numbers, and an "Example evidence" progress bar. | **The proof card.** It shows the proof call with two big tabular numbers: **your code → 0**, **with the bug → 5**, with the mismatch labelled in words. The engine plan now records the failure line (`TestRecord.message` → `Proof.bug_output`, Tasks 2, 5, 15 and 17), so these numbers come from the run. The replay timeline gets numbered chapters plus a pause control (WCAG 2.2.2). |
| **Ito**: "AI code review that runs your code" (the closest concept) — https://www.ito.ai | It promises "detailed proof on every finding: video, logs, reproduction steps, re-run on fix, prompt to fix". It also has a "try it on an open-source PR without signing up" page with example reports. **But its example report link failed on Dec 10** (Cloudflare 1016, origin DNS error on `app.ito.ai`). | Every finding offers the same next actions: **copy the proof test**, **copy the prompt for your agent** (the block feedback), and **re-run on fix**, which is the round-2 re-check ("1 of 1 hole from the last round is now closed"). The sample report on our landing page is the **self-contained `report.html`**, so it cannot break the way Ito's did. |
| **cubic**: "Cursor for code review" — https://www.cubic.dev | A dark hero with a soft glow, plus a third-party benchmark badge ("#1 AI code reviewer"). | **Rejected:** glow decoration and "#1" claims. Our benchmark is shown as our own small suite, with the labels committed before the results and the limitations stated next to the numbers. |
| **Saaspo → Developer tools** (68 landing pages) — https://saaspo.com/industry/developer-tools-saas-websites-inspiration | The category floor: real product UI as the hero (Hoplite, Semaloop), numbered steps ("01 Test webhooks…", LocalCan), mono eyebrows, one strong accent. | Confirms that the hero is the real report (the net plus the card), never an illustration. |
| **Dark.design** — https://www.dark.design | Dark dev-tool sites such as Railway and V7: high contrast, product canvases. | Ruling below: light by default, dark as an option. |
| **Minimal Gallery** — https://minimal.gallery | Type, white space, one idea per screen. | Supports a quiet Story level: one headline, three numbers, one action. |
| **Godly** — https://godly.website | It now redirects to recent.design, which is mostly art and motion pieces. | Low relevance. No WebGL or showpiece motion (premium-product-ui §10). |
| **Mobbin** — https://mobbin.com | 600k+ real screens, searchable by flow. | **Skipped** by the user's decision on Dec 10 (it needs a login). The flows it would have covered are already covered by the references above. |

**The category floor** (what all of them do):
- the real product output in the hero;
- a free start with no card;
- logo walls and testimonials;
- dark-first visuals.

**Where Saboteur goes beyond the floor:**
- every hole carries a proof that was **run**: it passes twice on the code and fails on the bug;
- a Story level that someone who doesn't code can read;
- a replay that works offline.

**Rulings** ("Ruling: decision — why — cost if wrong"):
- **Rule 1.** Ruling: the hero is a real run of the demo task (the net plus the Prelint-style card), with no illustration — why: every strong neighbour shows its real output, and our pictures are data — cost if wrong: an unclear first frame. Mitigation: a 60-second test with one person who doesn't code on Day 4.
- **Rule 2.** Ruling: light theme by default, with a dark theme for the terminal-adjacent replay — why: the second reader is not a developer, and light reads as more trustworthy (premium-product-ui §3.1), while the dark galleries serve developer taste — cost if wrong: it looks less "dev-tool". Mitigation: show both themes as screenshots on Day 4 and let the user choose.
- **Rule 3.** Ruling: no logo wall, no testimonials, no "#1" badge — why: we have no customers, and inventing traction is disqualifying — cost: less social proof. We use honest proof instead: the open benchmark and the recorded live loop.
- **Rule 4.** Ruling: no rotating headline words (CodeRabbit swaps quality / control / security) — why: motion that carries no data — cost: none.

## Metaphors weighed

| Metaphor | Verdict |
|---|---|
| **Safety net** | **Chosen.** Intuitive, and driven by real data: threads come from the coverage map, catches from the killing test. Showing slack threads ("ran, didn't notice") stops it from implying that coverage alone means safety. |
| Planted defects / inspection | Kept as the **copy framing** ("we planted 24 bugs"), not as the picture. |
| Immune system | Too cheesy; nothing in it maps to coverage. |
| Crash test | Implies a single big impact. |
| Sieve | Wrong polarity: a sieve is meant to let things through. |
| Lock and pick | Reads as a security product. |

## Pitfalls to avoid

- Log walls.
- Inverted jargon (killed / survived).
- Red/green inversion: in mutation testing a failing test is good news.
- Percentages shown without a denominator.
- Colour as the only signal.
- Layout that jumps while events stream in.
- Spinners with no narration.
- Ending on data instead of telling the reader what to do next.
- Showpiece animation that carries no data.
