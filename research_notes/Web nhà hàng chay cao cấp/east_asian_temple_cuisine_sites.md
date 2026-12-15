# East Asian Buddhist / temple-cuisine and Michelin-level vegetarian restaurant websites: visual design inventory

Method note (applies to every value below). Data was collected on 2026-12-15 in three ways:
- **M**: measured with `getComputedStyle` in a live browser at a 1440x900 emulated viewport, unless a row says otherwise.
- **CSS**: read from the site's linked stylesheet or font loader.
- **est**: estimated from a screenshot. Hex values marked est are approximations and must not be treated as tokens.

RGB values were converted to hex by hand. Nothing was logged into, no forms were submitted and nothing was downloaded to the user's machine. Stylesheets were fetched to a scratch folder only to be read.

## Q1. Per-site inventory: typefaces, palette, spacing, layout, imagery, ornament, motion, bilingual handling, component specs

### Takeaway
Only two of the named restaurants have sites that reach S-tier as designed objects: **Daigo** (atago-daigo.jp) and **King's Joy** (kingsjoy.com). **Sougo** (Tokyo shojin) is a strong A-tier find.
- **Shigetsu/Tenryu-ji** and **Balwoo Gongyang** have legacy templated sites (a 2009-era CMS and a Bootstrap "Agency" theme respectively).
- **Fu He Hui** has no website listed on its Michelin page, and none turned up in search.
- **Kajitsu** has closed, and its domain now hosts an unrelated site.

The best sites share these traits: a Mincho or Kai (brush-derived) face for display text, paper-white or washi grounds with near-black ink, real vertical text or a vertical logo, phone or off-site booking rather than a loud call-to-action, and very few UI components.

### Cited Findings

#### 1. Daigo (精進料理 醍醐, Tokyo, Atago): https://www.atago-daigo.jp/
- **Status:** The current Michelin page lists **One MICHELIN Star**, price ¥¥¥¥, and the website atago-daigo.jp. This contradicts the brief's "Michelin 2-star". The Michelin EN page mentions no Green Star, but a search snippet of a French Michelin page did show one, so the Green Star is not verified. The fourth-generation owner draws on Dōgen's teachings, and the setting is beside Seishō-ji with gardens and tea-house architecture — [Michelin](https://guide.michelin.com/en/tokyo-region/tokyo/restaurant/daigo); [Michelin inspector article](https://guide.michelin.com/en/article/travel/inspector_visit_shojin_daigo_en)
- **Typefaces (CSS + M):**
  - Fonts load from Google Fonts: `css2?family=Bodoni+Moda:opsz@6..96&family=Shippori+Mincho`. The loaded faces are Bodoni Moda 400 and Shippori Mincho 400.
  - The global stack is `"Bodoni Moda","Shippori Mincho",游ゴシック,Georgia,"Times New Roman",serif`. Latin text and numerals render in the high-contrast Didone Bodoni Moda, and kana and kanji fall through to Shippori Mincho. This is the Latin/CJK pairing method.
  - Navigation is set in Shippori Mincho alone.
  - Body copy uses weight 300, which the browser synthesises from the 400 file because only 400 is loaded. — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Palette:**
  - Ink `#141815` (rgb 20,24,21) is used for text, the nav-tab background and menu rules (M).
  - Greeting-block hairlines are `#828282` (M). White text sits on photos.
  - The page ground is a washi/paper texture image, `assets/img/bg2.jpg`, set as the body background (M). Its tone is roughly `#e8e5dc` (est), a warm grey-beige with visible fibres.
  - There are five texture or background images in total, `bg1.jpg` to `bg5.jpg` (M). — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Layout and pattern:**
  - The full-bleed hero is a photo of the roji garden path with sudare blinds, an eave, a pine and stone lanterns, in daylight.
  - The vertical logo lockup sits bottom-right: a crest (mon) above a large brush-written 醍醐, with small vertical 精進料理, a vertical tagline 「五感のすべてに、おもてなしを。」 and the phone number.
  - A **floating vertical black nav tab** sits at the left edge, holding ご挨拶 / 料理 / お部屋 / 場所 / 働き方 / English.
  - The greeting section is set in **real vertical text** (`writing-mode: vertical-rl`, M) between two horizontal 1px `#828282` hairlines, in a 753px-wide block. Section padding is `124px 0 124px 64px` (M).
  - The dish section has a large image plus a thumbnail filmstrip of 11 photos at 1000x667 (M).
  - The menu is a 2x2 grid of four course tables, each 394px wide with a 1px solid `#141815` top rule (M). The courses are 蘭懐石 ¥34,000, 竹懐石 ¥30,000, 梅懐石 ¥26,000 and 菊懐石 ¥17,800 (lunch only). Course items sit in three columns of small Mincho.
  - Fine print covers the 15% service charge and the cancellation policy. — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Reservations:** Phone only. The header and footer read 「お電話でのご予約・お問い合せ 03-3431-0811」, and the site has no booking widget or button (M, text). — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Copy tone:** The page says the restaurant has stood since 1950 as a sukiya-style building at the foot of Atago-yama. Its themes are seasonal room arrangement, the scent of incense and stillness away from daily life. — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Motion (M):** Sections carry an `inview` class and fade in on scroll (`opacity 0.5s ease`). Links use `all 0.3s linear`. There are no CSS keyframe animations.
- **Bilingual:** The English version is a separate page, `index_en.html`, linked from the nav as "English". The Japanese page has no lang attribute set (M).
- **Component specs (Daigo):**

| Component | Spec | Source |
|---|---|---|
| Primary button | None. Booking is phone text only. | M |
| Secondary/ghost button | None found | M |
| Nav item | Shippori Mincho 13px / 31.2px line-height, weight 400, #ffffff on a #141815 vertical tab, letter-spacing normal, items stacked vertically (row pitch ≈31px) | M |
| Nav tab panel | Black #141815 rectangle, about 98x234px at 1440 width, floating at left about 50px from the edge | est |
| Text link | White or ink, no underline observed | est |
| Menu/course item | Course title about 13px Mincho; price line 12–13px; items 13px / 18.2px line-height, weight 300 (synthesised); 3 item columns; table width 394px; top rule 1px solid #141815 | M |
| Cards/panels | None (no radius, no shadow anywhere: radii list empty, shadows empty) | M |
| Dividers | 1px solid #828282 (greeting) and 1px solid #141815 (menu tables) | M |
| Form inputs | None | M |
| Type scale | h2 30/45 (400); h2-alt 22/33 (vertical); h3 16/22.4; h4 13/20.8; lead p 17/34 (line-height 2.0, 300); p 15/30 (2.0); body 12/18; caption/footnote 11/22 and 10/15 | M |

#### 2. King's Joy (京兆尹, Beijing): https://www.kingsjoy.com/
- **Status:** The current Michelin page shows **Two MICHELIN Stars**, vegetarian cuisine, ¥¥¥¥ and the website kingsjoy.com. The setting is a historic courtyard house next to Yonghe Temple (the Lama Temple) with calm, Zen-inspired décor. There are three lacto-ovo menus, which can be made vegan on request. This contradicts the brief's "Michelin 3-star". The site's own hero caption appears to cite a "三星" rating from another guide, but the text is baked into the image and only partly legible, so this is not verified. — [Michelin](https://guide.michelin.com/en/beijing-municipality/beijing/restaurant/king-s-joy); [kingsjoy.com](https://www.kingsjoy.com/)
- **Platform:** The site is built on the **ByeCode** no-code builder. Assets load from `cdn.lib.byecode.com`, and the 404 page is branded "ByeCode" (CSS + M). — [kingsjoy.com](https://www.kingsjoy.com/)
- **Typefaces (M):**
  - The UI and running text use a system stack: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`, at 16px / 20px for the nav and 16px / 24.8px for paragraphs.
  - Display headings use **FangZhengKaiTiJianTi (方正楷体简体)**, a Kai/regular-script face derived from brush writing, at 24px / 45px with **letter-spacing 3px**, colour `#262626`.
  - The section title "套餐" uses **GenShinGothic-Regular (源真ゴシック)** at 24px, weight 400, letter-spacing 3px, colour `#101828`.
  - The English kicker "SET MEAL" is set in FangZheng Kai at 16px, letter-spacing 2px, colour `#a3a4a4`.
  - The logo is a calligraphic 京兆尹 image with small gold spaced capitals "KING'S JOY" (est).
  - Menu-card titles are **images** of calligraphy in deep red (est. ~`#5a1a1a`) with English in a cursive script. — [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)
- **Palette (M unless marked):**
  - Text `#101828`, `#262626` and `#000000`; muted grey `#75716f` (14px, letter-spacing 1.75px) and `#a3a4a4`; footer grey `#98a2b3`.
  - Segmented-control ground `#eceff4`; card border `#dee2e6`; white ground `#ffffff`.
  - Dish carousel ground pure black `#000000`, plus a dark tone `#0c1214`.
  - The accent comes only from imagery: the red seal, the red lacquer pillars of the siheyuan and the red calligraphy (est).
- **Layout:**
  - The home page is a single-screen full-bleed carousel (document height = viewport, 900px, M).
  - Slide 1 in December 2026 shows a **snow-covered courtyard (siheyuan)**. It carries vertical black calligraphy **「大雪」**, the 24-solar-term "Great Snow", plus a **red seal stamp** and a smaller two-column vertical poem, all baked into the image.
  - Award badges are overlaid in white: La Liste, MICHELIN GUIDE 2027, Harvard Business Publishing. A centred caption mentions Relais & Châteaux and Les Grandes Tables du Monde.
  - The header is a thin white bar: logo at left, 11 text nav items, a "中文简体" language dropdown with a globe icon at right, and no reservation button.
  - The cuisine page opens with a full-bleed black carousel of a single plated dish, top-down and dead-centre on a white rim plate.
  - Below it comes a centred heading 「爱的料理 心的生活」 flanked by 151px 1px hairlines, then a centred philosophy paragraph (912px measure). The philosophy is quoted as "乐·和 蔬珍 慢食".
  - Next is "套餐 / SET MEAL", then segmented tabs 大厅 / 包间 (hall / private room), then three menu cards.
  - The menu cards are 「珍味 · 经典套膳 Imperial Grand Menu」, **「节气 · 时令套膳 Seasonal Tasting Menu」** (solar-term menu) and 「珍美 · 上品套膳 Comprehensive Set Menu」. — [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)
- **Nav items (M, text):** 主页 品牌 环境 主厨 菜品 品牌活动 企业新闻 获奖展示 媒体报道 可持续发展 联系我们. — [kingsjoy.com](https://www.kingsjoy.com/)
- **Motion (M):** `opacity 0.3s` fades and carousel transitions. No scroll-linked effects were detected.
- **Bilingual:** Chinese leads. English appears as a secondary line under every menu name and as spaced-capital kickers ("SET MEAL"). A language dropdown exists, but the guessed URL `/cuisine-en` returned the ByeCode 404, so the English site structure is **not verified**. — [kingsjoy.com](https://www.kingsjoy.com/)
- **Component specs (King's Joy):**

| Component | Spec | Source |
|---|---|---|
| Primary button | None visible in header or menu section. Reservation entry not found on the pages inspected. | M |
| Nav item | System sans 16px / 20px, weight 400, #000 or #101828, letter-spacing normal, gap 28px, item height 20px. The active item sits on a light-grey pill. | M (pill colour est ≈#eceff4; radius 8px is the dominant radius sitewide, 28 elements) |
| Segmented tabs (大厅/包间) | Container bg #eceff4, item padding 7px 14px, height 32px, text 16px #101828 | M |
| Menu/course card | 216 x 251px, padding 8px, **radius 16px**, border 1px solid #dee2e6, bg #fff, **no shadow**, gap 16px; title 16px / 600 #000; English caption 14px / 21.7px #101828 | M |
| Section heading | FangZheng Kai 24 / 45, letter-spacing 3px, #262626, centred, flanked by 1px hairlines 151px long (SVG background) | M |
| Kicker | FangZheng Kai 16px, letter-spacing 2px, #a3a4a4, uppercase Latin | M |
| Text link | Not observed in content | — |
| Dividers | 1px SVG hairline, 151px | M |
| Form inputs | None on pages inspected | M |
| Type scale | Display 24/45 (Kai); h2 24 (Gothic, letter-spacing 3px); body 16/24.8; secondary 14/24.5 letter-spacing 1.75px #75716f; caption 14/21.7 | M |

#### 3. Shigetsu (篩月, Tenryū-ji, Kyoto): https://www.tenryuji.com/en/shigetsu/ (JA: https://www.tenryuji.com/shigetsu/)
- **Status:** Shigetsu is a section of the Tenryū-ji temple website, not a standalone brand site. The page says the restaurant is directly managed by Tenryu-ji, open 11:00–14:00, closed Thursdays and seats 250 guests. There is no online booking; enquiries and reservations go through a "For details click here" link. — [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)
- **Typefaces (M + CSS):**
  - The stack is `Roboto, arial, helvetica, clean, "游ゴシック Medium","Yu Gothic Medium",游ゴシック体, YuGothic, "Hiragino Kaku Gothic ProN", Meiryo, メイリオ, "ＭＳ ゴシック", sans-serif`.
  - Roboto is not loaded as a webfont (`document.fonts` is empty), so Latin renders in Arial and Japanese in Yu Gothic or Meiryo. No Mincho is used.
  - The base CSS is YUI Fonts 2.7.0 (`body{font:13px/1.231 arial…}`), a 2009 Yahoo reset. — [tenryuji.com fonts.css](https://www.tenryuji.com/common/css/lib/fonts.css)
- **Palette:**
  - Text `#222222`, h2 `#333333`, h3 and captions `#666666` (M).
  - Olive accent `#999933` for highlighted values such as "11:00 - 14:00" and "Thursday" (M).
  - Reservation button background `#95924d` (M). The H1 underline is **5px solid `#a6a564`** (M).
  - Table borders `#cccccc` and table-header ground `#eeeeee` (M).
  - The CSS also contains `#f0ece0`, probably the beige page ground seen in the screenshot (CSS; element not verified).
  - The header bar is black, and the Tenryu-ji logo has a blue "WORLD HERITAGE" box (est).
- **Seasonal skinning (CSS):** The page links `/common/css/summer.css`, which swaps a seasonal banner image (`bnr_season_summer.png`). Seasonality is therefore handled by swapping one stylesheet per season. In mid-December 2026 the summer file was still linked, which suggests the swap is manual and lags. — [tenryuji.com summer.css](https://www.tenryuji.com/common/css/summer.css)
- **Layout (M at a 728px viewport via responsive.css; desktop screenshot at 1440):**
  - Fixed-width centred column with a right sidebar of photo banners: "Tenryu-ji through the Four Seasons", "Cloud Dragon Painting" and "Shigetsu".
  - Two photos of the large tatami hall sit beside the intro text, and a bordered information table lists hours, holidays and seats.
  - The menus are named **Tsuki (Moon)** and, judging by the image filenames `img_getsu` / `img_setsu` / `img_ka`, 雪 (snow) and 花 (flower). That completes the classical setsugekka triad 雪月花; Setsu and Ka are inferred from the filenames. — [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)
- **Bilingual:** Separate directories at `/` (日本語), `/en/`, `/cn/` (中文) and `/kr/` (한국어), with text links at top right. — [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)
- **Motion:** Only the hamburger lines animate (`all 0.35s ease-in-out`). Uses jQuery, jquery.easing and prettyPhoto lightbox (CSS + M).
- **Component specs (Shigetsu):**

| Component | Spec | Source |
|---|---|---|
| Primary button ("Lunch Reservation Form for Zen…") | 580 x 60px, padding 0 15px, font 16px, weight 700, **letter-spacing 1.6px (0.1em)**, no text-transform, border 0, **radius 6px**, bg #95924d, text #fff, transition 0s (no hover animation) | M (728 viewport) |
| Secondary button | None found | M |
| Text link | #000000, no underline, 12.09px | M |
| Nav | Black header bar with white uppercase-ish labels separated by vertical dividers; computed values unreadable (font-size 0 on image-replaced items) | est |
| Menu/course item | Image tiles (500x399, 300x239) with names Tsuki/Setsu/Ka | M |
| Info table | th/td 13px / 19.5px, 1px solid #cccccc, th bg #eeeeee | M |
| Cards/panels | None; images carry 1px solid #cccccc frames | M |
| Dividers | H1 underline 5px solid #a6a564; hero 1px solid rgba(255,255,255,0.3) | M |
| Type scale | h1 23.85/35.78 (700); h2 21.6/32.4 (700); h3 18.3/27.45 (700, #666); p 15/25.5 (line-height 1.7); table 13/19.5; small 12.75/19.1 | M |

#### 4. Balwoo Gongyang (발우공양, Seoul): http://balwoo.or.kr/ (KO) and http://eng.balwoo.or.kr/ (EN)
- **Status:**
  - The restaurant is run by the Cultural Corps of Korean Buddhism (Jogye Order), on the 5th floor of the Templestay Information Center opposite Jogyesa.
  - It held a Michelin star 2017–2019 and was in the Blue Ribbon Survey in 2023 and 2024. One source instead credits the first Seoul guide with the star.
  - It serves five courses: Seon, Won, Maeum, Hee and Beop. — [Korea Herald](https://www.koreaherald.com/article/10478777); [Korea Times](https://www.koreatimes.co.kr/amp/lifestyle/travel-food/20170203/michelin-starred-balwoo-gongyang-offers-delicious-temple-food)
- **Platform:** The site uses the Start Bootstrap **"Agency"** theme: `agency.css`, `cbpAnimatedHeader.js`, Bootstrap 3, FontAwesome 4.3. It is served over plain **HTTP**; `https://www.balwoo.or.kr/` did not resolve (CSS + M). — [eng.balwoo.or.kr](http://eng.balwoo.or.kr/)
- **Typefaces (CSS + M):**
  - Google Fonts links load Montserrat 400/700, **Roboto Slab** 100/300/400/700, Droid Serif and Kaushan Script.
  - Computed values: body Roboto Slab 14px / 20px `#333`; nav Montserrat 700, 14px, uppercase, **letter-spacing −1px**, `#212121`.
  - The CSS also declares `'Nanum Myeongjo', serif` (17 rules), `nanum` / `nanumB` (17 each) and `dotum`, but none of these appeared in the loaded font set.
  - The Korean nav labels sit in a Montserrat stack, so Hangul falls back to the OS font (likely Malgun Gothic on Windows; inference).
  - Headline lockups (발우공양, "Temple Food Restaurant", "Korean temple food restaurant" in italic serif) are **images** (`main_tit.png`). — [eng.balwoo.or.kr](http://eng.balwoo.or.kr/); [agency.css](http://eng.balwoo.or.kr/css/agency.css)
- **Palette:**
  - The brand maroon `#7d2022` appears 53 times in the CSS (CSS).
  - The three circle CTAs are mustard-olive (est ≈`#c8b400`), maroon (est ≈ `#7d2022`) and teal-blue (est ≈`#2aa3c4`).
  - The footer is `#232323` (M). Greys are `#777`, `#ddd` and `#adadad`. Bootstrap's default `#337ab7` link blue remains in the CSS.
- **Layout:**
  - The home page is one screen. The hero photo (`mainimg_07.jpg`) is a **diptych** of two tablescapes: celadon-glazed dishes on pale grey-green at left, an octagonal wooden tray on white at right. Both are softly lit with props.
  - The centred title is an image. Three 274px circular nav buttons (About / Temple Food / Location) carry line icons and a faint **seigaiha / wave pattern** inside the circles (est).
  - Above sits a sticky top nav, and the address and phone are in the footer.
  - Section padding is 130px 0 and the container is 1170px (M).
  - The logo is four maroon circles, probably the nested balwoo bowl set (inference). — [balwoo.or.kr](http://balwoo.or.kr/)
- **Reservations:** A "Contact / 문의하기" nav item and the phone number 02-733-2081 (M). There is no booking widget on the home page.
- **Bilingual:** Separate subdomains. The nav switch reads "⊕ ENGLISH" / "⊕ KOREAN". The Korean hero adds English italic "Korean temple food restaurant" under the Hangul, and the Korean circle buttons carry small italic English kickers ("About Balwoo", "Temple food", "Location") above the Hangul labels (est from screenshot).
- **Motion:** `all .3s` on nav links (M) and a shrinking animated header from the Agency theme (CSS).
- **Component specs (Balwoo):**

| Component | Spec | Source |
|---|---|---|
| Primary button / circle CTA | 274 x 274 circle images (`m_b_nav01–03.png`), image-based | M |
| Nav item / "Contact" | Height 50px, padding 0 15px, Montserrat 14px / 700, letter-spacing −1px, uppercase on EN, border 0, radius 0, transparent bg, #212121, transition 0s (link) / all .3s (brand) | M |
| Footer button (개인정보처리방침) | 1px solid #424242 border, radius 0, 134px wide | M |
| Text link | Not observed | — |
| Cards | None | M |
| Type scale | body 14/20; footer p 14/24.5 #adadad; small 13/22.75 and 11.9/20.8; address p 16/28 #777 | M |

#### 5. Sougo (宗胡, Tokyo, Roppongi; modern shojin): https://sougo.tokyo/
- **Status:** The page title is "宗胡 SOUGO ーJAPANESE SHOJIN RESTAURANTー". Michelin status is not verified in this research. — [sougo.tokyo](https://sougo.tokyo/)
- **Typefaces (CSS + M):**
  - Google Fonts **PT Serif** 400 is used for the Latin nav and labels.
  - **A1 Mincho (A1明朝, Morisawa)** is loaded via **TypeSquare** (`typesquare.com/accessor/script/typesquare.js`) and used for Japanese running text and the H1.
  - The fallback stack is `"PT Serif","Hiragino Mincho ProN","Hiragino Mincho Pro",HGS明朝E,メイリオ,serif`. — [sougo.tokyo/menu.html](https://sougo.tokyo/menu.html)
- **Palette:**
  - Black text `#000000` on white `#ffffff` (M).
  - The active nav item is red `#e20000` (M), and inline links are red `#ff0000` (M). "SHOJIN" is set in red inside the logo lockup (est).
  - Course header bands are tan (est ≈`#d8c9a3`) with **2px dotted `#e3bd7b`** rules (M).
  - Photography sits on near-black grounds (est).
- **Layout:**
  - A **fixed 230px white left sidebar** (CSS `width: 230px`; content `calc(100% - 230px)`) holds a **portrait/vertical logo** (`logo.svg` 65x150): a thin-stroke 宗 over 胡, then "SOUGO / JAPANESE / SHOJIN / RESTAURANT".
  - Below the logo is a centred stacked nav: About us, Chef, Menu, Access, Reservation, 淡路宗胡のご案内. Language links and a Facebook icon follow.
  - The home page is a full-bleed photo collage of a layered vegetable terrine in square boxes and a turquoise bowl with kabocha and baby corn, dark and moody.
  - The menu page has a three-photo banner, then the intro, then course bands: Dinner 蓮 (hasu, lotus) ¥18,700 and 禅 (zen) ¥15,400; lunch nijū bentō, 御膳, shojin curry and a lunch kaiseki.
  - The text says the menu changes about every three weeks. — [sougo.tokyo/menu.html](https://sougo.tokyo/menu.html)
- **Reservations:** The "Reservation" nav item links off-site to **TableCheck** (`tablecheck.com/shops/sougo/r`) (M). — [sougo.tokyo](https://sougo.tokyo/)
- **Bilingual:** Japanese and English are own-hosted (`index.html` / `index_e.html`). 繁體字 / 簡体字 / 한글 link out to myconciergejapan.com (M).
- **Motion:** None detected; jQuery slide menu on mobile only (M + CSS).
- **Component specs (Sougo):**

| Component | Spec | Source |
|---|---|---|
| Primary entry ("Reservation") | Plain text nav link, PT Serif 16px / 400, black, no border, no bg, hit box 150 x 42, transition 0s | M |
| Nav item | PT Serif 16px, line-height normal, #000, stacked and centred, active #e20000 | M |
| Menu/course item | Course band DT 16px with 2px dotted #e3bd7b border and tan bg; items LI 13.3px / 23.94px; small 13.33px | M (bg est) |
| Body text | A1 Mincho 16px / 32px (line-height 2.0) and 13.6 / 27.2 (2.0), margin-bottom 20px | M |
| Type scale | h1 A1 Mincho 24 / 30 / 700; h2 PT Serif 18 / 700, margin-bottom 20px; p 16/32; li 13.3/23.9 | M |
| Cards / shadows / radius | None | M |

#### 6. Korean Temple Food Center portal (한국사찰음식, Cultural Corps of Korean Buddhism): https://www.koreatemplefood.com/
This site is an institutional portal, not a restaurant, and it is included as a counter-example.
- **Typefaces (M):**
  - **Pretendard** 400/500/600/700/800 throughout, with letter-spacing −0.3px on all text.
  - **Paperlogy** 700/800 for display paragraphs.
  - Nav 18px / 600 `#222`; utility links 15px / 500 `#777`; large numerals 30px / 600. — [koreatemplefood.com](https://www.koreatemplefood.com/)
- **Palette (M):** Earth-brown band `#4b4333`; ochre/saffron `#c57c1b`; greys `#f3f3f3`, `#f5f5f5`, `#f7f7f7`; tag red `#d0312d`; tag blue `#147ad6`. The CSS also contains `#d7d1c6` and `#fffdf9` (warm paper tones).
- **Components (M):**
  - Radii are 6px (35 elements), 17px, 15px and 12px. The one shadow is `rgba(0,0,0,.08) 0 2px 1px`. Hover transitions are `transform 0.2–0.4s`.
  - "더보기" (more) links are 16px / 700 text with no box.
  - The course band has padding `50px 0` on `#4b4333`, and the content gutter is `0 30px`.
- **Layout:** A mega-nav with 5 items, a poster-style banner carousel (promotional typography and lotus/pagoda clip-art), icon quick-link tiles, a notice board, a calendar and a login/sign-up utility bar. English lives at `/EN`. — [koreatemplefood.com](https://www.koreatemplefood.com/)

#### 7. Fu He Hui (福和慧, Shanghai)
- The current Michelin page lists **Two MICHELIN Stars**, vegetarian, ¥¥¥¥, **no website**, phone +86 21 3980 9188, at 1037 Yuyuan Road. It describes calm, Zen-inspired dining rooms, seasonal set menus only and some dishes recreating historical recipes. — [Michelin](https://guide.michelin.com/us/en/shanghai-municipality/shanghai/restaurant/fu-he-hui)
- No official site appeared in search results, only guide and aggregator listings. A Shanghai government page and Trip.com list it. — [Shanghai gov](https://english.shanghai.gov.cn/en-Vegetarian-travelinshanghai/20240226/7a472730838d4379b0404c75404c2a78.html); [Trip.com](https://uk.trip.com/restaurant/china/shanghai/detail/FU%20HE%20HUI-11190234)

#### 8. Kajitsu (New York, shojin)
- Wikipedia lists Kajitsu as closed as of 18 September 2022. It had moved from the East Village (2009) to 125 East 39th Street (2013) and held a Michelin star. — [Wikipedia](https://en.wikipedia.org/wiki/Kajitsu)
- In December 2026, `kajitsunyc.com` returns an unrelated Japanese vegetable-delivery comparison site titled 「野菜宅配.jp」, so the domain has lapsed (fetched HTML title). — [kajitsunyc.com](https://www.kajitsunyc.com/)

#### 9. Others probed
- **Izusen (泉仙, Kyoto, shojin and bentō):** https://kyoto-izusen.com/ is a legacy fixed-width site (CSS widths 700px and 620px), with greys `#efefef` and `#aaa` and image-based icons. It was not inspected further. — [kyoto-izusen.com](https://kyoto-izusen.com/)
- **Fucha Bon (普茶料理 梵, Tokyo):** www.fuchabon.co.jp is Shift-JIS, table-layout era HTML with `bgcolor="#FFFFCC"`. It is listed for completeness only. — [fuchabon.co.jp](https://www.fuchabon.co.jp/)

### Inferences
- The best sites put their budget into **type and photography, not components**. Daigo has no buttons, cards, radii or shadows at all. King's Joy's only components are 16px-radius bordered cards and a grey segmented control.
- Both S-tier sites pair a **Latin face of a different genre with a Mincho or Kai CJK face** and let the font stack do the pairing:
  - Daigo: Bodoni Moda, a Didone, with Shippori Mincho.
  - King's Joy: a system sans for UI with FangZheng Kai for display.
  - Sougo: PT Serif with A1 Mincho.
  - For a Vietnamese app, the analogous move is a high-contrast or old-style Latin serif with full Vietnamese diacritic support for display, a quiet sans for UI, and Hán-Nôm (if used) in a Kai or Mincho-style CJK face. Diacritic coverage must be checked, because Bodoni Moda and Shippori Mincho Latin were not checked for Vietnamese here.
- **Wide letter-spacing on CJK display text** (King's Joy: 3px at 24px, about 0.125em) and **line-height 2.0 for CJK body** (Daigo 17/34, Sougo 16/32) recur. Western-template sites (Balwoo) use negative tracking, which reads as generic.
- **Reservation is understated or off-site** at every restaurant: phone-only at Daigo, a TableCheck text link at Sougo, a "For details" link at Shigetsu, a contact link at Balwoo, and no header CTA at King's Joy. The only "button" (Shigetsu, #95924d, radius 6px) lives on the weakest-designed site.

### Gaps
- **Hangaram:** Not found in any search, and I could not identify which Korean temple-food restaurant the brief meant. Bium (Seoul, refined temple cuisine; World's 50 Best Asia listing) surfaced in search, but bium.kr resolves to an unrelated authentication flow, so it was not inventoried.
- **Kajitsu's historical design:** Reaching it would need the Internet Archive, which the tool blocked without a user request. Not inventoried.
- **Fu He Hui and King's Joy social-first presence:** WeChat or Xiaohongshu presence was not examined; this needs login-free access to WeChat, which is not available.
- **King's Joy English version and reservation flow:** Neither was verified.
- **Hover/focus states:** These were not measured by triggering states. Only transition durations were read. No site defined a visible custom `:focus` style in the elements sampled; not exhaustively checked.
- **Michelin distinctions conflict with the brief:**
  - King's Joy: the brief says 3★; the current Michelin page says 2★.
  - Daigo: the brief says 2★; the current Michelin page says 1★.
  - Sougo's Michelin status: not checked.
- **Agency case studies:** No Behance or Awwwards case studies were found for any of these brands (one search attempted).

## Q2. How do they express restraint, ritual, seasonality and calm?

### Takeaway
Restraint shows up as the absence of UI chrome: no buttons, shadows or radii at Daigo, and phone-only booking. Ritual shows up as the courses named and ordered like a liturgy. Seasonality is carried by named calendars rather than decoration: the 24 solar terms at King's Joy, 雪月花 at Shigetsu, the Four Gentlemen plants at Daigo, and lotus and zen at Sougo. Calm comes from slow fades, generous CJK leading and single-subject, centred photography.

### Cited Findings
- **Seasonality by the solar-term calendar:**
  - King's Joy's December hero is the **大雪 (Great Snow)** solar term, shown with a snowed-in courtyard, vertical calligraphy and a red seal.
  - One of its three menus is literally 「节气 · 时令套膳 Seasonal Tasting Menu」 (solar-term menu). — [kingsjoy.com](https://www.kingsjoy.com/); [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)
- **Seasonality by stylesheet swap:** Tenryu-ji links a per-season CSS file (`summer.css`) that swaps the seasonal banner image. — [tenryuji.com summer.css](https://www.tenryuji.com/common/css/summer.css)
- **Course naming as ritual and seasonal vocabulary:**
  - Daigo: 蘭 / 竹 / 梅 / 菊 懐石 (orchid, bamboo, plum, chrysanthemum; the Four Gentlemen).
  - Shigetsu: Tsuki (Moon), with 雪 and 花 inferred from the filenames.
  - Sougo: 蓮 (lotus) / 禅 (zen).
  - Balwoo: Seon / Won / Maeum / Hee / Beop. — [atago-daigo.jp](https://www.atago-daigo.jp/); [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/); [sougo.tokyo/menu.html](https://sougo.tokyo/menu.html); [Korea Herald](https://www.koreaherald.com/article/10478777)
- **Ritual as ordered course lists:** Daigo lists each kaiseki in canonical sequence (食前酒, 八寸, 箸洗, 前菜, 煮物, 御飯, 小附, 揚物, 香の物, 御吸物, 強肴, 水の物, お凌ぎ, 追肴, 甘味) in small Mincho, with no dish descriptions or adjectives. — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Calm in copy:** Daigo's copy speaks of incense drifting faintly, stillness apart from daily life and hospitality to all five senses. Sougo speaks of using the life received without waste. King's Joy uses "乐·和 蔬珍 慢食" and slow-food language. — [atago-daigo.jp](https://www.atago-daigo.jp/); [sougo.tokyo/menu.html](https://sougo.tokyo/menu.html); [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)
- **Calm in motion:** Daigo fades sections in on scroll (opacity 0.5s ease) and uses `all 0.3s linear` on links. King's Joy uses opacity 0.3s. Neither has parallax, keyframe loops or hover zooms (M). — [atago-daigo.jp](https://www.atago-daigo.jp/); [kingsjoy.com](https://www.kingsjoy.com/)
- **Restraint in booking:**
  - Daigo: phone number only.
  - Sougo: one plain-text "Reservation" link to TableCheck.
  - King's Joy: no header CTA observed. — [atago-daigo.jp](https://www.atago-daigo.jp/); [sougo.tokyo](https://sougo.tokyo/); [kingsjoy.com](https://www.kingsjoy.com/)
- **Imagery:**
  - Daigo: daylight garden with sudare, gravel and moss.
  - King's Joy: one plate, top-down on pure black; a snowy siheyuan.
  - Sougo: dark-ground close-ups of lacquer and glazed bowls.
  - Balwoo: soft-lit celadon and wooden tray on pale grounds.
  - Shigetsu: tatami hall and garden views. — [atago-daigo.jp](https://www.atago-daigo.jp/); [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch); [sougo.tokyo](https://sougo.tokyo/); [balwoo.or.kr](http://balwoo.or.kr/); [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)

### Inferences
- For a Vietnamese heritage app, the transferable device is a **named seasonal calendar** that drives the hero image and copy. Candidates are the Vietnamese lunar calendar and the 24 tiết khí (tiết Đại Tuyết, Lập Xuân…), or the four seasonal flowers of Vietnamese folk art (mai, lan, cúc, trúc / tùng cúc trúc mai). Seasonality should be **data-driven**, not a manual stylesheet swap: Tenryu-ji's summer.css still showing in December is the failure mode.
- "Ritual" maps well to an **ordered sequence presented without adjectives**: steps of a visit to Chùa Một Cột, phases of a ceremony, or the parts of a structure, each a numbered or named item in small serif.
- Calm motion budget: fades of 0.3–0.5s, ease or linear timing, opacity only, triggered on view. No scale, parallax or carousels with autoplay arrows (King's Joy's carousel uses only dots).

### Gaps
- Whether King's Joy rotates the hero every solar term (about every 15 days) or only occasionally could not be verified from a single visit.
- Daigo's seasonal updates to photography could not be verified from a single visit.

## Q3. What do they do with empty space, centred axes, vertical text, seals/stamps, and ink or washi textures?

### Takeaway
Vertical text and seals are the strongest heritage signals, and the best sites use them sparingly:
- Daigo sets one whole section in live `writing-mode: vertical-rl` text on a washi-texture ground.
- King's Joy puts vertical calligraphy and a red seal into the hero image only.
- Sougo's logo is a vertical lockup.

Centred axes dominate menus and headings. Empty space comes from big section padding (124–130px) and narrow measures, not from oversized type.

### Cited Findings
- **Vertical text (live):** Daigo's greeting heading (ご挨拶, 22/33) and body (17/34) compute to vertical writing mode, read right-to-left, between 1px `#828282` hairlines, and are signed 「精進料理醍醐 四代目 野村祐介」 at the foot like a letter (M). — [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Vertical text (image):**
  - King's Joy's hero has 「大雪」 in large vertical calligraphy plus a two-column vertical poem, all raster.
  - Daigo's hero logo lockup and tagline are vertical (raster: `daigo_main_logo.png` 486x588, portrait). — [kingsjoy.com](https://www.kingsjoy.com/); [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Vertical navigation:** Daigo's nav is a vertical black tab with stacked Mincho labels. Sougo's nav is a stacked centred column in a 230px sidebar under a portrait logo (`logo.svg` 65x150). — [atago-daigo.jp](https://www.atago-daigo.jp/); [sougo.tokyo](https://sougo.tokyo/)
- **Seals, stamps and crests:**
  - King's Joy places a red seal under the vertical 大雪 calligraphy.
  - Daigo uses a family crest (mon) above the brush 醍醐.
  - Balwoo's logo is four maroon circles (#7d2022, read as bowls; inference).
  - King's Joy's menu-card titles are deep-red calligraphy, which gives a stamp-like colour role. — [kingsjoy.com](https://www.kingsjoy.com/); [atago-daigo.jp](https://www.atago-daigo.jp/); [balwoo.or.kr](http://balwoo.or.kr/)
- **Washi/paper texture:** Daigo's body background is a fibrous paper image (`bg2.jpg`; 5 texture or background images in total). Korean Temple Food's CSS carries warm paper tones `#fffdf9` and `#d7d1c6` (CSS). Shigetsu's CSS includes beige `#f0ece0`. — [atago-daigo.jp](https://www.atago-daigo.jp/); [koreatemplefood.com](https://www.koreatemplefood.com/); [tenryuji.com](https://www.tenryuji.com/en/shigetsu/)
- **Centred axes:**
  - King's Joy centres its section titles with flanking 151px hairlines, centres the paragraph, and centres a single plate in a black frame.
  - Balwoo centres its title and three circle CTAs on the hero axis.
  - Daigo's greeting is a centred vertical block between rules. — [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch); [balwoo.or.kr](http://balwoo.or.kr/); [atago-daigo.jp](https://www.atago-daigo.jp/)
- **Empty space (M):**
  - Daigo greeting section padding: 124px top and bottom, 64px left.
  - Balwoo hero section: 130px 0, with a 1170px container.
  - King's Joy paragraph measure: 912px on a 1440 viewport, about 63% (long for CJK, at 16px roughly 57 characters per line).
  - Daigo menu tables are 394px wide, each in a 2x2 grid with wide gutters.
  - Sougo content sits beside a 230px sidebar. — [atago-daigo.jp](https://www.atago-daigo.jp/); [balwoo.or.kr](http://balwoo.or.kr/); [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch); [sougo.tokyo](https://sougo.tokyo/)
- **Ink colour rather than pure black:** Daigo's text, rules and nav are all `#141815`, a green-tinged sumi black. King's Joy uses `#101828` / `#262626`. — [atago-daigo.jp](https://www.atago-daigo.jp/); [kingsjoy.com](https://www.kingsjoy.com/)

### Inferences
- **Live vertical text** (CSS `writing-mode: vertical-rl`) is the single highest-signal device and is cheap to build. But it suits only short CJK passages (Daigo's is ~8 short lines). Vietnamese Latin-script text does not read naturally vertically, so a Vietnamese app should keep vertical setting for **Hán-Nôm couplets (câu đối) and signage-like labels**, with Vietnamese and English horizontal beside them, mirroring how temple câu đối are hung.
- **Seals should be used once per view** as an accent, in a single cinnabar red. No site used more than one seal per screen.
- Paper textures should be **subtle raster backgrounds**, not CSS noise. Daigo shows the texture at full strength only behind text sections, while photo sections cover it.

### Gaps
- The exact washi texture tone and file weight were not measured (image not analysed); the colour is an estimate.
- No site used ink-wash (sumi-e) illustration or brush-stroke SVG dividers in the pages sampled. Hairlines were plain 1px rules or a small SVG line.

## Q4. Patterns that recur, and quality ranking

### Takeaway
The recurring S-tier formula has ten parts:
1. A paper or white ground with a tinted near-black ink.
2. One Mincho or Kai display face paired with a different-genre Latin face.
3. Generous leading at line-height 2.0 for CJK body.
4. Wide tracking (about 0.1em or more) on CJK headings.
5. Course names drawn from a seasonal or symbolic set.
6. One full-bleed seasonal photograph.
7. Vertical text or a vertical logo used once.
8. A red seal or crest as the only accent.
9. Hairline dividers instead of boxes.
10. Booking pushed to phone or a third-party link.

Ranking (as designed web experiences, not as restaurants): **1 Daigo, 2 King's Joy, 3 Sougo, 4 Balwoo Gongyang, 5 Shigetsu/Tenryu-ji, 6 Korean Temple Food portal**. Fu He Hui and Kajitsu are unranked because they have no current site.

### Cited Findings
- **Paper/white ground and ink:** Daigo pairs washi texture with `#141815`; King's Joy pairs `#ffffff` with `#101828` / `#262626`; Sougo pairs `#ffffff` with `#000`. — [atago-daigo.jp](https://www.atago-daigo.jp/); [kingsjoy.com](https://www.kingsjoy.com/); [sougo.tokyo](https://sougo.tokyo/)
- **Mincho/Kai plus a contrasting Latin face:** Daigo uses Shippori Mincho with Bodoni Moda. Sougo uses A1 Mincho (TypeSquare) with PT Serif. King's Joy uses FangZheng Kai with a system sans. — same sources
- **Line-height 2.0 for CJK body:** Daigo 17/34 and 15/30; Sougo 16/32 and 13.6/27.2. Shigetsu 15/25.5 (1.7) is the weaker legacy site. — [atago-daigo.jp](https://www.atago-daigo.jp/); [sougo.tokyo/menu.html](https://sougo.tokyo/menu.html); [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)
- **Hairlines, no boxes:** Daigo uses 1px #141815 and 1px #828282 with zero radius and zero shadow. King's Joy uses 1px #dee2e6 card borders with no shadow plus 151px hairlines. — [atago-daigo.jp](https://www.atago-daigo.jp/); [kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)
- **Off-site or phone booking:** Daigo by phone, Sougo via TableCheck, Shigetsu via "For details", Balwoo by phone or contact. — [atago-daigo.jp](https://www.atago-daigo.jp/); [sougo.tokyo](https://sougo.tokyo/); [tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/); [balwoo.or.kr](http://balwoo.or.kr/)
- **Bilingual as separate pages, plus English sub-lines:**
  - Daigo: `index_en.html`. Sougo: `index_e.html`. Tenryu-ji: /en/ /cn/ /kr/. Balwoo: eng. subdomain.
  - King's Joy (Chinese with English sub-lines) and Balwoo's Korean pages (Hangul with italic English kickers) set English as a smaller secondary line under the local-language title. — sources as above
- **Anti-patterns observed:**
  - Balwoo: Bootstrap Agency template, uppercase Montserrat with −1px tracking, image-baked text, plain HTTP.
  - Shigetsu: YUI 13px reset, unloaded Roboto, a stale seasonal CSS file, an olive radius-6 button.
  - King's Joy: important seasonal text baked into a raster image, so it is not selectable or translatable; generic no-code 404.
  - Korean Temple Food: portal clutter and promotional-poster banners. — sources as above

### Inferences
Ranking rationale:
1. **Daigo (S+).** Every heritage device is present and live: vertical-rl text, washi ground, sumi ink token, Four-Gentlemen course names, crest, vertical nav tab, and a zero-component UI. Its weaknesses are synthesised weight-300 body text, phone-only booking and a 2022 copyright.
2. **King's Joy (S).** It has the strongest seasonal storytelling (24 solar terms) and the most refined cards (radius 16, 1px #dee2e6, no shadow) and Kai typography with 3px tracking. It is let down by text baked into images, a crowded 11-item nav, a no-code platform and unverified English.
3. **Sougo (A).** A disciplined vertical logo and sidebar, true A1 Mincho at line-height 2.0, and a clean TableCheck hand-off. It looks dated (2019-ish, jQuery) and has little motion or texture.
4. **Balwoo Gongyang (B−).** Lovely tablescape photography and a meaningful bowl logo, but generic Bootstrap structure and fonts.
5. **Shigetsu / Tenryu-ji (C).** Its content and seasonal naming are rich, but the presentation is 2009-era.
6. **Korean Temple Food portal (C−).** A functional portal and out of scope as a fine-dining reference, though its earth palette (#4b4333, #c57c1b) is usable.

Suggested starting tokens for the Vietnamese heritage app. These are inferred from the measured values and are not copied from any single brand:
- Ink about `#141815` to `#1a1c1a`.
- Paper about `#f0ece0` to `#e8e5dc`, using a texture image for long-read sections.
- One cinnabar accent (to be chosen; none of the sites exposes a seal hex in CSS).
- Hairlines 1px at about 50% ink.
- Card radius 0, or 16px if cards are needed.
- No shadows.
- CJK and Hán-Nôm body at line-height 2.0. Vietnamese body at about 1.7–1.8, because diacritics need vertical room.
- Display headings tracked +0.1em.
- Transitions opacity 0.3–0.5s.

### Gaps
- Contrast ratios (WCAG) were not computed. King's Joy's `#a3a4a4` kicker on white, about 2.5:1 by estimate, likely fails for small text. Not measured.
- Mobile layouts were measured only for Shigetsu (728px). Others were measured at 1440 only.
