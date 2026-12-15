# Vietnamese luxury typography and UI conventions (Vietnamese-first, English-second, fine-dining vegetarian mood)

How support was checked: every "supports Vietnamese" claim below comes from the family's Google Fonts `METADATA.pb` in the official google/fonts GitHub repo, fetched on 2026-12-15 from `https://raw.githubusercontent.com/google/fonts/main/ofl/<family>/METADATA.pb`. A family passes if its `subsets:` list includes `"vietnamese"`. That list drives the Google Fonts `&subset=` / unicode-range slices, so it is the most reliable machine-readable check. No font files were downloaded. **I did not render any glyphs.** Comments below on how the accents look are therefore marked "(unverified visually)" unless a cited source describes them. The designer should still run a visual proof using the test string in the last section.

---

## Q1. Which free / open-licence faces suit this mood and have excellent Vietnamese support?

### Takeaway
Several luxury-feeling Google Fonts families declare the Vietnamese subset: Cormorant (Garamond / Infant / Upright / SC), Playfair Display, Playfair 2, Playfair Display SC, Fraunces, EB Garamond, Lora, Noto Serif Display, Alegreya (+ SC), Spectral, Literata, Newsreader, Prata, plus Be Vietnam Pro and Phudu, which were made by Vietnamese designers. **Bodoni Moda, DM Serif Display, Instrument Serif, Gilda Display, Marcellus, Cinzel, Italiana, Bellefair, Young Serif, Gloock and Libre Caslon do NOT declare Vietnamese.** Drop them for Vietnamese text, however well they fit the mood.

### Cited Findings

**Display serifs (Vietnamese verified via METADATA.pb `subsets`)**
- Cormorant Garamond (Christian Thalmann): subsets cyrillic, cyrillic-ext, latin, latin-ext, **vietnamese**; has an italic. The sibling families Cormorant, Cormorant Infant, Cormorant SC (a true small-caps family) and Cormorant Upright (a calligraphic upright italic) all declare **vietnamese** too. — [cormorantgaramond METADATA](https://github.com/google/fonts/blob/main/ofl/cormorantgaramond/METADATA.pb), [cormorantsc METADATA](https://github.com/google/fonts/blob/main/ofl/cormorantsc/METADATA.pb), [cormorantupright METADATA](https://github.com/google/fonts/blob/main/ofl/cormorantupright/METADATA.pb), [cormorantinfant METADATA](https://github.com/google/fonts/blob/main/ofl/cormorantinfant/METADATA.pb)
- Playfair Display (Claus Eggers Sørensen): **vietnamese**, has an italic. Playfair Display SC (true small caps): **vietnamese**. Playfair (the newer optical-size version, "Playfair 2"): **vietnamese**. — [playfairdisplay METADATA](https://github.com/google/fonts/blob/main/ofl/playfairdisplay/METADATA.pb), [playfairdisplaysc METADATA](https://github.com/google/fonts/blob/main/ofl/playfairdisplaysc/METADATA.pb), [playfair METADATA](https://github.com/google/fonts/blob/main/ofl/playfair/METADATA.pb)
- Donny Trương's *Vietnamese Typography* mentions a modified Playfair that restores the dot on accented "i" as an option. This suggests Playfair has received Vietnamese-specific attention. — [vietnamesetypography.com/design-challenges](https://vietnamesetypography.com/design-challenges/)
- Fraunces (Undercase Type, Phaedra Charles, Flavia Zimbardi): **vietnamese**, has an italic. It is a variable "soft"/"wonk" old-style display face. — [fraunces METADATA](https://github.com/google/fonts/blob/main/ofl/fraunces/METADATA.pb)
- Noto Serif Display (Google): **vietnamese**, has an italic. — [notoserifdisplay METADATA](https://github.com/google/fonts/blob/main/ofl/notoserifdisplay/METADATA.pb)
- Noto Serif's Vietnamese marks avoid hitting neighbouring letters. Trương cites Palatino as the counter-example, where an acute strikes *t* and a grave strikes *đ*. — [vietnamesetypography.com/design-challenges](https://vietnamesetypography.com/design-challenges/)
- Prata (Cyreal, a Didone-ish display face): **vietnamese**. No italic. — [prata METADATA](https://github.com/google/fonts/blob/main/ofl/prata/METADATA.pb)
- **Bodoni Moda (Owen Earl): subsets latin, latin-ext, math, symbols. NO vietnamese.** — [bodonimoda METADATA](https://github.com/google/fonts/blob/main/ofl/bodonimoda/METADATA.pb)
- No vietnamese subset declared (latin / latin-ext only, or plus another script): DM Serif Display, Instrument Serif, Gilda Display, Marcellus, Marcellus SC, Cinzel, Italiana, Bellefair, Young Serif, Gloock, Libre Caslon Text, Libre Caslon Display. — METADATA for [dmserifdisplay](https://github.com/google/fonts/blob/main/ofl/dmserifdisplay/METADATA.pb), [instrumentserif](https://github.com/google/fonts/blob/main/ofl/instrumentserif/METADATA.pb), [gildadisplay](https://github.com/google/fonts/blob/main/ofl/gildadisplay/METADATA.pb), [marcellus](https://github.com/google/fonts/blob/main/ofl/marcellus/METADATA.pb), [cinzel](https://github.com/google/fonts/blob/main/ofl/cinzel/METADATA.pb), [italiana](https://github.com/google/fonts/blob/main/ofl/italiana/METADATA.pb), [bellefair](https://github.com/google/fonts/blob/main/ofl/bellefair/METADATA.pb), [youngserif](https://github.com/google/fonts/blob/main/ofl/youngserif/METADATA.pb), [gloock](https://github.com/google/fonts/blob/main/ofl/gloock/METADATA.pb), [librecaslontext](https://github.com/google/fonts/blob/main/ofl/librecaslontext/METADATA.pb)

**Text serifs (Vietnamese verified)**
- EB Garamond (Georg Duffner, Octavio Pardo): **vietnamese** plus cyrillic and greek; has an italic. — [ebgaramond METADATA](https://github.com/google/fonts/blob/main/ofl/ebgaramond/METADATA.pb)
- Lora (Cyreal): **vietnamese**; has an italic. — [lora METADATA](https://github.com/google/fonts/blob/main/ofl/lora/METADATA.pb)
- Alegreya (Juan Pablo del Peral, HT Fonts): **vietnamese**; has an italic. Alegreya SC (true small caps): **vietnamese**. — [alegreya METADATA](https://github.com/google/fonts/blob/main/ofl/alegreya/METADATA.pb), [alegreyasc METADATA](https://github.com/google/fonts/blob/main/ofl/alegreyasc/METADATA.pb)
- Spectral (Production Type): **vietnamese**; full italic set. Newsreader (Production Type): **vietnamese**. Literata (TypeTogether): **vietnamese**. Source Serif 4: **vietnamese**. Crimson Pro: **vietnamese**. Noto Serif: **vietnamese**. — [spectral](https://github.com/google/fonts/blob/main/ofl/spectral/METADATA.pb), [newsreader](https://github.com/google/fonts/blob/main/ofl/newsreader/METADATA.pb), [literata](https://github.com/google/fonts/blob/main/ofl/literata/METADATA.pb), [sourceserif4](https://github.com/google/fonts/blob/main/ofl/sourceserif4/METADATA.pb), [crimsonpro](https://github.com/google/fonts/blob/main/ofl/crimsonpro/METADATA.pb), [notoserif](https://github.com/google/fonts/blob/main/ofl/notoserif/METADATA.pb)
- Taviraj and Trirong (Cadson Demak, Thai foundry; Thai-looped serifs): **vietnamese**. — [taviraj](https://github.com/google/fonts/blob/main/ofl/taviraj/METADATA.pb), [trirong](https://github.com/google/fonts/blob/main/ofl/trirong/METADATA.pb)

**Script / calligraphic faces (Vietnamese verified)**
- Great Vibes, Corinthia, Italianno, Imperial Script, Ephesis, Moon Dance and WindSong (all by Robert Leuschke) declare **vietnamese**. So do Pinyon Script (Nicole Fally), Dancing Script (Impallari Type) and Ballet (Omnibus-Type). — METADATA for [greatvibes](https://github.com/google/fonts/blob/main/ofl/greatvibes/METADATA.pb), [corinthia](https://github.com/google/fonts/blob/main/ofl/corinthia/METADATA.pb), [italianno](https://github.com/google/fonts/blob/main/ofl/italianno/METADATA.pb), [pinyonscript](https://github.com/google/fonts/blob/main/ofl/pinyonscript/METADATA.pb), [imperialscript](https://github.com/google/fonts/blob/main/ofl/imperialscript/METADATA.pb), [ephesis](https://github.com/google/fonts/blob/main/ofl/ephesis/METADATA.pb), [moondance](https://github.com/google/fonts/blob/main/ofl/moondance/METADATA.pb), [windsong](https://github.com/google/fonts/blob/main/ofl/windsong/METADATA.pb), [dancingscript](https://github.com/google/fonts/blob/main/ofl/dancingscript/METADATA.pb), [ballet](https://github.com/google/fonts/blob/main/ofl/ballet/METADATA.pb)
- Glyph coverage is verified for all of these. Mark quality on connecting scripts is NOT verified visually. Accents on Copperplate-style scripts often sit far right of the letter because of the slant, so check them in a visual proof.

**Quiet sans-serifs (Vietnamese verified)**
- Be Vietnam Pro: designers "Lâm Bảo, Tony Le, ViệtAnh Nguyễn"; subsets latin, latin-ext, **vietnamese**; 9 weights with italics. — [bevietnampro METADATA](https://github.com/google/fonts/blob/main/ofl/bevietnampro/METADATA.pb)
- Phudu: designer "Dương Trần" (Vietnamese); **vietnamese** plus cyrillic-ext; no italics. It is a condensed display sans, so it is a poor fit for a quiet luxury mood. — [phudu METADATA](https://github.com/google/fonts/blob/main/ofl/phudu/METADATA.pb)
- Inter (Rasmus Andersson): **vietnamese**. Manrope (Mikhail Sharanda): **vietnamese**, no italic. — [inter](https://github.com/google/fonts/blob/main/ofl/inter/METADATA.pb), [manrope](https://github.com/google/fonts/blob/main/ofl/manrope/METADATA.pb)
- Lexend, Plus Jakarta Sans, Josefin Sans, Montserrat, Public Sans, Mulish and Nunito Sans all declare **vietnamese**. — [lexend](https://github.com/google/fonts/blob/main/ofl/lexend/METADATA.pb), [plusjakartasans](https://github.com/google/fonts/blob/main/ofl/plusjakartasans/METADATA.pb), [josefinsans](https://github.com/google/fonts/blob/main/ofl/josefinsans/METADATA.pb), [montserrat](https://github.com/google/fonts/blob/main/ofl/montserrat/METADATA.pb), [publicsans](https://github.com/google/fonts/blob/main/ofl/publicsans/METADATA.pb), [mulish](https://github.com/google/fonts/blob/main/ofl/mulish/METADATA.pb), [nunitosans](https://github.com/google/fonts/blob/main/ofl/nunitosans/METADATA.pb)

**Premium / commercial options with documented Vietnamese quality**
- Trương's recommended list is all commercial faces. Serifs singled out for Vietnamese include Harriet ("Superb Vietnamese diacritics"), Herbik ("Sturdy"), Skolar ("Solid, sturdy"; capitals stack above), Pennyroyal DJR ("Sharp diacritics"), Fern, Roslindale, Schotis (Scotch Roman, rounded marks), Thow, Kaius, Loretta and Every. Sans faces include Suisse Int'l and Name Sans. Lavishe is a serif in progress by a native Vietnamese designer. — [vietnamesetypography.com/type-recommendations](https://vietnamesetypography.com/type-recommendations/)
- Vietnamese brands commonly use "Việt hóa" (Vietnamised) fonts, for example the SVN- series. Vendors often label free Việt hóa fonts as personal-use only. A Vietnamese brand consultant reports that clients have been notified for using unlicensed fonts on their website and app. VNG licenses SVN-Gilroy as its corporate typeface. — [BrandsVietnam: font licensing](https://www.brandsvietnam.com/congdong/topic/vi-sao-viec-cap-phep-font-chu-ngay-cang-quan-trong-doi-voi-doanh-nghiep-hien-nay), [VNG brand guidelines – typography](https://vng.com.vn/guidelines/brand/typography.html), [FPT Shop: font Việt hóa](https://fptshop.com.vn/tin-tuc/danh-gia/top-font-chu-tieng-viet-dep-cho-thiet-ke-188270)

### Inferences
- **Recommended shortlist for this mood (all verified Vietnamese, all OFL):**
  - Display: **Cormorant Garamond** for a delicate, classic, high-contrast old-style look. Second choice: **Playfair Display / Playfair**, more Didone and more "menu". Third: **Fraunces**, which is warmer and humbler with SOFT axis high and WONK off.
  - Text: **EB Garamond** (most classic), **Lora** (warm, sturdy on screen), **Spectral** (elegant, screen-tuned) or **Alegreya** (calligraphic, humanist).
  - Script accent: **Corinthia** or **Great Vibes** for the EN signature line only. Use it at large sizes, a few words at a time, and never for Vietnamese body text. Corinthia is lighter and more refined (unverified visually).
  - Sans for UI chrome (buttons, forms, prices, metadata): **Be Vietnam Pro**. It was designed by Vietnamese designers, which is also a good story for judges. Alternatives: **Manrope** or **Inter**.
- Pairings, from most to least classic:
  1. Cormorant Garamond (display) + EB Garamond (text) + Be Vietnam Pro (UI). This is the most "fine-dining menu" option. Cormorant's hairlines get weak below about 20px, which is why EB Garamond does the body.
  2. Playfair Display (display) + Lora (text) + Be Vietnam Pro (UI). Higher contrast, more editorial.
  3. Fraunces (display, soft) + Spectral or Literata (text) + Manrope (UI). Warmer and more humble.
  4. A single-family system: Cormorant Garamond + Cormorant SC (labels) + Cormorant Upright (EN subtitles).
- If the brand wants Bodoni-like luxury, **Playfair Display / Prata / Noto Serif Display** are the verified Vietnamese substitutes for Bodoni Moda / DM Serif Display / Gilda.

### Gaps
- I did not render glyphs. Statements about how ầ, ẫ, ổ, ự and ệ look at display sizes in each free family are unverified. Trương's book reviews mostly commercial faces and does not cover the Google Fonts candidates, except the Playfair and Noto Serif mentions above.
- I found no authoritative source naming the exact typefaces used by Vietnamese luxury F&B brands. The Tales by Chapter case study (FPDB Creative, HCMC) names no fonts.
- The Lavishe release status is unknown.

---

## Q2. Stacked diacritics at display sizes, line-height, letter-spacing, caps and small caps

### Takeaway
Vietnamese needs more line-height than English because stacked marks (Ắ, Ẫ, Ổ, Ớ) are the tallest glyphs. Good fonts use flatter, smaller `.case` marks on capitals. Never let a font, `overflow:hidden` or a tight line-height crush or clip them. Prefer accents stacked to the right of the circumflex, true small-caps families over synthesized ones, and NFC-normalized text.

### Cited Findings
- Vietnamese uses stacked marks, two marks on one base letter (example `brevecomb_acutecomb`). Stacked marks should read as one unit, and it is "crucial to make sure that these marks are not too high or heavy." — [Google Fonts Guide: Diacritics](https://googlefonts.github.io/gf-guide/diacritics.html)
- Uppercase letters need separate `.case` marks that are "wider, shorter, and flatter". This matters especially for Vietnamese stacks, because it uses "less vertical space, avoiding collisions with above text lines." — [Google Fonts Guide: Diacritics](https://googlefonts.github.io/gf-guide/diacritics.html)
- Google's metrics guidance says to plan ascender height for the tallest accented glyph, such as Ắ (U+1EAE). Clipping comes from incorrect WinAscent/WinDescent, and fixing it raises line height in Microsoft apps, mainly in families with Vietnamese or other tall scripts. — [Google Fonts Guide: Metrics](https://googlefonts.github.io/gf-guide/metrics.html)
- Type designers disagree about whether Vietnamese accents may exceed the ascender line. One view says they should not be shrunk. Another says they can be squeezed slightly but may extend past the line. — [TypeDrawers: Vietnamese diacritic ascender adjustments](https://typedrawers.com/discussion/comment/32661)
- Placement: accents to the right of the circumflex are "ideal for consistency and the natural flow of text". Accents on top look balanced "but can affect leading". Accented capitals are a particular challenge because vertical space is limited. — [Vietnamese Typography: Design Challenges](https://vietnamesetypography.com/design-challenges/)
- Caps: adjust the accent (smaller size or angle, brought closer without touching) rather than reshaping the letter. Avoid attaching accents to capitals, which "reduces legibility". Arial's accents distort on uppercase. — [Vietnamese Typography: Design Challenges](https://vietnamesetypography.com/design-challenges/)
- Spacing: loosen kerning on vowels with a grave so they don't touch a preceding capital. Shorten the U-horn rather than overlap two letters. — [Vietnamese Typography: Design Challenges](https://vietnamesetypography.com/design-challenges/)
- Mark sizes: the hook (dấu hỏi) "must be smaller than" the question mark's dot, with a truncated stem. A circumflex must not be wider than its base letter. Marks must not "disrupt the kerning and leading". — [Vietnamese Typography: Diacritical Details](https://vietnamesetypography.com/diacritical-details/)
- Most digital fonts drop the dot on an accented lowercase *i*. Native readers accept this. — [Vietnamese Typography: Design Challenges](https://vietnamesetypography.com/design-challenges/)
- **Fake small caps:** `font-synthesis-small-caps` defaults to `auto`, so the browser "may synthesize" small caps when the family lacks them. `none` forbids it. — [MDN: font-synthesis-small-caps](https://developer.mozilla.org/en-US/docs/Web/CSS/font-synthesis-small-caps)
- **NFD / decomposed text:** if text uses a base letter plus combining marks and the web font lacks those marks, the browser falls back to another font for the mark and renders it badly. Chrome normalizes to NFC before rendering, but Firefox historically did not, so the same page can break in one browser only. WebKit has Vietnamese-specific bugs (174418 fixed; 199115 for decomposed sequences with web fonts). — [Mozilla bug 1337114](https://bugzilla.mozilla.org/show_bug.cgi?id=1337114), [Mozilla bug 1309934](https://bugzilla.mozilla.org/show_bug.cgi?id=1309934), [WebKit bug 174418](https://bugs.webkit.org/show_bug.cgi?id=174418), [WebKit bug 199115](https://bugs.webkit.org/show_bug.cgi?id=199115), [W3C: Normalization in HTML and CSS](https://www.w3.org/International/questions/qa-html-css-normalization)

### Inferences (practical guidance; no single source gives these numbers, so treat them as starting values to proof)
- **Line-height:**
  - Vietnamese body: about **1.6–1.75**. English-only body would be about 1.5.
  - Display headings: **≥ 1.15–1.25**. Never 0.9–1.0 "tight luxury" leading on Vietnamese headlines. Below about 1.1, line-2 capital stacks (Ẫ, Ổ) collide with line-1 descenders, especially in Cormorant/Playfair with long descenders.
  - Single-line hero titles can go tighter only if there is padding-top for the marks.
- **Clipping traps:** `overflow:hidden` on headline wrappers, used for reveal or mask animations, clips stacked marks and the tops of Ắ/Ẫ. So do `background-clip:text` gradients, `line-clamp`, and fixed `height` on buttons and tags. Fix: add `padding-block: 0.15em–0.25em` inside the mask, or use `overflow: clip` plus `overflow-clip-margin`. Test with "ẪỔỰỆẮ" in the first line.
- **Letter-spacing:**
  - Body: 0.
  - Display serif lowercase: 0 to −0.01em at most. Negative tracking makes marks crowd neighbouring letters (Trương's Palatino collision example).
  - All-caps labels: +0.06–0.12em. Caps need tracking, and the extra space gives tone marks room.
- **All caps / small caps:**
  - Prefer the true SC families that declare Vietnamese: **Cormorant SC, Playfair Display SC, Alegreya SC**.
  - Set `font-synthesis: none` (or `font-synthesis-small-caps: none`) so the browser never fakes small caps with shrunken capitals and their mismatched accents.
  - Use all caps sparingly in Vietnamese. Caps with two stacked marks are tall and visually noisy, and a long all-caps Vietnamese line reads worse than in English.
  - A common convention is all-caps for short EN labels (e.g. "MENU", "RESERVE") while Vietnamese stays in sentence case.
  - CSS `text-transform: uppercase` maps correctly for Vietnamese. Set `lang="vi"` anyway so case mapping and hyphenation are language-aware.
- **Italics:** use only families with a true italic that declares Vietnamese: Cormorant Garamond, Playfair Display, EB Garamond, Lora, Alegreya, Spectral, Fraunces, Be Vietnam Pro. Never let the browser synthesize an oblique. Faux italic slants the accents along with the letters, and they drift off-centre.
- **Normalization:** normalize all CMS and menu text to **NFC** server-side (`str.normalize('NFC')` in JS). Text pasted from macOS or older Vietnamese input methods may be NFD.
- **Font loading:** when self-hosting or subsetting, include the `vietnamese` unicode-range slice (U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+1EA0-1EF9, U+20AB, plus the combining marks U+0300-0301, U+0303-0304, U+0308-0309, U+0323). Otherwise "ầ" renders in the fallback font while "a" renders in the brand font: the "ransom note" effect.

### Gaps
- No authoritative published line-height numbers specific to Vietnamese were found. The values above are practitioner inference.
- Per-font measurements (does Cormorant's Ẫ exceed its ascender at 1.1 line-height?) would need a visual proof. Not done here.
- The Google Fonts "Language support in fonts" knowledge article could not be read (its page returned no body text).

---

## Q3. Bilingual hierarchy (VI first, EN second) and what Vietnamese luxury F&B identities do

### Takeaway
I found no published, citable study of Vietnamese restaurant menu typography conventions, and no award-winning Vietnamese vegetarian fine-dining identity that names its fonts. The closest real reference is Tales by Chapter (FPDB Creative, HCMC), "Vietnam's first zero-waste, plant-based fine dining restaurant". The VI-roman + EN-italic convention below is offered as design inference.

### Cited Findings
- FPDB Creative (HCMC F&B studio) did research, brand identity and visual branding for Tales by Chapter, launched late 2024. Its page copy is English-only and keeps full diacritics in credits; no typefaces are named. — [FPDB Creative: Tales by Chapter](https://ocelot-rectangle-fax9.squarespace.com/fpdb-creative/work/tales-by-chapter-plant-based-dining-visual-branding)
- Other premium vegetarian dining references in Vietnam:
  - Hum Dining (Saigon), a decade at the forefront of premium vegetarian dining, planning the "Hum Signature" fine-dining concept. — [Tatler Asia: Hum Dining](https://www.tatlerasia.com/dining/food/hum-dining-a-passion-for-vietnamese-vegan-culinary-vn-en)
  - Co Dam and Kasaya. — [Tatler Asia: Hanoi/Saigon vegan restaurants](https://www.tatlerasia.com/dining/food/4-hanoi-saigon-vegan-restaurants-a-tranquil-garden-spot)
  - Senté (Hanoi), lotus-themed and in the Michelin Guide, but not stated as vegetarian. — [VnExpress: lotus-inspired restaurant in Michelin Guide](https://e.vnexpress.net/photo/food-recipes/hanois-lotus-inspired-restaurant-featured-in-michelin-guide-4785815.html)
- Behance results for Vietnamese restaurant identities were mostly casual concepts, such as Annam (Stockholm) and several "NÔM" student or studio projects, not vegetarian fine dining. — [Behance: Annam](https://www.behance.net/gallery/98068001/Annam), [Contra: NÔM by Studio revv](https://contra.com/p/NeLMUEE6-nom-a-modern-taste-of-vietnam)

### Inferences (design convention, not sourced)
- **Hierarchy pattern:**
  - Dish name in Vietnamese: display serif roman, sentence case, full diacritics, the primary size.
  - English translation beneath it: same family in *italic*, about 0.6–0.7× the size, in a muted ink colour.
  - Ingredients: sans (Be Vietnam Pro) at a small size, perhaps with letter-spaced small caps for the category label.
  - Price: lining or tabular figures in the sans, with "₫" or "k" kept consistent.
  - Use `lang="vi"` / `lang="en"` on the respective spans for screen readers and hyphenation.
- Section headers can pair a Vietnamese word in the display serif, e.g. "Khai vị", with a letter-spaced EN small-caps label, e.g. "STARTERS".
- Keep the script face for the EN signature only, such as a tagline or "with gratitude". Vietnamese in a connecting script risks illegible stacked marks.
- Never auto-translate the visual order. Vietnamese always leads, in both position and weight.

### Gaps
- I found no verified Behance or award case study of a Vietnamese luxury vegetarian restaurant with named fonts and a menu layout, and no source documenting the "VI roman + EN italic" convention.

---

## Q4. Vietnamese traditional ornament for UI (mây/tường vân, sen, triện, sơn mài & khảm trai, Đông Hồ, giấy dó): tasteful vs kitschy

### Takeaway
The authentic sources here are Lý–Trần ornament (lotus, clouds, waves, bodhi leaf), lacquer with mother-of-pearl, and Đông Hồ prints on dó/điệp paper. Use them as quiet, low-contrast textures and single motifs, not as dense borders or gold-on-red pastiche.

### Cited Findings
- Lý-dynasty ornament includes dragons, phoenixes, lotus, bodhi leaves, clouds, water waves and spirals, carved in stone, wood, ceramic and bronze. Cloud motifs are not usually the main motif; they hold the overall composition. From Lý to Trần, clouds evolved from ribbon-like bands into "khánh"-shaped or clustered clouds (mây cụm). — Vietnamese academic articles surfaced in search: [vjol.info.vn (Tạp chí Giáo dục Nghệ thuật)](https://vjol.info.vn/tcgiaoducnghethuat/article/download/78069/66539), [sjes.hpu2.edu.vn](https://sjes.hpu2.edu.vn/index.php/journal/article/download/794/398/2617). These were read via search summary only, not the full PDFs.
- Lotus stands for purity and rising from adversity. In Buddhism it stands for cultivation and letting go of greed, anger and delusion. It appears in almost every period of Vietnamese art, especially in pagoda decoration. Lý-period column bases (chân tảng) carry lotus designs. — [Người Phật Tử: Hoa sen trong mỹ thuật truyền thống Việt](https://nguoiphattu.com/tin-tuc/hoa-sen-trong-my-thuat-truyen-thong-viet.d-3477.aspx)
- Đông Hồ prints are made on giấy điệp: giấy dó coated with crushed điệp shell powder. The powder shimmers in sunlight, and the natural pigments produce slightly uneven, soft tones, a marker of genuine Đông Hồ prints. The village itself now sells branded packaging, notebooks and dó-paper postcards. Bắc Ninh province plans a brand identity "Đông Hồ – Hồn Việt trên giấy dó". — [Wikipedia: Đông Hồ painting](https://en.wikipedia.org/wiki/%C4%90%C3%B4ng_H%E1%BB%93_painting), [Tạp chí Công Thương: Làng tranh Đông Hồ & OCOP](https://tapchicongthuong.vn/magazine/emagazine--lang-tranh-dong-ho-trong-dong-chay-ocop-299830.htm), [VinWonders: tranh làng Hồ](https://vinwonders.com/vi/wonderpedia/news/tranh-lang-ho-dong-tranh-dan-gian/)
- Đồ Gia lacquer gift box (2023): built around Yin–Yang, pairing sơn mài lacquer with mother-of-pearl / mica, with a lid structured like a folding screen. This is a contemporary luxury reference for lacquer and inlay. — [Packaging of the World: Đồ Gia Lacquer 2023](https://packagingoftheworld.com/2023/04/do-gia-lacquer-2023-gift-box.html)
- Mộc Truly Huế gift boxes use hand-painted traditional motifs, with lotus tea and mứt inside. This is a reference for hand-drawn heritage packaging. — [Chus.vn: Mộc Truly Huế gift box](https://chus.vn/moc-truly-hues-2023-traditional-gift-box-gift-from-ancient-town-moc-truly-hue/)

### Inferences (tasteful vs kitschy)
**Tasteful:**
- One lotus or cloud line-drawing per view, as a section divider or empty-state mark.
- Giấy dó / điệp paper grain as a very low-opacity background texture, 3–6% noise. Off-white warm paper, around #F4EEE3, rather than pure white.
- Deep lacquer colours (son đỏ/cánh gián brown-red, black lacquer, gold leaf used as hairline rules only) for accents.
- Mother-of-pearl as a subtle iridescent highlight on one hero object, not as a gradient on buttons.
- A single red seal (triện) mark as a signature next to the logo or at the end of the menu. Have its characters drawn or validated by a calligrapher, because fake Hán-Nôm seal text is a common cultural error.

**Kitschy:**
- Dense gold cloud borders on every card, red-and-gold "Tết" palettes year-round, and dragons. A dragon is also an imperial symbol, a poor fit for a humble vegetarian, Buddhist-adjacent tone.
- Stock "Asian" brush fonts for Vietnamese text: most lack Vietnamese marks and read as Chinese or Japanese pastiche.
- Bamboo and conical-hat (nón lá) clip-art.
- Fake Chinese characters.
- Over-saturated Đông Hồ figures used as wallpaper.

For a vegetarian (chay) restaurant, lotus, bodhi leaf and clouds carry Buddhist and pagoda associations that fit naturally. Use them with restraint so they don't read as a temple.

### Gaps
- I found no source specifically on "tường vân" as a digital UI pattern, nor documented do/don't guidelines from a Vietnamese design authority. The tasteful/kitschy guidance is inference.
- No Behance case study of a lacquer or mother-of-pearl web interface was located.
- Seal (triện) conventions for modern Vietnamese brands are unsourced.

---

### Appendix: proof string for the designer's visual check
Run this in each candidate font at 72px, 32px and 16px, at line-heights 1.0, 1.2 and 1.6, in roman, italic and SC:
`ẪỔỰỆẮẰẲẴẶ Ầ Ở Ữ Ự — ầ ẫ ổ ự ệ ắ ẳ ẵ ơ ư đ Đ — "Thực đơn chay thượng hạng · Nhẫn nhục · Hưởng thụ"`
Check that:
- marks don't touch the line above;
- stacked accents sit to the right of the circumflex;
- the hook (ẳ, ổ, ở) is distinct from the acute;
- the horn on ư/ơ doesn't collide with the next letter;
- nothing falls back to a different font.
