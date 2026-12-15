# Visual design of Western Michelin-level plant-based / vegetarian fine-dining websites (Dec 2026)

Method note: every site below was opened live on 2026-12-15 in a browser at a 1440x900 viewport. Values marked **[M]** were read from computed CSS (`getComputedStyle`), `document.fonts`, or the site's own stylesheets fetched with curl. Values marked **[E]** are estimates from screenshots. If a value is not marked, treat it as **[M]** when it is a px/hex number and **[E]** when it is a description. Hex values come from CSS where the source gave rgb(); I converted rgb to hex myself (e.g. rgb(21,50,92) = #15325C). No forms were submitted, no cookie banners were accepted, and nothing was logged into.

Status caveats:
- Eleven Madison Park is no longer purely plant-based. It brought meat and fish back from 14 Oct 2025, but it still offers a fully plant-based tasting menu — [CBS News](https://www.cbsnews.com/newyork/news/eleven-madison-park-ends-vegan-only-menu); [Green Queen](https://www.greenqueen.com.hk/eleven-madison-park-vegan-meat-seafood-menu-daniel-humm/).
- ONA (Arès/Arcachon) closed in 2022. I found no live site to inspect — [Wikipedia](https://en.wikipedia.org/wiki/ONA_(restaurant)).
- I could not inspect Avant Garden (NYC): the domain did not resolve, and the restaurant appears closed (not verified). Ava Gene's (Portland) is an Italian restaurant, not a plant-based one, so I left it out.
- Swapped in as peers: **Xavier Pellicer** (Barcelona, vegetable-led tasting menus with vegan, vegetarian and omnivore options) and **Gauthier Soho** (London, fully vegan).
- I could not find KLE (Zurich): none of my guessed domains resolved.

---

## Key Question 1 — Per-site design inventory (cover Joia, EMP, ONA, Plates, Tian, Cookies Cream, Seven Swans, Gauthier Soho, peers)

### Takeaway
The best sites, Joia and Xavier Pellicer, are custom-built (SvelteKit + Sanity, Astro + Tailwind). Each uses one or two licensed typefaces, a strict 2–4 colour palette, full-bleed cover photography and almost no chrome. The other sites run on Squarespace, WordPress, Elementor or legacy hand-coded HTML, and their luxury comes from a classic serif plus whitespace rather than from craft. Measured component specs per site are below.

### Cited Findings

#### 1. Joia — Milan (vegetarian, Michelin star + green star) — https://joia.it/it
- **Stack:** SvelteKit (`/_app/immutable/` assets), Sanity CMS (`cdn.sanity.io` og:image), Vidstack video player (`vds-*` CSS) — [joia.it source](https://joia.it/it). The footer credits "Design by Frakas" — [joia.it](https://joia.it/it). Frakas's Behance profile lists a "JOIA WEBSITE" project, but I could not read the case-study text (Behance returned HTTP 429) — [Behance/frakas](https://www.behance.net/frakas).
- **Typeface:** a single family, **ABC Marist** Book. It is self-hosted (`ABCMarist-Book.woff2`, declared `font-weight:350`) and is the only font loaded. CSS tokens: `--font-serif:"ABC Marist","Times New Roman"`, with `--font-sans:"Arial"` as a fallback/system role [M] — [joia.it CSS 0.PLAgPYXC.css](https://joia.it/_app/immutable/assets/0.PLAgPYXC.css). The "ABC" prefix is Dinamo's naming convention (foundry attribution not verified on page). There is no separate display face: the "display" is a hand-drawn green script **"Joia" wordmark** that fills the hero [E, screenshot].
- **Type scale [M]:** a flat, one-size system. Body, h3, h4, nav and buttons are all **16px / 18px line-height**. Headings are set lowercase (`text-transform: lowercase`), not larger. Footer and small text are 14/16, the language label is 12/18. Tokens: `--text-base:1.6rem; --text-base--line-height:1.8rem; --text-s:1.4rem` (root = 10px). Paragraph columns are 689px wide (two columns at 1440), and the intro paragraph spans 1393px.
- **Colour [M]:** `--color-green:#057953` for all text, rules and the wordmark. Backgrounds are white (transparent body over white) plus #F5F5F5. The overlay menu text is white #FFFFFF on photography.
- **Spacing/layout [M]:** fixed header 50px tall, 12px padding, transparent, no border. Hero block is 900px tall (100vh), padding 48/16/16. Content sections use **192px top padding** (`pt-24`). Gallery images are 1425×950 `object-fit:cover`, near full-bleed. Page height ≈ 5,063px.
- **Navigation:** the top bar has only three items: wordmark/tagline at left, centred season label ("Inverno 2026-27"), and "prenota", "regala" plus a burger at right. The full menu is a full-screen overlay with white text [M/E].
- **Menu presentation [M] (/it/menu):** 10 courses in a single 695px column. Each item is 54px tall with a **24px gap** and no dividers. The course title is lowercase, 16/18. The description is 16/18 in the same colour. "Hierarchy" comes from case and order only — [joia.it/it/menu](https://joia.it/it/menu).
- **Motion [M]:** `a:hover {opacity:.4}`. Transitions are `opacity .2s cubic-bezier(.51,.19,.1,1)` and `transform .6s cubic-bezier(.51,.19,.1,1)`. There are 21 `.fade-in` elements, so content fades in on scroll. Video uses the Vidstack player.
- **Imagery [E]:** large, soft daylight dish and room photography cropped full-bleed, with no props clutter.

**Joia component table**
| Component | Spec | Src |
|---|---|---|
| Primary/booking link "Prenota" (header) | 26px h, padding 4px 8px, 16px ABC Marist w400 (face 350), lowercase, no border, transparent bg, `backdrop-blur-xl`, colour #057953, transition opacity .1s ease-in, hover opacity .4 | M |
| Ghost button "Prenota" (menu overlay) | 26px h × 114px w, padding 8px, 1px solid #FFFFFF border, **radius 3px**, transparent bg, 16px lowercase small-caps class, transition opacity .2s cubic-bezier(.51,.19,.1,1) | M |
| Accordion / list row (button) | 44px h, padding 12px 0, full column width (688px), border-bottom 1px #057953, flex space-between, transition opacity .1s cubic-bezier(.4,0,1,1) | M |
| Text link | "Scopri di più ->" uses an arrow glyph with no underline. Legal links are underlined (auto offset). | M |
| Nav items | 16px/18px, padding 4px 8px, tracking normal, lowercase | M |
| Course item | title + description both 16/18, item gap 24px, column 695px | M |
| Cards/panels | none (no radius, no shadow anywhere) | M |
| Dividers | 1px solid #057953 (rows) and 1px #FFFFFF (overlay) | M |
| Inputs (newsletter) | 18px h, no padding, no border, transparent, white 16px text | M |
| Type scale | h1–h4 = 16/18; body 16/18; small 14/16; caption 12/18 | M |

#### 2. Eleven Madison Park — New York (3 stars; plant-based 2021–Oct 2025) — https://www.elevenmadisonpark.com
- **Stack:** Squarespace 7.1 (sqspcdn component CSS), with Resy and Tock booking — [EMP source](https://www.elevenmadisonpark.com/).
- **Typefaces [M, document.fonts]:**
  - From Adobe Fonts (p.typekit.net): **nobel** (100/300/700 + italics), **plantin** (300/700 + italics) and **neue-haas-grotesk-display** 500.
  - From the Squarespace font library: **EB Garamond** 400 and **Inter Tight** 500.
  - Usage: nobel for nav/buttons (display), EB Garamond for body text.
- **Type scale [M]:** nav is nobel 17.68px / 35.36px, weight 300, **uppercase**, letter-spacing 0.3536px (0.02em). Body is EB Garamond 16px / 25.6px (1.6), letter-spacing 0.4208px (~0.026em). Inputs are EB Garamond 21.04px. Buttons are nobel 20.2px.
- **Colour [M]:**
  - Text #000000 on #FFFFFF.
  - Brand navy rgb(21,50,92) = **#15325C** for the newsletter button and skip link.
  - Resy CTA rgb(252,72,55) = **#FC4837**, which is Resy's colour, not EMP's.
  - Input border rgba(0,0,0,.12).
- **Layout [M/E]:** header is absolute, 266px tall, with a centred 380×177 logo image of the four-leaf EMP mark and an uppercase nav row below it. The first section has 266px top padding to clear the header. The hero is a 1342×675 gallery image (`object-fit: contain`) — a documentary kitchen photo of the chef plating [E]. Page height is only 2,044px, a short homepage. The footer has address, phone and Instagram in EB Garamond 16/25.6.
- **Motion [M]:** Squarespace "preFade fadeIn": nav items fade in with `opacity 1.5s` and staggered ~0.02s delays. There are 45 animated elements.

**EMP component table**
| Component | Spec | Src |
|---|---|---|
| Primary CTA "Book on Resy" | 59.4px h × 341.8px w, padding 0 20.2px, nobel 20.2px w700, no transform, no border, **radius 6.4px**, bg #FC4837, white text, transition opacity .1s linear | M |
| Secondary button "Sign Up" (newsletter) | 64px h, padding 22.4px 32px, nobel 20.2px w300, radius 0, bg #15325C, white | M |
| Nav item | nobel 17.68/35.36 w300 uppercase, tracking 0.02em, padding 1.768px 0; items spaced ~100px apart (x positions 323, 582, 685, 877) | M |
| Text link | underline solid **1px**, **offset 3.2px**, black | M |
| Input | 73.8px h, padding 22.4px 32px, EB Garamond 21.04px, 1px border rgba(0,0,0,.12), radius 0, white bg | M |
| Cards | none (only a header drop-shadow wrapper) | M |
| Dividers | none found on home | M |
| Type scale | No h1–h3 on home. Nav 17.68, body 16/25.6, input 21.04, button 20.2. | M |

#### 3. ONA — Arès (closed)
- ONA closed permanently in 2022, so there is no current site to inventory — [Wikipedia](https://en.wikipedia.org/wiki/ONA_(restaurant)). `restaurant-ona.fr` returned no response (curl code 000).

#### 4. Plates — London (UK's first vegan Michelin star, Feb 2025) — https://plates-london.com
- **Context:** Michelin star awarded Feb 2025 — [Michelin Guide](https://guide.michelin.com/en/article/dining-out/plates-london-michelin-star-vegan-vegetarian-plant-based-inspector).
- **Stack:** WordPress, Smart Slider 3 (`n2-ss` classes), jQuery. Booking runs through SevenRooms/Tock scripts — [plates-london.com source](https://plates-london.com/).
- **Typeface [M]:** a single family, **Baskerville URW** (Adobe Fonts family `baskerville-urw`, 400 only). Faux-bold 600 is used on one h2.
- **Type scale [M]:**
  - h1 60/66, **letter-spacing 8px** (0.13em), max-width 1000px.
  - Hero h2 50/57, white.
  - h3 "Dine"/"Stay" 58/68, letter-spacing 8px.
  - h3 "Latest news" 30/44.
  - Lead paragraph 24/33.6, **max-width 767px**.
  - Body 18/25.2.
  - Menu dish line 18/30.
  - Menu section title 26/40.
- **Colour [M]:** #1D1D1B (most frequent inline hex, near-black), black text, and white text over photography. No accent colour.
- **Layout [M/E]:**
  - Absolute transparent header, 190px tall with 20px padding, logo at left.
  - The header doubles as a multi-column sitemap: Restaurant / Menu / Events / Vouchers | Plates Farm France / Community | Special Events … Each column is topped by a 1px white rule (SPAN h1).
  - Full-viewport hero slider, 1858×1174 image `cover`, showing the restaurant façade with awnings [E].
  - Centred "Welcome to Plates" with three stacked outlined buttons (Menu / Farm & Retreats / Events) [E].
  - "Dine"/"Stay" split tiles.
- **Menu presentation [M] (/tasting-menu):** single 826px column. Each dish is one 18/30 sentence with 20px bottom margin. Menu names ("Signature Menu", "Discovery Menu") are 26/40. No prices on the lines and no rules — [plates-london.com/tasting-menu](https://plates-london.com/tasting-menu/).
- **Footer [M]:** newsletter widget rows with border-bottom 1px #FFFFFF and padding-bottom 40px, then "Say Hello" 22px w600 ls 1px.

**Plates component table**
| Component | Spec | Src |
|---|---|---|
| Primary "Book Now" (header) | 44px h × 166px, padding 9px 10px 9px 26.6px, **min-width 120px**, Baskerville 18/24 w400, no transform, **1px solid #FFF border, radius 0**, transparent bg, transition .3s cubic-bezier(.25,.01,.04,1) | M |
| Ghost "Sign up to our newsletter" | 41px h, padding 7px 10px, min-width 135px, Baskerville 24/25, 1px white border, radius 0 | M |
| Hero outlined buttons (Menu / Farm & Retreats / Events) | Thin 1px white outline, stacked and centred, ~40px h | E |
| Nav item | Baskerville 18/25.2, tracking normal, padding 0; stacked vertical list per column | M |
| Text link | no underline (footer legal links) | M |
| Course item | 18/30, margin-bottom 20px, width 826 | M |
| Panels | cookie bar only (shadow rgba(172,171,171,.3) 0 -1px 10px) | M |
| Dividers | 1px solid #FFFFFF | M |
| Type scale | h1 60/66 (ls 8px); h2 50/57; h3 58/68 or 30/44; lead 24/33.6; body 18/25.2 | M |

#### 5. TIAN — Vienna (vegetarian, Michelin star + green star; also TIAN Bistro) — https://www.tian-restaurant.com/wien/
- **Stack:** WordPress with Foundation-style `.button.primary/.success/.warning` classes (inference), PhotoSwipe, jQuery. Booking via Formitable — [tian-restaurant.com/wien](https://www.tian-restaurant.com/wien/).
- **Brand splash:** the root URL is a minimal splash on rgb(250,249,246) = **#FAF9F6** with grey text rgb(64,64,65) = #404041. It shows a small "TIAN" logotype and three uppercase links: Restaurant Wien / Bistro am Spittelberg / Tian Zuhause Onlineshop. Those links are **Hebden Grotesque** 17.5/22.75, w700, ls 2px [M] — [tian-restaurant.com](https://www.tian-restaurant.com/).
- **Typefaces (Wien) [M]:** **Lucian** (display, w300) and **Myriad** (400/500/700/900 for text and UI). Hosting source not verified.
- **Type scale [M]:**
  - h1 "Menü" Lucian 78.54/94.25.
  - h2 "FROM SOIL TO SOUL" Lucian 58.92/70.71.
  - Body Myriad 14/22.4 (1.6).
  - Nav Myriad 14/14 w700 uppercase.
  - Footer 12/19.2.
  - Legal 10/16 uppercase.
- **Colour [M]:**
  - Page bg rgb(243,242,239) = **#F3F2EF**; panels #FFFFFF; text #000000.
  - Button tints: rgb(237,233,221) = **#EDE9DD** and rgb(218,217,214) = **#DAD9D6**.
  - Hover rgb(205,194,161) = **#CDC2A1**.
  - Hero illustration uses a fresh leaf-green [E].
- **Layout [M/E]:**
  - Static white header, 140px tall, with a centred "TIAN RESTAURANT" logotype above a centred uppercase nav (Über uns / Menü / Reservierung / Shop / Gruss).
  - Hero is 1425×760: a **hand-painted illustration** of green leaves with brush-script "Es lebe das Leben." [E].
  - Content uses "single-panel" sections, 400–600px tall: a white text panel (827×400, padding 70/60, radius 2px) beside a 413×400 image. Alternating split cards.
- **Menu [M] (/wien/menue):** centred, 14 lines, Myriad 14/22.4, 14px gap. Dish names are uppercase with pipe separators, e.g. "KÜRBIS | INGWER". Wine pairing labels are bold 700 — [tian-restaurant.com/wien/menue](https://www.tian-restaurant.com/wien/menue/).

**TIAN component table**
| Component | Spec | Src |
|---|---|---|
| Primary button (`.button--light`) | **70px h**, padding 28px 56px, **min-width 210px**, Myriad 14/14 **w900 uppercase**, no border, **radius 2px**, bg #FFFFFF, transition background-color .25s ease-out, color .25s ease-out | M |
| Secondary (`.button--dark` / `--grey`) | same geometry; bg #EDE9DD / #DAD9D6; hover (primary class) bg #CDC2A1 | M |
| Nav item | Myriad 14/14 w700 uppercase, padding 13px 20px, transition color .1s linear | M |
| Text link | underline, auto thickness/offset; `#wrap a:hover {text-decoration: underline}` | M |
| Course item | 14/22.4, margin-bottom 14px, centred, max width 1120 | M |
| Cards/panels | padding 70px 60px, radius 2px, white, no shadow, no border | M |
| Dividers | none | M |
| Type scale | h1 78.5/94.3 (Lucian 300); h2 58.9/70.7; body 14/22.4; small 12/19.2; legal 10/16 | M |

#### 6. Cookies Cream — Berlin (vegetarian/vegan, Michelin star) — https://cookiescream.com
- **Stack:** WordPress + **Elementor** (799 class mentions), Swiper, Cookiebot, Zenchef/Formitable booking — [cookiescream.com](https://cookiescream.com/).
- **Typefaces [M]:** **Geologica** (300–700, used for display and body) and **Inter** (400/700, used for nav, buttons and body copy). Both are Google Fonts families; they appear self-hosted via Elementor (source not verified).
- **Elementor global type tokens [M]:**
  - primary Geologica 60px w500
  - secondary Geologica 40px w600
  - text Inter 16px w400
  - accent Inter 16px w500
  - display Geologica 78px w600
  - Inter 28px
- **Measured headings [M]:**
  - h1 "Welcome to Cookies Cream" 35/37, w700, **uppercase**, ls 1px.
  - h2 78/74, w600, ls −2.2px.
  - "MENU" 60/50.
  - h4 40/56.
  - Body Geologica 16/25.6, **w300**.
- **Colour [M, Elementor globals]:**
  - Black **#000000** bg, white **#FFFFFF** text.
  - Accent hot pink **#FF0053**; event button rgb(242,41,91) = #F2295B.
  - Blush **#F9E0E2** (and 60% alpha).
  - Greys **#5B5B5B** and **#B1B1B1**.
  - Overlay #000000E6.
- **Layout [M/E]:**
  - Static header with inline nav (Reservation / Menu / Vouchers & Gifts / Cookies Bar / Careers / About).
  - Hero is a 1425×1192 background image of the dark industrial dining room, with a pink-lips graphic and an uppercase welcome [E].
  - **Very large-radius containers (radius 88px, padding 114px 57px)**.
  - A promo lightbox with a 3px #FF0053 border appears on load.
  - The atmosphere is club/nightlife rather than hushed luxury.
- **Menu [M] (/menu-2):**
  - Elementor price-list items, 283px wide, **32px gap**, in columns.
  - Dish name Geologica 16/26, w700, **uppercase**, ls 1.2px.
  - Ingredients Inter 16/25.6, ls −0.3px.
  - Price Geologica 16, w600, e.g. "22€".
  - Source: [cookiescream.com/menu-2](https://cookiescream.com/menu-2/).

**Cookies Cream component table**
| Component | Spec | Src |
|---|---|---|
| Primary "Book A Table" | 50.4px h × 253px, **padding 14px 84px**, Inter 14/22.4 w700, ls −0.3px, no transform, no border, **radius 55px (pill)**, bg #FFFFFF, text #000, transition .3s | M |
| Accent pill ("New Year's Eve") | same geometry, bg #F2295B, white text | M |
| Nav item | Inter 16/25.6 w400, padding 13px 0, items ~100–180px apart | M |
| Text link | underline, auto offset, white | M |
| Course item | name 16/26 w700 uppercase ls 1.2px; description 16/25.6; gap 32px; column 283px | M |
| Panels | radius **88px**, padding 114px 57px, transparent; lightbox border 3px #FF0053, shadow 2px 8px 23px 3px rgba(0,0,0,.2) | M |
| Dividers | none in content | M |
| Type scale | display 78/74; h2 60/50; h4 40/56; h1 35/37 caps; body 16/25.6 | M |

#### 7. Seven Swans — Frankfurt (vegan, Michelin star) — https://www.sevenswans.de
- **Stack:** hand-coded HTML with `css/normalize.min.css` and `css/main.css`. No CMS or animation libraries detected — [sevenswans.de](https://www.sevenswans.de/).
- **Typefaces [M]:** **Helvetica Neue LT W05 45 Light** (body) and **Helvetica Neue LT W05 65 Medium** (nav). The "LT W05" names are the Monotype/Linotype web-font naming convention (inference).
- **Type and colour [M]:**
  - Body 18px, letter-spacing 0.9px (0.05em), white on **#000000**.
  - CSS also defines a 9rem/9rem display size and 2rem/2rem — [main.css](https://www.sevenswans.de/css/main.css).
  - Other colours: #F2F2F2, #303030, #999.
- **Layout [M/E]:** a single-screen splash (page height = 900px viewport).
  - White box logo top-left (150×220) with "S / SEVEN SWANS".
  - Uppercase nav (RESERVATION, JOBS, CONTACT, IMPRINT) at 18/36.
  - Dark, moody photo of vegetables/roots across the top band [E].
  - Bottom row of press/award logos (Michelin, Gault&Millau, etc., ~86×70 each).
- **Motion [M]:** `transition: all 0.4s ease`; `a.button:hover {background:#fff; color:#000}` (colour invert).

**Seven Swans component table**
| Component | Spec | Src |
|---|---|---|
| Primary booking | Text link "RESERVATION", Helvetica Neue 65 18/36, ls 0.9px, no border/bg | M |
| `a.button` (CSS) | hover inverts to white bg / black text, transition .4s | M |
| Nav item | 18/36, ls 0.05em, items ~90–170px apart | M |
| Cards/dividers/inputs | none | M |
| Type scale | display 9rem/9rem (CSS); 2rem/2rem; body 18px | M |

#### 8. Gauthier Soho — London (fully vegan; Michelin status not verified this session) — https://www.gauthiersoho.co.uk
- **Stack:** legacy hand-coded HTML/PHP (`gs2style.css`, `front-slideshow.css`, `gsstyle-iphone.css`). The layout is fixed-width (images 800×533) — [gauthiersoho.co.uk](https://www.gauthiersoho.co.uk/).
- **Typefaces [M]:** **Raleway 100** (Google Fonts link, `family=Raleway:100`), **Antic Didone** (declared in CSS) and helvetica.
- **Colour [M]:**
  - Black bg #000000.
  - Champagne/taupe **#97866B** (and #978666) used for info text.
  - **#FF0000** red for hover states.
  - #666666, #F2F4F1.
- **Layout [E]:** a press-quote strip at top ("★★★★ Time Out · 9/10 The Times · ★★★★ Metro · 'Terrific' NYT"), then a photo slideshow of the sommelier and dining room. The opening-hours text is tiny (helvetica 9.6px gold) [M].
- **Buttons [M]:**
  - `.sbutton` "View Menus": 56px h, min-width **300px**, padding 15px 32px, Raleway 24/24, **1px dotted #FFFFFF** border, radius 0, transition .2s, hover bg #97866B.
  - `.pbutton` hover: red bg.
  - `.xbutton` hover: black.

#### 9. Xavier Pellicer — Barcelona (vegetable-centred; vegan / vegetarian / omnivore menus) — https://www.xavierpellicer.com
- **Stack:** Astro (`/_astro/`) + Tailwind v4 (theme tokens) — [xavierpellicer.com](https://www.xavierpellicer.com/). The copyright line reads "Nobook Barcelona", which is probably the operator, not the agency. I found no agency credit.
- **Typefaces [M, @font-face]:**
  - **Nib Pro** (400, 400 italic, 600, 700, 700 italic; self-hosted `/fonts/NibPro-*.woff2`) for headings.
  - **Inter** (variable 100–900) for body.
  - **Inter Tight** (variable) for small UI and footer.
  - Tokens: `--font-heading: "Nib Pro", Georgia, serif`; `--font-body: "Inter", "Helvetica Neue"`.
  - Source: [Logo.B2kXL0eA.css](https://www.xavierpellicer.com/_astro/Logo.B2kXL0eA.css).
- **Colour tokens [M]:**
  - `--color-green:#274135`
  - `--color-earth:#F3EDDA` (cream)
  - `--color-earth-2:#DFD8C4`
  - `--color-dark:#121A16`
  - `--color-gold:#C8A45A`
  - `--color-gold-ink:#7A5C1C`
  - `--color-wine:#5A1A22` (the seasonal modal)
  - `--color-accent-green:#80FF9C` (mint CTA)
  - plus #EEE8DF
- **Type scale [M]:**
  - CSS sizes 32/40/44/48/56/64px and Tailwind `--text-2xl:1.5rem`, `--text-3xl:1.875rem`.
  - The homepage was measured at a narrower viewport (pane width, not 1440): h1 "Cocina con conciencia" 40/44 white (max-w 320px); h2 36/36; quote 28/36.4.
  - Measured at 1440: h3 menu names Nib Pro 20/20 w600; body Inter 16/24; micro labels Inter 10/15 w600 uppercase ls 0.25px.
- **Layout [M]:**
  - Fixed transparent 64px header with logo, a mint "Reserva" pill and a burger. The overlay menu lists items in Nib Pro 24/32.
  - Section padding 64–112px vertical.
  - Sections **alternate full-bleed bands**: dark #121A16 → green #274135 → earth #F3EDDA → earth-2 #DFD8C4 → green.
  - Portrait images 673×897 `cover` in two-column splits.
  - One background `<video>`.
  - Page height ≈ 7,026px.
- **Menu [M] (/carta):**
  - Numbered courses: "01" in Inter 12/16 at 30% opacity, dish name Nib Pro 20/28 cream on green.
  - Step count "8 pasos" Nib Pro 16/24, **ls 2.4px (0.15em) uppercase**; price "115€" 16/24.
  - A list of chef influences (Arzak, Jacques Maximin) in rows with `border-t green/10`, py-4.
  - Source: [xavierpellicer.com/carta](https://www.xavierpellicer.com/carta).
- **Motion [M]:**
  - `.nav-link:hover::after {transform: scaleX(1); transform-origin: left}`, an underline that draws in from the left.
  - Transitions opacity .15s cubic-bezier(.4,0,.2,1).
  - Consent animations `consent-rise .26s ease-out`.

**Xavier Pellicer component table**
| Component | Spec | Src |
|---|---|---|
| Primary "Reservar mesa" | **48px h**, padding 0 20px, Inter 14/20 w500, 1px solid rgba(36,48,28,.3), **radius 9999px (pill)**, bg **#80FF9C**, text #274135 | M |
| Header pill "Reserva" | 34px h, padding 0 12px, Inter 12/16 w500, same border/bg, transition opacity .15s | M |
| Secondary pill (icon + label) | 50px h, padding 6px 22px 6px 6px (leading circular icon), Inter 16/24, bg #F3EDDA, no border | M |
| Nav item (overlay) | Nib Pro 24/32; inactive at 70% white; hover underline scaleX 0→1 | M |
| Text link | underline, **offset 4px**, cream at 85% opacity | M |
| Course item | number 12/16 (30% α) + name 20/28; list rows border-top 1px green/10%, padding-bottom 16px | M |
| Panel (banner) | radius 16px, padding 16px, bg #121A16 at 95% | M |
| Dividers | 1px, 10% alpha of #274135 | M |
| Type scale | 64/56/48/44/40/32 display steps (CSS); h2 36/36; h3 20/20; body 16/24; label 10/15 caps | M |

### Inferences
- The two custom builds (Joia, Xavier Pellicer) define their system with **tokens** (colour vars, a single type token set) and enforce it everywhere. The template sites (Elementor, Squarespace) show token sprawl: Cookies Cream has 17 global colours and EMP loads 6 families.
- Booking is always reachable in **one click from the header**. The most premium executions render it as a quiet text link or slim outline/pill (Joia, Seven Swans, Plates). Loud brand-coloured CTAs only appear where a third-party widget supplies them (EMP's Resy coral) or on nightlife-leaning brands (Cookies Cream pink).

### Gaps
- I could not read the Frakas (Joia) Behance case-study text because of rate limiting. No Awwwards entries or agency write-ups were found for any of these sites.
- ONA has no live site. I could not inspect Avant Garden or KLE (domains unresolved).
- Hover states are measured only where the stylesheet was same-origin. Focus states were mostly not defined beyond browser defaults (not verified per site).
- I did not inspect mobile layouts, except Xavier Pellicer's homepage, which was accidentally captured at a narrower width.
- The Michelin status of Seven Swans, Tian, Cookies Cream and Gauthier for the 2026 guide was not re-verified this session. Joia's star + green star is stated in its own meta description ([joia.it](https://joia.it/it)).

---

## Key Question 2 — How do they combine warmth and luxury? What type scale and spacing make them feel expensive?

### Takeaway
They signal luxury through *restraint and rhythm*, not ornament. That means one or two typefaces (usually a literary serif), very few sizes, generous line-height (1.5–1.6 body), 64–192px section padding, near-monochrome palettes, and full-bleed photography. Warmth comes from organic off-white/cream and deep-green or earth backgrounds, hand-made marks (a script wordmark, a painted illustration), and soft natural-light imagery.

### Cited Findings
- **Few sizes, small text, big space:**
  - Joia sets every heading at the same 16px as body text, distinguished only by lowercase. Content sections then get 192px top padding [M] — [joia.it](https://joia.it/it).
  - Tian's body copy is only 14/22.4, offset by 78px/59px Lucian light headings [M] — [tian-restaurant.com/wien](https://www.tian-restaurant.com/wien/).
- **Literary serifs carry the "expensive" voice:**
  - Plates: Baskerville URW only [M] — [plates-london.com](https://plates-london.com/).
  - EMP: EB Garamond body with nobel/plantin from Adobe Fonts [M] — [elevenmadisonpark.com](https://www.elevenmadisonpark.com/).
  - Xavier Pellicer: Nib Pro headings with Inter body [M] — [xavierpellicer.com](https://www.xavierpellicer.com/).
  - Joia: ABC Marist Book (a light, contemporary serif-ish face) [M] — [joia.it](https://joia.it/it).
- **Wide tracking appears on uppercase or display lines only:**
  - Plates h1/h3 letter-spacing 8px at 58–60px (≈0.13em) [M].
  - EMP nav uppercase +0.02em [M].
  - Seven Swans body +0.05em [M].
  - Xavier Pellicer step labels +0.15em uppercase [M].
- **Line-height around 1.6 for body:** EMP 16/25.6, Cookies Cream 16/25.6, Tian 14/22.4, Plates menu 18/30 (1.67) [M] — sites above.
- **Measure (line length):** Plates lead paragraphs are capped at 767px at 24px (~60–65 characters). Joia and Xavier Pellicer use ~690px half-width columns [M].
- **Warm palettes:**
  - Xavier Pellicer: forest green #274135 + cream #F3EDDA + earth #DFD8C4 + gold #C8A45A [M].
  - Tian: #F3F2EF / #EDE9DD / #CDC2A1 [M].
  - Joia: a single herbal green #057953 on white [M].
  - Gauthier: champagne #97866B on black [M].
- **Low-radius, thin-line components:**
  - Plates buttons 1px white, radius 0.
  - Joia ghost button 1px, radius 3px.
  - Tian buttons radius 2px; panels radius 2px with no shadow.
  - EMP inputs 1px at 12% black, radius 0 [M].
  - Exceptions: Xavier Pellicer uses pills, and Cookies Cream uses pills and 88px-radius containers [M].
- **Hand-made marks add warmth:**
  - Joia's hand-drawn green "Joia" script fills the hero [E].
  - Tian's hero is a painted leaf illustration with brush lettering "Es lebe das Leben." [E].
  - Plates shows the real awning façade [E].
- **Slow, quiet motion:**
  - Joia hover = opacity .4; transitions .2s/.6s with a custom ease-out curve cubic-bezier(.51,.19,.1,1) [M].
  - EMP nav fades in over 1.5s [M].
  - Xavier Pellicer nav underline draws in with scaleX [M].
  - Seven Swans .4s colour invert [M].
  - No site used scroll-jacking, parallax libraries (GSAP/Lenis not detected), or page-transition libraries [M, libs check].

### Inferences
- A reusable "expensive" recipe from the measurements:
  - Body 16–18px at 1.5–1.65 line-height.
  - Display 2.5–5× body (40–80px) in a light or regular serif weight, never bold.
  - Uppercase micro-labels at 10–14px with +0.1–0.15em tracking.
  - Section padding 96–192px.
  - Text columns ≤ 700px.
  - Hairline 1px rules at 10–100% of the ink colour.
  - Buttons 44–70px tall, wide horizontal padding (20–84px), radius 0–3px (or a full pill, never mid-radius 8–12px).
- Warmth comes from the palette and imagery; luxury comes from restraint. The best sites never use drop shadows, gradients, icons in nav, or more than one accent colour.
- Ranking (design quality, my judgement from the inventory):
  1. **Joia**: most distinctive, editorially brave, coherent single-font system, custom build.
  2. **Xavier Pellicer**: fullest token system, warm earth palette, numbered menu.
  3. **Eleven Madison Park**: classic restraint, but Squarespace-generic and Resy-coloured CTA.
  4. **Tian**: warm illustration and craft, but dated WordPress panels and 14px body.
  5. **Plates**: elegant single serif, but slider-plugin hero and nav-in-header clutter.
  6. **Cookies Cream**: strong personality, but nightclub energy and Elementor sprawl.
  7. **Seven Swans**: minimal splash, too sparse to carry a story.
  8. **Gauthier Soho**: legacy fixed-width build, dotted borders, red hovers.

### Gaps
- Font licensing and foundry for Nib Pro, Lucian, Myriad and ABC Marist were not verified from foundry pages.
- I did not measure perceived luxury with users. The ranking is a qualitative judgement.

---

## Key Question 3 — Which patterns translate to an immersive 3D heritage web app (full-bleed hero, overlay text, minimal chrome)?

### Takeaway
Five patterns transfer directly to a 3D scene:
1. A transparent fixed micro-header (~50–64px) with the wordmark plus one booking-style action.
2. Full-bleed imagery under overlay text in a single ink colour.
3. A burger that opens a full-screen typographic overlay menu.
4. Numbered, single-column "course" lists, which suit tour stops or hotspots.
5. Opacity-only hover and fade-in motion on a slow custom ease.

### Cited Findings
- **Micro-header over content:**
  - Joia: fixed, 50px, transparent, 12px padding, no border; actions are text links with `backdrop-blur` [M] — [joia.it](https://joia.it/it).
  - Xavier Pellicer: fixed, 64px, transparent; a single mint pill + burger [M] — [xavierpellicer.com](https://www.xavierpellicer.com/).
- **Full-screen overlay navigation:**
  - Joia: white 16px lowercase list, with an outlined 1px / 3px-radius "Prenota" button [M].
  - Xavier Pellicer: Nib Pro 24/32 items, inactive at 70% opacity [M].
- **Full-bleed media with overlay text:**
  - Plates: hero 1858×1174 cover, white 50px serif title, outlined buttons [M].
  - Cookies Cream: 1425×1192 background with white uppercase h1 [M] — [cookiescream.com](https://cookiescream.com/).
  - Xavier Pellicer: one background video; white h1 over dark #121A16 band [M].
- **Numbered or sequenced lists:**
  - Xavier Pellicer: "01…08" courses at 30% opacity with dish names in serif [M] — [xavierpellicer.com/carta](https://www.xavierpellicer.com/carta).
  - Joia: 10 courses with 24px gaps and no rules [M] — [joia.it/it/menu](https://joia.it/it/menu).
- **Season / time label in the chrome:** Joia shows "Inverno 2026-27" centred in the header [M]. This maps naturally to an era/date label in a heritage scene.
- **Colour-band chapters:** Xavier Pellicer alternates full-width colour bands (#121A16 / #274135 / #F3EDDA / #DFD8C4) as chapter changes [M]. These could become scene-chapter UI states.
- **Motion vocabulary:**
  - Opacity hover (Joia .4) and fade-in on enter (Joia 21 `.fade-in` elements; EMP 1.5s fades) [M].
  - One custom ease, cubic-bezier(.51,.19,.1,1) [M].
  - No heavy scroll libraries detected on any site [M].

### Inferences
- For a 3D Vietnamese heritage app, borrow these:
  - Joia's single-ink overlay text, with one colour drawn from the scene, such as lacquer red or lotus green, and 16–18px text.
  - Xavier Pellicer's 48px pill CTA, or Plates/Joia's 1px outline, for "Enter" and "Explore".
  - A full-screen overlay menu instead of persistent panels.
  - Numbered stop lists ("01 Cổng tam quan…") styled like tasting-menu courses.
  - Slow opacity/blur transitions (.2–.6s, custom ease-out) that do not fight the WebGL camera motion.
- Avoid the weaker patterns seen here:
  - Sliders with arrows (Plates/Gauthier).
  - Big-radius containers (Cookies Cream 88px).
  - On-load promo lightboxes (Cookies Cream, Xavier Pellicer).
  - Press-logo rows (Seven Swans, Gauthier). They read as small-business on top of an immersive scene.
- Backdrop blur behind text links (Joia's `backdrop-blur-xl` header actions) keeps UI legible over a moving 3D canvas without opaque bars.

### Gaps
- None of these sites uses WebGL/3D, so the transfer to a 3D app is my inference, not something observed.
- I did not record scroll-triggered timing beyond class counts and CSS transitions, and did not capture videos/GIFs of motion.
