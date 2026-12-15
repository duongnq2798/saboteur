# Vietnamese fine-dining vegetarian restaurant sites and Vietnamese luxury hospitality sites: visual design and component inventory

Method (applies to every "measured" value below): on 2026-12-15 each page was loaded in a real browser at a 1440x900 viewport and the browser's computed styles were read with JavaScript (`getComputedStyle`, `document.fonts`). `document.fonts` shows which font families and weights actually loaded. Raw HTML and linked CSS were also pulled with curl and grepped for `@font-face`, Google Fonts / Typekit links, hex values and Elementor global tokens. Labels used throughout:
- **[M]** = measured from computed CSS or the loaded stylesheet.
- **[CSS]** = the value appears in a stylesheet, but I did not confirm where it is used.
- **[est.]** = my visual estimate from a screenshot.
No cookie banners were accepted, no forms were submitted, nothing was logged into, and no files were downloaded.

Hover states are recorded only where a site's own stylesheet exposed a `:hover` rule. Many sites keep these in cross-origin CSS, which the browser cannot read. Where no rule was found, the table says "not captured".

---

## Which Vietnamese vegetarian fine-dining restaurants have the strongest websites?

### Takeaway
Of the restaurants checked, **Ưu Đàm Chay (Hà Nội)** has the strongest and most "classic Vietnamese yet luxurious" site by a wide margin. It is a custom WordPress + Tailwind theme with one Vietnamese-capable serif (Gowun Batang), lacquer-red, rice-paper and dark-wood panels, ink-painted lotus, and gold-gradient accents. Next come **Du Yên (Sài Gòn, Michelin Selected 2024)**, with watercolour lotus and Baskerville, and **Hum Dining (Sài Gòn)**, with a warm cream ground and heritage-villa photography. **Chay Garden** is a promotional e-commerce template and the weakest. I could not find or reach official sites for Tuệ Viên, Mây Lang Thang, Sen Tây Hồ, Sadhu or Cồ Đàm.

### Cited Findings

#### Michelin / status context
- Ưu Đàm Chay (55 Nguyễn Du, Hoàn Kiếm) was named among 5 new Hanoi Bib Gourmand picks in June 2025. VnExpress calls it "the first vegetarian restaurant in Hanoi to be listed in the Michelin Guide". It is part of a chain with Cồ Đàm and Sadhu, has northern Vietnamese architecture, and prices start around VND 500,000 per person. — [VnExpress](https://e.vnexpress.net/photo/food-recipes/michelin-guide-names-5-new-hanoi-bib-gourmand-eateries-4896461.html)
- Address conflict: one source gives Ưu Đàm as 67 Lý Thường Kiệt, while Vietnam Airlines and VnExpress give 55 Nguyễn Du. — [VinWonders](https://vinwonders.com/vi/wonderpedia/news/quan-chay-ha-noi/); [VnExpress](https://e.vnexpress.net/photo/food-recipes/michelin-guide-names-5-new-hanoi-bib-gourmand-eateries-4896461.html)
- Du Yên (26B Đường số 10, Thảo Điền) was Michelin Selected in the 2024 guide and was described as the only Michelin-selected vegetarian restaurant in HCMC at that time. Michelin called its space "rustic yet elegant". — [VnExpress](https://e.vnexpress.net/photo/food-recipes/du-yen-a-michelin-experience-redefining-vegetarian-dining-in-vietnam-4801718.html)
- Michelin's older content lists Chay Garden and Hum Garden as Bib Gourmand picks in the 2023 HCMC edition, and Vị Quê Kitchen as Bib 2024. I did not verify their 2025 status. — [Michelin Guide, 5 vegetarian menus HCMC](https://guide.michelin.com/kr/en/article/dining-out/5-vegetarian-menus-michelin-ho-chi-minh-city); [Michelin Vị Quê](https://guide.michelin.com/vn/en/article/dining-out/behind-the-bib-vi-que-kitchen)
- Domains: `humvegetarian.vn` redirects to **hum-dining.vn**, and an older Squarespace site exists at hum-vegetarian-dn2h.squarespace.com. `chaygarden.com` redirects to chaygarden.vn. The following did not resolve: uudamchay.com, sadhu.vn, codam.vn, maylangthang.vn, tueviencuisine.com. sentayho.com.vn returned 404. — measured with curl on 2026-12-15 ([hum-dining.vn](https://hum-dining.vn/), [chaygarden.vn](https://chaygarden.vn/))

---

#### 1. Ưu Đàm Chay — https://uudamchay.vn/ (splash), /home/, /our-menu/

**Platform:** WordPress (generator "WordPress 7.2") with a custom theme `uu-dam-chay` that uses Tailwind utility classes (`hidden sm:block`, `!text-primary`, `fixed -right-[57px]`). Swiper drives the home slider. [M] — [uudamchay.vn](https://uudamchay.vn/home/)

**Typefaces**
- One family for everything: **Gowun Batang** 400 and 700, loaded from Google Fonts (`css2?family=Gowun+Batang:wght@400;700`). `document.fonts` shows only Gowun Batang 400/700 loaded. Display and text use the **same face**, separated only by size. [M] — [uudamchay.vn](https://uudamchay.vn/)
- The Google Fonts CSS for Gowun Batang includes `latin`, `latin-ext` and `vietnamese` subsets, so the diacritics come from the font itself, not a fallback. [M] — [Google Fonts CSS](https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap)

**Colour [M unless noted]**
- Text on dark: **#d7c3ad** / #d7c4ad (warm parchment beige). Body colour is `rgb(215,195,173)`.
- Gold accent gradient (text-fill on link hover and on headings): `linear-gradient(253deg, #bea055 0%, #eed385 22%, #bea055 100%)`. #bea055 is the most frequent hex in the CSS (26 occurrences).
- Navigation drawer background: **#475f38** (moss / lotus-leaf green).
- **#70232b** (oxblood) appears in the CSS [CSS]. Visually it matches the lacquer-red panel of the home slider [est.].
- The menu page background is near-black [est. ~#0f0d0b]. I did not measure the exact value.
- `#4169e1` (royal blue) is the theme's default link colour and leaks onto some anchors in computed style. It is a bug, not part of the palette. [M]
— [uudamchay.vn/home](https://uudamchay.vn/home/), [our-menu](https://uudamchay.vn/our-menu/)

**Layout**
- The splash at `/` is a full-bleed photo of the dining room: oxblood plaster arches in a receding enfilade, terracotta floor tiles, dark wood chairs, green tablecloths and a brass chandelier. A small bordered "Enter Ưu Đàm" label sits at the bottom centre. [est. from screenshot] — [uudamchay.vn](https://uudamchay.vn/)
- The home page is a horizontal **3-panel full-height slider**, one viewport high (document height 900px), with arrow controls at the edges. Each panel is a textured image with a centred label at the bottom ("Our Story", "Our Menu", "Our Services", "Contact Us"):
  - Panel 1: lacquer red with a carved and gilded wooden relief panel.
  - Panel 2: rice-paper beige with an ink-wash lotus and seed pods.
  - Panel 3: brown plaster with an arched niche.
  [M for the structure and background images `Our-Story-1.webp`, `Our-Menu-1.webp`, `Our-Service.webp`, `Contact-Us.webp`; est. for the material reading]
- Header: 79px high, transparent, logo top-left, then the hotline, a gold booking button, the EN/VI switch, search, and a hamburger. The hamburger opens a 500px drawer from the right on #475f38 (`transition: right .3s`). Footer strip: social icons on the left, "© Ưu Đàm Copyright 2026" on the right. [M]
- Menu page: the "Menu" title (40px) sits on the left, with category tabs on the right of the same row (Starter / Salad / Rolls / Main Dishes / Hot Pot / Desert, 30px). Below that is a **4-column dish grid**. Each column stacks title → price → description, with the photograph *below* the text. [M + screenshot]

**Imagery:** Low-key, dark-background food photography with directional warm light. Visible props include ceramic bowls with gold rims, banana and lotus leaves, a coconut-shell or bamboo vessel, and herb garnishes. Interiors show plaster arches, terracotta, carved wood, gilt and ink painting. [est. from screenshots] — [our-menu](https://uudamchay.vn/our-menu/)

**Ornament:** Ink-wash lotus on paper texture, a carved gilded wood relief, an arched-niche motif, and gold gradient text. A gold-texture image (`bg-booking.webp`) is the booking button background. No cloud or seal motifs were seen. [M/est.]

**Motion:** Swiper horizontal slider. Menu-link hover reveals `::before` / `::after` lines that slide in from the left and right (`left:0` / `right:0`, opacity → 1). Links hover to a gold gradient text fill. Transitions run 0.3s `cubic-bezier(0.4,0,0.2,1)`. No scroll-reveal library was detected. [M]

**Bilingual:** Polylang-style separate URLs (`/vi/trang-chu/` vs English `/home/`). The `<html lang>` is `en-US` on the English home. The header label "ĐẶT BÀN" stays Vietnamese even on the English page, and dish descriptions in English keep Vietnamese words with diacritics ("sâm đất", "Sóc Trăng"). [M]

**Component specs — Ưu Đàm**

| Component | Spec | Source |
|---|---|---|
| Primary button "ĐẶT BÀN" (fixed booking tab) | 150×50px. Padding 19/12/8/12px. Gowun Batang 17px, line-height 19.55px, uppercase, weight 400 on home / 700 on menu page, letter-spacing normal. Background is the gold texture image `bg-booking.webp`, radius 0, no border. Transition 0.3s cubic-bezier(0.4,0,0.2,1). Positioned fixed and partly off-canvas (`-right-[57px]`). | [M] |
| Secondary / ghost | No true ghost button. The panel labels act as CTAs: 40px/46px w400 #d7c4ad, horizontal padding 35px, transition 0.3s, hover adds sliding hairlines. Splash "Enter Ưu Đàm" is a thin-bordered label. | [M] / [est.] for the splash |
| Text links | Hover turns to gold gradient text (`background-clip:text`). The default theme underline shows on the logo link. Underline offset not set. | [M] |
| Nav items | Drawer items use Gowun Batang 16px body. Panel-nav items 40px. Header hotline 16px #d7c4ad. Gap between header items ≈40px (positions 861–1017, 1057–1207). | [M] |
| Menu item | Title 18.72px/21.53px w400 · price 16px/18.4px · description **11px/16px** · all #d7c3ad. 4 columns, each about 312px wide at 1440 viewport, photo below the text. | [M] |
| Cards / panels | Full-height image panels with no radius, no border and no shadow. | [M] |
| Dividers | None as elements. Lines exist only as hover pseudo-elements. | [M] |
| Form inputs | None on the home or menu page. Booking goes out to a Zalo link. | [M] |
| Type scale | Section title 40px/46px (Menu 40/40) · category 30/30 · dish title 18.72/21.5 · body 16/18.4 (line-height 1.15) · caption 11/16. h1–h3 are not used semantically on the home page; the menu uses h3 for dish titles. | [M] |

---

#### 2. Du Yên — https://duyenvegetarian.com/

**Platform:** WordPress 6.9.4 with Elementor 4.0.2. Swiper and a custom `duyen-hp-slider` hero. [M] — [duyenvegetarian.com](https://duyenvegetarian.com/)

**Typefaces**
- Display: **SFU Baskerville** (self-hosted `SFUBaskervilleBookRegular.woff2`, family names `SFUBaskervilleBookRegular` / `SFU BaskervilleBook`). In the screenshot the 64px headline renders italic-looking. "SFU" is a family of Vietnamese-localised fonts; I did not verify the origin or licence.
- Text: **Montserrat** 400/700, from Google Fonts with `subset=vietnamese`.
- The Elementor kit also declares Roboto / Roboto Slab (and Google links request all weights), but `document.fonts` shows only SFU Baskerville 400 and Montserrat 400/700 actually loaded. The display and text faces are different.
[M] — [duyenvegetarian.com](https://duyenvegetarian.com/)

**Colour [M]**
- Brand brown **#5b2b0e** for headings, tagline and button border.
- Muted teal **#6b9c9c** for the active nav pill and booking.
- Sage section tint `rgba(194,213,184,0.34)` (= #c2d5b8 at 34%).
- Body background #ffffff, body text #000000 (pure black).
- The hero ground is an olive-khaki gradient [est. ~#8a8463 → #d9d6c8].

**Layout**
- Header is a split nav with the logo in the centre: two items on the left, two on the right, then a teal "Đặt bàn" button and a VI dropdown. [M positions + screenshot]
- The hero is a full-width illustrated slider: watercolour lotus leaves and seed pods, a hand-lettered script image "Thuần vị thanh yên", and fine wavy water lines along the lower edge. [est.]
- Next comes a photo pair of garden-terrace dining with rounded image corners. Then "Đôi nét về Du Yên" in 64px Baskerville, centred over a centred ~700px column of Montserrat 14–16px copy. [screenshot + M]

**Imagery:** Lush garden courtyard with potted plants, rattan chairs, wood tables and natural daylight. The illustration layer is watercolour lotus. [est.]

**Ornament:** Watercolour lotus, a script calligraphy wordmark, wave line pattern, and a short 71×2px white rule inside hero slides. [M for the rule]

**Motion:** Swiper hero. Slider arrows are 48px white circles with `box-shadow 0 4px 18px rgba(0,0,0,.18)` and `transition: transform .2s, box-shadow .2s`. Nav transitions 0.4s. [M]

**Bilingual:** `lang="vi"`, with a VI/EN dropdown in the header. Content defaults to Vietnamese. [M]

**Component specs — Du Yên**

| Component | Spec | Source |
|---|---|---|
| Primary button (nav "Đặt bàn" / active pill) | 145×52px. Padding 16/32px. Montserrat 16px/20px w400, white text on **#6b9c9c**, radius 0, transition 0.4s. | [M] |
| Secondary / outline (e.g. Facebook link button) | 215×43px. 1px solid **#5b2b0e** border, **radius 10px**, transparent fill. Montserrat 20px/20px w400, black text. Padding 10/45/11/6 (icon on the right). Transition 0.3s. | [M] |
| Hover | Elementor nav hover rule exists, but its colour was not captured. Theme default `button:hover {background:#cc3366}` exists in the CSS but appears unused on visible CTAs. | [CSS] |
| Text links | Montserrat 16px, black. Underline not set. | [M] |
| Nav items | Montserrat 16px/20px w400 black. Padding 8px vertical (active pill 16/32). Items laid out at x=305–450, 510–593, (logo), 833–908, 968–1062, giving gaps of ≈60px. | [M] |
| Menu item | Not measured (the menu lives on a sub-page). | — |
| Cards | Image tiles with rounded corners [est. ~12–16px]. No shadow observed. | [est.] |
| Dividers | 71×2px solid white bar in hero slides. | [M] |
| Slider control | 48×48 circle, white, shadow 0 4px 18px rgba(0,0,0,.18). | [M] |
| Type scale | H1-like "Đôi nét về Du Yên" SFU Baskerville 64px/91px · hero slide title 48px · H3 Montserrat 24px/33.6px w700 #5b2b0e · body 16/24 · small 14/21 · caption 13px. | [M] |

---

#### 3. Hum Dining (formerly Hum Vegetarian), Sài Gòn — https://hum-dining.vn/

**Platform:** WordPress 7.2 with Elementor 4.4.2, Swiper and Polylang. [M] — [hum-dining.vn](https://hum-dining.vn/)

**Typefaces**
- One family: **Candara** (Microsoft humanist sans), self-hosted as `Candara.woff2`, `Candarab`, `Candarai`, `Candaraz` (regular, bold, italic, bold italic). `document.fonts` shows Candara normal, bold and italic loaded.
- Display and text use the **same face**. The fallback stack is `system-ui, -apple-system, Segoe UI, Roboto…`.
- Licence for web-embedding Candara: not verified.
[M]

**Elementor global type tokens [M]**
- Display: 50px desktop / 60px variant, weight 700, line-height 1.2em.
- 36/26px w700 lh 1.2.
- 30/22px w700.
- 32px w400 with **letter-spacing 2px**.
- 23px w400, letter-spacing 2px.
- Label 15px w600, letter-spacing 2px, lh 1.5.
- Body 14–16px lh 1.3–1.5.
— [hum-dining.vn](https://hum-dining.vn/)

**Colour [M]**
- Page ground **#fef5ea** (warm cream, the most frequent hex: 34–36 occurrences).
- Body text `rgba(26,26,26,0.9)`, paragraph text #3f3f3f.
- Primary CTA **#5f933a** (leaf green). Social icon discs #75d430 (bright green).
- Divider #a9a9a9.
- Wordmark red #e22127 / #e40f1b [CSS]. The logo "…hum" is red script [est.].
- Also in the CSS: #faead1, #ebdecf [CSS].

**Layout**
- Hero: full-bleed photo carousel of a heritage-building dining room (tall arched windows, wood tables, rattan, ferns), with a 30px bold cream headline on the left: "Một điểm dừng chân mới giữa lòng di sản Sài Gòn". The header is transparent over the photo.
- Content width is `min(100%, 1140px)` (Elementor `--content-width`). Sections have 0 vertical padding at the container level; spacing comes from inner widgets.
- The page uses Elementor entrance animations, so content stays invisible until scrolled into view.
[M + screenshot]

**Imagery:** Warm daylight interiors, terracotta and brick, arched windows, potted plants, wood furniture and greenery in the foreground. [est.]

**Motion:** Elementor `fadeIn` / `fadeInUp` entrance animations with a 300ms delay, a Swiper hero, and 0.3s button / 0.4s nav transitions. [M]

**Bilingual:** `lang="vi"` with a Polylang switcher (UK flag). The Vietnamese homepage carries English guest testimonials ("If I could give 10 stars…"). [M]

**Component specs — Hum**

| Component | Spec | Source |
|---|---|---|
| Primary button "Đặt bàn" (floating, bottom-right) | 195×48px, **pill radius 50px**, bg **#5f933a**, text #fef5ea. Candara 20px/24px w700, letter-spacing 0.3px. Padding 13/10/11/10. Transition 0.3s. | [M] |
| Secondary / text CTA "Khám phá tất cả không gian" | Transparent background, no border, 18px/21.6px w700 cream, letter-spacing 0.3px, transition 0.3s. | [M] |
| Hover | `.elementor-button:hover {color:#fff}` (Elementor default). No custom hover colour captured. | [M] |
| Nav items | Candara 20px/24px w700 #fef5ea over the hero. Padding 13/14px (so ≈28px between labels; items sit edge-to-edge at x=642–750–894–1019–1166). Transition 0.4s. | [M] |
| Text links | Footer links Candara 16px/20.8px, white, letter-spacing 0.3px, no underline. | [M] |
| Testimonial / list item | Paragraph 18px/21.6px #3f3f3f, letter-spacing 0.3px. Attribution 18px w400. | [M] |
| Divider | 250×1px solid #a9a9a9. | [M] |
| Social icon | 24px circle, bg #75d430, glyph 15px. | [M] |
| Container | Content width min(100%,1140px). Widget gap 40px observed. | [M] |
| Type scale (rendered) | Hero heading 30/36 w700 · section heading 20/24 w700 · sub-heading 18/21.6 w700 · body 16/24 · small 14/18.2 (letter-spacing 0.3px). | [M] |

---

#### 4. Chay Garden, Sài Gòn — https://chaygarden.vn/ (curl returned 403; the page loaded in the browser)

- Platform: WordPress with the XStore (8theme) WooCommerce theme and Elementor. A promotional pop-up covers the home page on load ("8 năm Vườn Xanh" campaign artwork). [M + screenshot] — [chaygarden.vn](https://chaygarden.vn/)
- Fonts loaded: Roboto 400–700 (main UI), Nunito 400 (descriptions), **Dancing Script** 400 (script accent), Lato, Jost (copyright). That is five families, with no single display serif. [M]
- Colour: deep teal-green **#0a433d** (button and footer), forest **#116e38**, sage **#6ba381** (hours / accents), petrol **#0a3541**, greys #7a7a7a and #222. [M]
- Primary button: pill radius 50px, bg #0a433d, white Roboto 16px, padding 12/24, transition 0.3s (it is the mini-cart "0 ₫" button). Nav: Roboto 16px w500 **uppercase**, line-height 18px, transition 0.2s linear. Branch titles Roboto 24px w700 #222. Descriptions Nunito 18px #7a7a7a ("Không gian Đông Dương hoài cổ…"). [M]
- Imagery behind the pop-up: dark wood, rattan textures and greenery [est.].
- Weakest of the four: it reads like an e-commerce template, with a pop-up first, mixed typefaces and a chat bubble.

### Inferences
- What sets the strongest site (Ưu Đàm) apart is art direction, not interaction. It has one serif with a Vietnamese subset, three or four natural materials photographed as full-bleed textures (lacquer, rice paper with ink lotus, plaster, carved wood), a single metallic accent (gold gradient), and very little UI chrome.
- All three better sites keep the booking action persistent and fixed: a floating pill or an edge tab.
- Weaknesses to avoid when copying:
  - Ưu Đàm: 11px menu descriptions in beige on near-black, line-height 1.15, and a `lang="en-US"` root on the main page.
  - Hum: a system humanist sans (Candara) that reads casual rather than luxurious, and a bright #75d430 green.
  - Du Yên: pure #000 body text in Montserrat next to an elegant Baskerville. The mix of the two weakens the mood.

### Gaps
- Tuệ Viên, Mây Lang Thang, Sen Tây Hồ, Sadhu, Cồ Đàm, Bếp Chay and high-end chay in Huế or Đà Nẵng: I found no reachable official site. Guessed domains failed, and none appeared in search. Their Facebook or Instagram brand imagery was not reviewed.
- I found no evidence of a Hum branch in Hà Nội. Only Sài Gòn locations appear.
- The 2025 Michelin status of Du Yên, Chay Garden and Hum is unverified. The guide.michelin.com restaurant page for Ưu Đàm did not return parseable content to curl.
- Not captured: Ưu Đàm menu-page exact background hex, Du Yên menu-page item specs, and hover colours stored in cross-origin CSS.
- No design-agency case studies (Behance or agency portfolios) were found or checked for these restaurants.

---

## Which Vietnamese luxury hospitality sites best express a "humble, warm, classic Vietnamese but luxurious" mood, and what are their specs?

### Takeaway
At the component level, **Azerai** has the most refined and restrained system: Domaine Display serif plus Beausite Fit Light sans, wide uppercase tracking, beige #ece5dd bands and 1px ghost buttons. **Hôtel des Arts Saigon (MGallery)** is the most "Indochine": The Seasons serif, Cera Pro, a dusty-rose #a36159 accent and generous line-heights. **Capella Hanoi** uses Goudy with Calibre on a slate #242f3a. **Hanoia** (lacquer brand) has strong product imagery but a generic Magento shop UI. **Zannier Bãi San Hô** uses Minion Pro Display with Gill Sans on warm grey-browns, but its components could not be measured. Six Senses Ninh Vân Bay returned "Access Denied" to automated fetch, and Amanoi and The Reverie were not inspected.

### Cited Findings

#### 5. Azerai — https://azerai.com/ (group site; Azerai La Residence Huế, Cần Thơ, Kê Gà Bay)

- Platform: WordPress with GeneratePress / GenerateBlocks (`gb-button`, `gb-headline`) and Gravity Forms. [M] — [azerai.com](https://azerai.com/)
- Typefaces loaded (`document.fonts`):
  - **DomaineDisp-Regular**: Klim Type Foundry's Domaine Display, a serif.
  - **BeausiteFit-Light**: Fatype's Beausite Fit, a light sans.
  - Both are self-hosted custom faces.
  - The sans carries the uppercase tracked labels and headings. The serif carries body copy and captions, which reverses the usual roles. [M]
- Colour: ink #111111, grey copy **#8b8b8b**, sand band **#ece5dd**, input fill **#f3eeea**, white. [M]
- Layout:
  - Full-bleed drone photography hero with the property name large at the bottom-left over the image ("AZERAI KE GA BAY").
  - Header: centred tracked "AZERAI" logotype, hamburger on the left, and "Book Your Stay" with an icon on the right. Header height 69px.
  - Below the hero: a two-column text and image split. The centred heading "THE DESTINATION IS JUST THE BEGINNING" sits above a short centred hairline, then a short grey paragraph. A full-width beige band holds "OUR DESTINATIONS".
  [M + screenshot]
- Imagery: architecture and landscape at golden hour (white colonial villa, lawns, pool, palms), with a calm and airy grade. [est.]
- Bilingual: English only (`lang="en-US"`). [M]

| Component | Spec | Source |
|---|---|---|
| Primary ghost "EXPLORE" | 155×56px. **1px solid white** border, transparent fill, radius 0. Padding **15/30px**. Beausite Fit Light 16px/24px, **letter-spacing 3.2px (0.2em)**, uppercase. Transition `color .1s, background-color .1s ease-in-out`. | [M] |
| Secondary / form button "Join" | 73×38px, bg #ece5dd, text #111, 1px border. Padding 6/20. Domaine Display 16px. Same 0.1s transition. | [M] |
| Text links | "EXPLORE" text links Beausite 15px/22.5px, letter-spacing 3px, uppercase #111. "All Awards" Domaine 16px #111, no underline. | [M] |
| Nav | Hamburger slide-out. Destination list items Domaine 14px/21px white. Header CTA "Book Your Stay" Domaine 16/20 white. | [M] |
| Dividers | Short centred hairline under the section heading [est. ~60–80px × 1px, grey]. | [est.] |
| Input | 365×39px, bg #f3eeea, padding 8px, no visible border, Domaine 15px/22.5px #111. | [M] |
| Type scale | H1 Beausite Light 32px/38.4px, **letter-spacing 6.4px (0.2em)**, uppercase #111 · property title 24px/28.8px, **letter-spacing 8.4px (0.35em)** uppercase · eyebrow 16px/24px letter-spacing 1.6–5.6px uppercase · body Domaine 16px/24px #8b8b8b · lead Beausite 18px/27px #8b8b8b · caption Domaine 14px/21px. | [M] |

#### 6. Hôtel des Arts Saigon – MGallery — https://www.hoteldesartssaigon.com/

- Typefaces loaded: **the-seasons** 300 / 300 italic / 400 / 700 (display serif), **Cera Pro** 300 / 400 / 500 / 700 (text and UI sans), **Futura** (outlet names) and **Mercury** (serif, usage not located). The display and text faces differ. [M] — [hoteldesartssaigon.com](https://www.hoteldesartssaigon.com/)
- Colour: ink **#0a1317**, dusty rose / terracotta **#a36159** (filled CTA, outlet names, "BOOK NOW"), hairline #cfcfcf, input border #d8d8d8, white. [M]
- Layout: full-bleed lobby hero with a centred serif title "HÔTEL DES ARTS SAIGON – MGALLERY", top nav, and a booking bar docked at the bottom of the hero (dates on the left, rose "BOOK NOW" on the right). [M + screenshot]
- Imagery: Indochine-colonial interiors, with mustard velvet armchairs, a red circular banquette, dark wood panelling, lacquer-toned surfaces, warm tungsten light and art on the walls. [est.]
- Bilingual: English default with a language switcher ("English" dropdown). [M]

| Component | Spec | Source |
|---|---|---|
| Primary filled (Subscribe) | 155×50px, bg **#a36159**, 1px #a36159 border, white text, radius 0. Cera Pro 18px w300 uppercase, line-height 50px. Padding 0/30. Transition **0.5s ease-in-out**. | [M] |
| Secondary ghost "BECOME MEMBER" | 200×50px, **1px white** border, transparent. Cera Pro 16px w500, letter-spacing 0.8px, uppercase. Padding 0/20. Transition 0.3s. | [M] |
| Text button "READ MORE" / "SEE THE MAP" | Cera Pro 16px w400–500, letter-spacing 0.8px, uppercase, **underline**, height 50px. Transition 0.5s / 0.3s. | [M] |
| Nav | Cera Pro 20px/50px w300 capitalize #0a1317 (menu overlay). The top bar uses Arial 16px for the logo text and language switch, with `transition: color .4s ease-in-out`. | [M] |
| Divider | **50×1px** short rule, #cfcfcf. | [M] |
| Input | 171×50px, 1px #d8d8d8 border, white. Cera Pro 14px w300 uppercase placeholder. | [M] |
| Type scale | Section title the-seasons 28px/33.6px w300, letter-spacing 1.4px (0.05em), uppercase · decorative "The" 42px w700 · outlet names Futura 18px/36px w300 #a36159 · body Cera Pro 15px/**30px** w300 (line-height 2.0) and 18px/30px · heading Cera Pro 18px/36px w700. | [M] |

#### 7. Capella Hanoi — https://capellahotels.com/en/capella-hanoi

- Typefaces loaded: **Goudy Light** 300 and **Goudy Regular** 400 (serif display and body), **Calibre** 300/400/500 (Klim sans, UI). Display and text faces differ. [M] — [capellahotels.com/en/capella-hanoi](https://capellahotels.com/en/capella-hanoi)
- Colour: slate navy **#242f3a** (primary text and buttons), body #212322, greys #999999, #919191 and #4c4a4b, light #dcdcdc. [M]
- Imagery: ornate, theatrical 1920s-style interior in the hero (deep green walls, fringed lamps, gilt frames, patterned upholstery). The tone is dramatic rather than humble. [est.]

| Component | Spec | Source |
|---|---|---|
| Hollow button "MODIFY MY RESERVATION" | 1px solid #242f3a, transparent. Calibre 12px, letter-spacing 0.48px, uppercase. Padding 8/10/6/10. Transition 0.3s cubic-bezier(0.25,0.46,0.45,0.94). | [M] |
| Line button / text link "CULTURE" | Calibre 14px/16.8px, letter-spacing 0.8px, uppercase #242f3a. Line-style link (class `line-button`). Same easing. | [M] |
| Nav | Calibre 14px, letter-spacing 0.8–1px, uppercase #242f3a. Destination list items Goudy Regular 18px with padding 7/10. | [M] |
| Select / input | Calibre 14px uppercase, padding 12/30/6/0, underline-style (no box). | [M] |
| Type scale | Hotel title Goudy Light 50px/50px, letter-spacing 2.5px (0.05em), uppercase · award heads Goudy Light 24px uppercase · body Goudy Regular 20px/24px #212322 · secondary Calibre 17px/20.4px #919191 · labels Calibre 12px, letter-spacing 0.64px, uppercase. | [M] |

#### 8. Hanoia (Vietnamese lacquer brand) — https://hanoia.com/

- Platform: Magento with the Athlete2 theme. `lang="vi"`, with VN/EN switching in the header. [M] — [hanoia.com](https://hanoia.com/)
- Typeface: **Gotham** 300/400/500/700 for everything. No serif. [M]
- Colour: black and white UI, a sale red #e21818, grey labels #828282, input border #dddddd. [M]
- Imagery: hand-painted lacquer vases with figurative motifs and gold leaf on brass stands, warm taupe backdrop, a paper lamp and white blossoms. The product photography is strong, but the hero banner is an "End of Season Sale" promotion. [est.]

| Component | Spec | Source |
|---|---|---|
| Primary button "Khám Phá" / "Thủ công" | 135×46px, bg #000, white text. Gotham 16px/22px w500–700. Padding 10/30 (or 0/27), radius 0. | [M] |
| Secondary (header "ĐĂNG NHẬP") | Outlined box. Gotham 14px/48px w500 uppercase. | [M] / [est.] for border |
| Nav | Gotham 14px/20px w400 uppercase. Padding 8/10, items edge-to-edge. Transition 0.6s ease-in-out. | [M] |
| Input | 475×46px, 1px #dddddd, padding-left 16px, Gotham 14px. | [M] |
| Type scale | Hero overlay 38px/41.8px w500 uppercase white · section 36px/39.6px w500 capitalize · body 14px/22.4px · footer label 12px uppercase #828282. | [M] |

#### 9. Zannier Bãi San Hô (Phú Yên) — https://www.zannierhotels.com/hotels/bai-san-ho/

- Fonts from CSS: **minion-pro-display** and minion-pro / minion-pro-caption via Adobe Fonts (Typekit kit `yke4dbf`, which contains minion-pro 400/700 roman and italic and minion-pro-caption 400–700), plus **Gill Sans** for the sans. [CSS] — [Zannier page](https://www.zannierhotels.com/hotels/bai-san-ho/), [Typekit CSS](https://use.typekit.net/yke4dbf.css)
- Most frequent hex values in the CSS: **#4d4941** (warm grey-brown, 37 occurrences), **#ccc9c2** (stone, 22), #f7f6f2 (off-white), #1a1305 (near-black brown), #fffefc. Their roles were not verified. [CSS]
- The page did not paint in the automated browser, so no component values were measured.

### Inferences
- The hotel sites share a "quiet luxury" grammar:
  - Uppercase sans labels tracked 0.05–0.35em.
  - A classical serif (Domaine, The Seasons, Goudy, Minion) for display.
  - 1px hairline ghost buttons with radius 0 and 50–56px height.
  - Short centred rules of 50–80px.
  - Off-white or sand grounds (#ece5dd, #f3eeea, #f7f6f2) instead of pure white.
- Restaurants, by contrast, use pills and rounded radii (Hum 50px, Chay Garden 50px, Du Yên 10px).
- The hotels' "Vietnamese-ness" comes almost entirely from photography: Indochine interiors, lacquer, rattan and tile. Typography and components are international.

### Gaps
- Six Senses Ninh Vân Bay returned "Access Denied" to curl. Amanoi and The Reverie Saigon were not inspected, for time. Zannier components were not measured.
- Hover colours for Azerai, Capella and Hôtel des Arts buttons were not captured (cross-origin CSS).
- Whether Domaine Display, Goudy and The Seasons contain full Vietnamese glyph coverage was not verified. Azerai and Capella pages are English-only, so they never exercise Vietnamese diacritics.

---

## What fonts render Vietnamese diacritics elegantly on these sites?

### Takeaway
Only two fonts were confirmed to carry Vietnamese natively and to be the faces the sites actually show: **Gowun Batang** (Ưu Đàm, Google Fonts subset `vietnamese` confirmed) and **Montserrat** (Du Yên, requested with `subset=vietnamese`). SFU Baskerville (Du Yên) is a Vietnamese-localised Baskerville used for display, but its source and licence are unverified. Candara (Hum) and Gotham (Hanoia) render Vietnamese pages, but I did not verify whether each glyph comes from the font or from a fallback.

### Cited Findings
- **Gowun Batang** 400/700: the Google Fonts CSS includes `/* vietnamese */` alongside latin and latin-ext. Ưu Đàm uses it for every string, including "Ưu Đàm", "ĐẶT BÀN", "Giờ mở cửa" and "sâm đất". — [Google Fonts CSS](https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap); [uudamchay.vn](https://uudamchay.vn/our-menu/)
- **Montserrat** is requested with `&subset=vietnamese`. Du Yên's body copy ("Du Yên là một nhà hàng chay…") renders in it. — [duyenvegetarian.com](https://duyenvegetarian.com/)
- **SFU Baskerville** (`SFUBaskervilleBookRegular.woff2`, self-hosted) sets "Đôi nét về Du Yên" at 64px/91px and "Cơm chiên nấm Truffle" at 48px. — [duyenvegetarian.com](https://duyenvegetarian.com/)
- **Candara**, self-hosted in four styles, sets all Vietnamese text at Hum ("Một điểm dừng chân mới giữa lòng di sản Sài Gòn"). — [hum-dining.vn](https://hum-dining.vn/)
- **Gotham** sets uppercase Vietnamese navigation at Hanoia ("TRANG TRÍ NHÀ", "HỖ TRỢ KHÁCH HÀNG", "TINH HOA CỦA"). — [hanoia.com](https://hanoia.com/)
- **Roboto, Nunito and Dancing Script** set Vietnamese at Chay Garden ("MỞ LỐI VƯỜN CHAY", "Không gian Đông Dương hoài cổ"). — [chaygarden.vn](https://chaygarden.vn/)
- Line-height handling measured on the Vietnamese pages:
  - Ưu Đàm body 1.15 (16/18.4) and dish titles 1.15. Tight, which risks stacked marks (Ể, Ộ, Ữ) touching the line above.
  - Du Yên display 64/91 (1.42) and body 1.5.
  - Hum body 1.5, but headings 1.2 and testimonial paragraphs 1.2 (18/21.6).
  - Hôtel des Arts body 2.0 (15/30), the most generous.
  [M]
- Several sites run Vietnamese copy in uppercase with tracking: Chay Garden nav uppercase 16px w500; Hanoia uppercase 14px; Ưu Đàm "ĐẶT BÀN" uppercase 17px. In uppercase, Vietnamese stacks the tone mark above the circumflex or breve ("Ấ", "Ặ"), which raises cap height. [M for the usage]

### Inferences
- For a "humble but luxurious" Vietnamese site, the safest proven pattern is the Ưu Đàm one: a serif with a true `vietnamese` subset used at modest sizes, with no fake bold and no synthetic italics.
- Raise line-height to at least 1.4 for body and at least 1.2 for display, compared with Ưu Đàm's 1.15.
- Avoid script faces such as Dancing Script for Vietnamese. Chay Garden uses one, and script tone marks collide.
- Pairing a Vietnamese-capable serif display with a humanist sans text face mirrors the hotel pattern (Domaine + Beausite, The Seasons + Cera Pro, Goudy + Calibre) and is the most common luxury pairing observed.

### Gaps
- Per-glyph coverage tests were not run. `document.fonts.check()` for strings such as "Ữ Ặ Ể" on Candara, Gotham, SFU Baskerville, Domaine, Goudy and The Seasons is untested.
- SFU font provenance and licence are not verified.

---

## Which palettes and materials recur?

### Takeaway
The recurring palette has five parts:
- A **warm paper / cream ground**: #fef5ea, #f3eeea, #ece5dd, #f7f6f2.
- **Earth darks**: brown #5b2b0e, warm grey-brown #4d4941, ink #0a1317 / #111, oxblood #70232b.
- One **plant green**: moss #475f38, leaf #5f933a, teal-green #0a433d, muted teal #6b9c9c.
- One **muted warm accent**: gold #bea055 → #eed385, or rose-terracotta #a36159.
- **Beige text** #d7c3ad on dark grounds for night or menu moods.

Recurring materials are lotus (ink-wash or watercolour), lacquer red, rice paper, carved or dark wood, terracotta and plaster arches, rattan, ceramic bowls with gold rims, banana and lotus leaves, and garden greenery in daylight.

### Cited Findings
- Cream or paper grounds: Hum #fef5ea [M] ([hum-dining.vn](https://hum-dining.vn/)); Azerai #ece5dd and #f3eeea [M] ([azerai.com](https://azerai.com/)); Zannier #f7f6f2 [CSS] ([zannierhotels.com](https://www.zannierhotels.com/hotels/bai-san-ho/)); Ưu Đàm's rice-paper panel image [est.] ([uudamchay.vn/home](https://uudamchay.vn/home/)).
- Greens: Ưu Đàm drawer #475f38 [M]; Hum CTA #5f933a [M]; Chay Garden #0a433d / #116e38 / #6ba381 [M] ([chaygarden.vn](https://chaygarden.vn/)); Du Yên #6b9c9c and sage tint #c2d5b8 at 34% [M] ([duyenvegetarian.com](https://duyenvegetarian.com/)).
- Earth darks: Du Yên #5b2b0e [M]; Zannier #4d4941 and #1a1305 [CSS]; Hôtel des Arts #0a1317 [M]; Capella #242f3a [M]; Ưu Đàm #70232b [CSS].
- Metallic or warm accent: Ưu Đàm gold gradient #bea055 / #eed385 [M]; Hôtel des Arts #a36159 [M] ([hoteldesartssaigon.com](https://www.hoteldesartssaigon.com/)).
- Lotus motif: Ưu Đàm ink-wash lotus panel; Du Yên watercolour lotus hero [est. from screenshots]. Lacquer and carved wood: Ưu Đàm red panel with carved gilt relief; Hanoia lacquer vases with gold [est.]. Arches and terracotta: Ưu Đàm splash and Hum hero [est.]. Rattan and garden: Du Yên, Hum and Chay Garden [est.].

### Inferences

**Patterns that recur**
1. A full-bleed photographic or illustrated hero with minimal overlaid text, and the header transparent over it.
2. Booking is persistent: a fixed edge tab (Ưu Đàm), a floating pill (Hum), a header button (Du Yên, Azerai) or a docked booking bar (Hôtel des Arts).
3. One serif display face, or one family for everything (Ưu Đàm, Hum, Hanoia). Hotels pair a serif display with a light sans and wide uppercase tracking (0.05–0.35em).
4. Off-white grounds instead of #fff, earth-dark text, one green and one warm metallic accent.
5. Buttons split by sector:
   - Hotels: radius 0, 1px hairline, 46–56px tall, padding 15–30px horizontal, uppercase tracked.
   - Restaurants: pills (50px radius) or a 10px radius, in green.
6. Short rules: 50–80px hairlines in hotels; 71×2 in Du Yên; 250×1 in Hum.
7. Restrained motion: 0.3–0.5s transitions, fades on entry (Elementor fadeIn / fadeInUp), horizontal sliders (Swiper or Slick). No heavy parallax or WebGL was detected on any site.
8. Bilingual handling is usually separate URLs with a VI/EN switcher. Vietnamese terms with diacritics are often kept inside English copy (dish origins, "ĐẶT BÀN").
9. Menu presentation (Ưu Đàm, the only full menu measured): category tabs, then a 4-column grid of title / price / short story, then a dark-ground photo. Dish copy tells provenance, such as region or farmers.

**Quality ranking for the brief "humble, warm, classic Vietnamese, luxurious"** (my judgement from the evidence above)
1. **Ưu Đàm Chay**: strongest art direction and material storytelling. Weak on legibility (11px captions, line-height 1.15) and has a link-colour bug.
2. **Azerai**: most refined type system and components. Vietnamese character comes only from photography.
3. **Hôtel des Arts Saigon**: Indochine warmth, rose accent, generous line-height.
4. **Du Yên**: lotus watercolour and Baskerville are on-brief, but the Montserrat and black body text and the template nav dilute it.
5. **Capella Hanoi**: polished Goudy and Calibre, but the mood is theatrical rather than humble.
6. **Hum Dining**: warm cream and heritage photos, but Candara and a bright green feel casual.
7. **Hanoia**: excellent lacquer product imagery inside a generic shop UI.
8. **Chay Garden**: e-commerce template, pop-up first, five typefaces.

Zannier is unranked because its components were not measured.

### Gaps
- Instagram and Facebook brand imagery was not reviewed for any site.
- Palettes for Six Senses Ninh Vân Bay, Amanoi and The Reverie were not collected.
- The exact dark background hex on the Ưu Đàm menu page and Du Yên's hero gradient stops are estimates only.
