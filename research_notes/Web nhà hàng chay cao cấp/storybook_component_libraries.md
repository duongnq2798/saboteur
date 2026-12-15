# Component libraries and public Storybooks as a foundation for restyling Timber · Mộc Bản

Research date: 2026-12-15. Live data was pulled from the GitHub REST API (stars, licence, last push) and the npm registry (latest version, publish date, React peer range) on that date. Token numbers come from source CSS/JSON files where possible. Anything not verified in this session is labelled **[unverified]**.

Timber needs: button, toggle / toggle group (segmented speed control), slider with marks (timeline), collapsible / disclosure (chat/guide panel), dialog / sheet, popover, tooltip, tabs, chips / tag, scroll area, toast, input / textarea, kbd hint, progress.

---

## 1. Candidate libraries: licence, maintenance, React 19 / Next 16, styling model, catalogue, coverage

### Takeaway
Base UI (MUI team, v1 stable since Dec 2025, the shadcn default since July 2026) and React Aria Components (Adobe) are the two strongest unstyled foundations. Both are actively maintained, accept React 19, and are styled with Tailwind or plain CSS. Ark UI is the only headless option with built-in **slider markers**, which suit Timber's timeline. Radix Primitives is still maintained but no longer the shadcn default. Radix Themes, Mantine and HeroUI ship a visual language you would have to fight. Headless UI lacks a slider, tooltip and toast.

### Cited findings — maintenance snapshot (pulled 2026-12-15)
| Library | Licence | GitHub stars | Last push | Latest npm (date) | React peer |
|---|---|---|---|---|---|
| Radix Primitives (`radix-ui`) | MIT | 19,797 | 2026-12-13 | 1.8.4 (2026-12-07) | ^16.8 … ^19.0 |
| Radix Themes (`@radix-ui/themes`) | MIT | 8,933 | 2026-04-11 | 3.3.0 (2026-01-31) | 16.8 … ^19.0 |
| shadcn/ui (`shadcn` CLI) | MIT | 130,660 | 2026-12-10 | 4.24.1 (2026-12-04) | n/a (copies code) |
| React Aria Components (`react-aria-components`, repo adobe/react-spectrum) | Apache-2.0 | 16,139 | 2026-12-15 | 1.23.0 (2026-12-02) | ^16.8 … ^19.0.0-rc.1 |
| Ark UI (`@ark-ui/react`) | MIT | 5,514 | 2026-12-15 | 5.40.3 (2026-12-10) | >=18.0.0 |
| Base UI (`@base-ui/react`) | MIT | 11,648 | 2026-12-15 | 1.9.0 (2026-10-09) | ^17 \|\| ^18 \|\| ^19 |
| Headless UI (`@headlessui/react`) | MIT | 28,866 | 2026-04-13 | 2.2.10 (2026-04-07) | ^18 \|\| ^19 |
| Mantine (`@mantine/core`) | MIT | 32,119 | 2026-12-14 | 9.9.1 (2026-12-10) | ^19.2.0 |
| Park UI (`@park-ui/panda-preset`) | MIT | 2,393 | 2026-12-15 | 0.43.1 (**2024-11-22**) | none listed |
| HeroUI (`@heroui/react`) | Apache-2.0 | 31,436 | 2026-12-15 | 3.2.9 (2026-12-08) | >=19.0.0 |
| Chakra UI (`@chakra-ui/react`) | MIT | 40,796 | 2026-12-15 | (npm query failed) | — |

Sources: GitHub API `https://api.github.com/repos/{owner}/{repo}` for radix-ui/primitives, radix-ui/themes, shadcn-ui/ui, adobe/react-spectrum, chakra-ui/ark, mui/base-ui, tailwindlabs/headlessui, mantinedev/mantine, chakra-ui/park-ui, heroui-inc/heroui, chakra-ui/chakra-ui; npm registry `https://registry.npmjs.org/{pkg}`. Examples: [radix-ui on npm](https://registry.npmjs.org/radix-ui), [@base-ui/react](https://registry.npmjs.org/@base-ui/react), [react-aria-components](https://registry.npmjs.org/react-aria-components), [@ark-ui/react](https://registry.npmjs.org/@ark-ui/react), [@mantine/core](https://registry.npmjs.org/@mantine/core), [@headlessui/react](https://registry.npmjs.org/@headlessui/react), [@heroui/react](https://registry.npmjs.org/@heroui/react), [@park-ui/panda-preset](https://registry.npmjs.org/@park-ui/panda-preset).

Note: the old Base UI package `@base-ui-components/react` stopped at 1.0.0-rc.0 (2025-12-04). The current package is `@base-ui/react` — [npm](https://registry.npmjs.org/@base-ui-components/react).

### Cited findings — positioning and status
- **Base UI** reached v1.0.0 on Dec 11, 2025. It has 35 components: Accordion, Alert Dialog, Autocomplete, Avatar, Button, Checkbox, Checkbox Group, Collapsible, Combobox, Context Menu, Dialog, Drawer, Field, Fieldset, Form, Input, Menu, Menubar, Meter, Navigation Menu, Number Field, OTP Field, Popover, Preview Card, Progress, Radio Group, Scroll Area, Select, Separator, Slider, Switch, Tabs, Toast, Toggle, Toggle Group, Toolbar and Tooltip. Its Tailwind examples are written for Tailwind v4. — [base-ui.com/llms.txt](https://base-ui.com/llms.txt)
- Base UI Slider anatomy is Root / Control / Track / Indicator / Thumb / Value. The docs show no marks or ticks API. — [Base UI slider docs](https://base-ui.com/react/components/slider.md)
- **shadcn/ui** changelog, July 2026: "New projects now use Base UI by default. Radix is still fully supported." The post says the people who built Radix now build Base UI, and that shadcn rebuilt every component for Base UI behind the same abstraction. — [shadcn changelog: Base UI as the Default](https://ui.shadcn.com/docs/changelog/2026-07-base-ui-default)
- Other shadcn changelog entries: React Aria (July 2026), a new Toast built on Base UI primitives (July 2026), and "Blocks for Radix and Base UI" (Feb 2026). The docs have per-primitive pages, for example `/docs/components/radix/slider` and `/docs/components/aria/slider` (both returned HTTP 200). — [shadcn changelog](https://ui.shadcn.com/docs/changelog); [Toast entry](https://ui.shadcn.com/docs/changelog/2026-07-toast)
- shadcn/ui component list includes Badge, Button, Button Group, Collapsible, Dialog, Drawer, Input, Input Group, **Kbd**, Popover, Progress, Scroll Area, Sheet, Slider, Spinner, Tabs, Textarea, Toast, Toggle, Toggle Group and Tooltip, among others. — [ui.shadcn.com/docs/components](https://ui.shadcn.com/docs/components)
- Secondary sources tie the shadcn default change to concerns about Radix maintenance and ownership. One says shadcn's official stance is that existing projects need not migrate, and another advises Radix for existing shadcn projects and Base UI for new design systems. These are secondary blogs; the official shadcn post above is the primary source. — [designrevision.com Radix alternatives](https://designrevision.com/alternatives/radix-ui); [juejin.cn write-up](https://juejin.cn/post/7670135131277213696); [shadcn discussion #9562](https://github.com/shadcn-ui/ui/discussions/9562)
- **React Aria Components** has 1.0 GA release notes and is described as style-free: style it with Tailwind (there is a "Tailwind plugin for all UI states"), plain CSS on `react-aria-*` classes, or `[data-pressed]`-style data attributes. — [react-aria.adobe.com](https://react-aria.adobe.com/)
- React Aria component index (from llms.txt) includes Button, Disclosure, DisclosureGroup, Meter, Modal, Popover, ProgressBar, Sheet, Slider, Tabs, TagGroup, TextField, Toast, ToggleButton, ToggleButtonGroup, Toolbar and Tooltip. There is no ScrollArea. — [react-aria.adobe.com/llms.txt](https://react-aria.adobe.com/llms.txt)
- React Aria Slider anatomy is Slider / SliderOutput / SliderTrack / SliderThumb, with no built-in marks shown. — [react-aria.adobe.com](https://react-aria.adobe.com/)
- **Ark UI** is headless and built on Zag.js state machines for React, Vue, Svelte and Solid. Its 52 components include Collapsible, Dialog, Drawer, Floating Panel, Popover, Progress (Linear and Circular), Scroll Area, Segment Group, Slider, Tabs, Tags Input, Toast, Toggle, Toggle Group and Tooltip. — [ark-ui.com/llms.txt](https://ark-ui.com/llms.txt)
- The Ark Slider docs expose `Slider.MarkerGroup` and `Slider.Marker`, the only built-in timeline-tick anatomy among the headless candidates. — [Ark UI slider docs](https://ark-ui.com/docs/components/slider)
- **Headless UI** (v2.1 on site) covers Button, Checkbox, Combobox, Dialog, Disclosure, Fieldset, Input, Listbox, Menu, Popover, Radio Group, Select, Switch, Tabs, Textarea and Transition. It has no Slider, Tooltip, Toast or Toggle Group. — [headlessui.com](https://headlessui.com/)
- **Radix Themes** Button has sizes 1–4 (default 2) and variants classic, solid, soft, surface, outline and ghost. Radius is none / small / medium / large / full, plus `color` and `highContrast` props. It is a styled system, themed through CSS variables. — [Radix Themes Button](https://www.radix-ui.com/themes/docs/components/button); tokens in [radius.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/styles/tokens/radius.css)
- The Radix Primitives Slider page (v1.5.0 shown) has no marks API. The only "Mark" match on the page was "View as Markdown". — [Radix Slider](https://www.radix-ui.com/primitives/docs/components/slider)
- **Mantine** is styled. Its Button is driven by CSS variables (`--button-height`, `--button-padding-x`, `--button-radius`, `--button-fz`) and the Styles API selectors root / loader / inner / section / label. — [Mantine Button docs](https://mantine.dev/core/button/); [Button.module.css](https://raw.githubusercontent.com/mantinedev/mantine/master/packages/@mantine/core/src/components/Button/Button.module.css)
- **Park UI** is "built with Ark UI and Panda CSS". Its Panda preset was last published 2024-11-22, and park-ui.com did not respond (HTTP 000) on 2026-12-15. — [park-ui README](https://raw.githubusercontent.com/chakra-ui/park-ui/main/README.md); npm data above
- **Polaris React** is deprecated. The npm notice says "Polaris React is deprecated and no longer maintained… use Polaris web components". The last version was 13.9.5 (2025-03-26). — [@shopify/polaris on npm](https://registry.npmjs.org/@shopify/polaris)

### Coverage matrix for Timber's components
Y = built in, ~ = composable or partial, — = absent. Sources: the component lists above. Radix Primitives rows rest on the [Radix docs](https://www.radix-ui.com/primitives) nav; the list was not re-fetched in full this session **[partly unverified]**. Mantine rows come from general Mantine docs knowledge and were not fetched this session **[unverified]**.

| Need | Radix Prim. | shadcn (Base UI default) | Base UI | React Aria | Ark UI | Headless UI | Mantine |
|---|---|---|---|---|---|---|---|
| Button | ~ (Slot) | Y | Y | Y | ~ | Y | Y |
| Toggle / segmented | Y ToggleGroup | Y Toggle Group | Y Toggle Group | Y ToggleButtonGroup | Y Toggle Group + Segment Group | ~ RadioGroup | Y SegmentedControl [unverified] |
| Slider **with marks** | ~ (no marks) | ~ Slider (no marks) | ~ (no marks) | ~ (no marks) | **Y Marker/MarkerGroup** | — | Y `marks` [unverified] |
| Collapsible / disclosure | Y | Y | Y | Y Disclosure | Y | Y Disclosure | Y |
| Dialog / sheet | Y Dialog | Y Dialog/Sheet/Drawer | Y Dialog/Drawer | Y Modal/Sheet | Y Dialog/Drawer | Y Dialog | Y Modal/Drawer |
| Popover | Y | Y | Y | Y | Y | Y | Y |
| Tooltip | Y | Y | Y | Y | Y | — | Y |
| Tabs | Y | Y | Y | Y | Y | Y | Y |
| Chips / tag | — | Y Badge | — (use Toggle) | Y TagGroup | ~ Tags Input | — | Y Chip/Badge [unverified] |
| Scroll area | Y | Y | Y | — | Y | — | Y |
| Toast | Y | Y Toast | Y | Y Toast | Y | — | ~ @mantine/notifications [unverified] |
| Input / textarea | ~ (native) | Y | Y Input/Field | Y TextField | Y Field | Y | Y |
| Kbd | — | **Y Kbd** | — | — | — | — | Y Kbd [unverified] |
| Progress | Y | Y | Y Progress + Meter | Y ProgressBar/Meter | Y Linear/Circular | — | Y |

### Inferences
- React 19: every candidate's peer range includes React 19. Mantine 9 requires **^19.2.0**. Next 16 is assumed to ship React 19.2 [unverified in this session]. All of these are client components, so Timber's UI files need `"use client"`. That is fine for an overlay sitting on an R3F canvas.
- No source claimed explicit "Next 16 certified" status for any library. Compatibility is inferred from the React peer ranges and active 2026 releases.
- Headless UI's last release was April 2026, and its catalogue lacks the slider, tooltip and toast Timber needs, so it is a poor fit.
- Park UI looks stale as a package and depends on Panda CSS, which Timber does not use. Use it only as visual inspiration, if at all.

### Gaps
- No public **Storybook** was found for Radix Primitives (the old `radix-ui-primitives.vercel.app` returns 404), Base UI, or Ark UI (`ark-ui.com/storybook` returns 404). Their docs sites with live demos are the catalogues.
- Chakra UI's npm latest-version query failed, so it is not reported.
- The Mantine and Radix Primitives component lists were not re-fetched in full.

---

## 2. Which public Storybooks / catalogues are the best references for anatomy and spec

### Takeaway
For hard numbers, read **token files**, not Storybooks. The best sources are Adobe Spectrum tokens (heights, edge-to-text padding, radius and focus indicator per size, desktop and mobile), GitHub Primer primitives (control sizes and padding), IBM Carbon (button style page with px/rem tables), and Radix Themes / Mantine source CSS. The best live Storybooks for inspecting states are Carbon, Primer, Spectrum Web Components, the React Aria starter kits, and HeroUI.

### Cited findings — catalogue URLs (HTTP status checked 2026-12-15)
- IBM Carbon React Storybook: https://react.carbondesignsystem.com (200). Carbon's button style page has full px/rem tables. — [Carbon button style](https://carbondesignsystem.com/components/button/style/)
- GitHub Primer React Storybook: https://primer.style/react/storybook/ (200), with the button story at `?path=/story/components-button--default`. — [Primer Button](https://primer.style/product/components/button/)
- Adobe Spectrum Web Components Storybook: https://opensource.adobe.com/spectrum-web-components/storybook/ (200). Token source: `@adobe/spectrum-tokens` `dist/json/variables.json` ([unpkg](https://unpkg.com/@adobe/spectrum-tokens/dist/json/variables.json)).
- React Aria Storybook starter kits, in vanilla CSS and Tailwind. The release notes say they "contain beautifully styled implementations of every available component and includes a working storybook". Live: https://react-aria.adobe.com/react-aria-tailwind-starter/ (200) and https://react-spectrum.adobe.com/react-aria-starter/ (200). — [react-aria llms.txt (v1.0.0 and v1.1.0 release notes)](https://react-aria.adobe.com/llms.txt)
- HeroUI Storybook: https://storybook.heroui.com (200). HeroUI is a styled library, Apache-2.0, React >=19 peer (npm data above).
- Shopify Polaris: the old `storybook.polaris.shopify.com` did not respond (HTTP 000), and Polaris React is deprecated (npm notice above). Archived docs: https://shopify.github.io/polaris-react-archive/ (from the npm deprecation message). Its button CSS is still readable in source. — [Polaris Button.module.css](https://raw.githubusercontent.com/Shopify/polaris/main/polaris-react/src/components/Button/Button.module.css)
- Atlassian Design System: https://atlassian.design/components/button (200). The usage page gives no numeric sizes, only that "There is a compact button for tight spaces". — [Atlassian button usage](https://atlassian.design/components/button/usage)
- GOV.UK Design System: https://design-system.service.gov.uk/components/button/ is a docs catalogue, not a Storybook. It gives guidance only: sentence-case verb labels, ≥4.5:1 contrast for inverse buttons, avoid disabled buttons, `data-prevent-double-click`. No px numbers appear on the page. — [GOV.UK button](https://design-system.service.gov.uk/components/button/)
- Storybook keeps a showcase index of public Storybooks: https://storybook.js.org/showcase (200).

### Which have token tables for button height, padding, font size, radius?
| System | Heights | Padding | Font size | Radius | Focus |
|---|---|---|---|---|---|
| Spectrum (tokens JSON) | Y | Y (edge-to-text, pill) | Y | Y | Y (thickness, gap) |
| Primer (primitives size.json5) | Y | Y (block + inline: condensed/normal/spacious) | — in that file | — | — |
| Carbon (style page) | Y | Y | Y (type tokens) | not stated | Y (`$focus`, 1px inset) |
| Radix Themes (source CSS) | Y | Y | Y | Y | — (not extracted) |
| Mantine (source CSS) | Y | Y | via `--mantine-font-size-*` | via `--mantine-radius-*` | — |
| shadcn (Tailwind classes) | Y | Y | Y | Y | Y |
| Polaris (source CSS) | via `--p-height-*` | via `--p-space-*` | — | `--p-border-radius-200` | `--p-border-width-050` outline |
| Atlassian / GOV.UK | not on fetched pages | — | — | — | — |

### Inferences
- For a designer, the best "anatomy and states" browsing is the Carbon and Primer Storybooks plus the React Aria Tailwind starter Storybook. The starter is closest to Timber's stack (headless + Tailwind).
- For an engineer, the best spec source is the Spectrum tokens JSON. It is the only one that also defines a touch/mobile scale (×1.25), which matters if Timber runs on tablets.

### Gaps
- Atlassian button px values (32 px default and 24 px compact are commonly cited) were **not verified** this session.
- GOV.UK numbers were not on the fetched page. Commonly cited values (19 px font, 2 px bottom shadow, #ffdd00 yellow focus) are **[unverified]**.
- Polaris `--p-height-700/800/900` px values could not be resolved from the token package. They are believed to be 28 / 32 / 36 px **[unverified]**.

---

## 3. How these systems define a button scale (actual numbers)

### Takeaway
The industry converges on a **24 / 32 / 40 / 48 px** height ladder (Spectrum, Carbon, Radix Themes, Primer xsmall–xlarge), with 8–16 px horizontal padding growing with size, 12–18 px label size, and 4–8 px radius. Mantine is the outlier (30 / 36 / 42 / 50 / 60). Focus rings are 2 px (Spectrum: 2 px thick with a 2 px gap) or 3 px translucent (shadcn).

### Cited findings
**Adobe Spectrum** (desktop / mobile) — [spectrum-tokens variables.json](https://unpkg.com/@adobe/spectrum-tokens/dist/json/variables.json)
- Heights: `component-height-75` 24/30, `-100` 32/40, `-200` 40/50, `-300` 48/60 px
- Padding, standard edge-to-text: 75 → 9/11, 100 → 12/15, 200 → 15/19, 300 → 18/22 px
- Padding, pill edge-to-text: 75 → 12/15, 100 → 16/20, 200 → 20/25, 300 → 24/30 px
- Font size: `font-size-75` 12/15, `-100` 14/17, `-200` 16/19, `-300` 18/22 px
- Corner radius: 75 = 3, 100 = 4, 200 = 5, 300 = 6, 500 = 8 px. "medium-size" radii: XS 6, S 7, M 8, L 9, XL 10 px. `corner-radius-full` is stored as 0.5 (a multiplier of height, i.e. a pill).
- Focus indicator: thickness 2 px, gap 2 px. Button minimum width multiplier: 2.25 (min-width = 2.25 × height).

**IBM Carbon** — [Carbon button style](https://carbondesignsystem.com/components/button/style/)
- Heights: XS 24, SM 32, MD 40, LG 48 (productive and expressive), XL 64, 2XL 80 px
- Padding without icon: left 16 px (`$spacing-05`), right 64 px (`$spacing-10`). That asymmetric right padding is Carbon's signature.
- Padding with icon: 16 / 16 px, with 32 px (`$spacing-07`) label-to-icon spacing. Ghost: 16 px, with 8 px icon gap.
- Label: 14 px / 400 (`$body-compact-01`); expressive 16 px / 400 (`$body-compact-02`)
- Focus: `$focus` border plus `$focus-inset` 1 px inset box-shadow. Icons 16 px (expressive 20 px).
- Letter-spacing and radius are not stated (Carbon buttons are square-cornered by convention **[unverified]**).

**GitHub Primer** control tokens — [primer/primitives size.json5](https://raw.githubusercontent.com/primer/primitives/main/src/tokens/functional/size/size.json5)
| Size | Height | paddingBlock | paddingInline condensed / normal / spacious | gap |
|---|---|---|---|---|
| xsmall | 24 | 2 px | 4 / 8 / 12 | 4 |
| small | 28 | 4 | 8 / 12 / 16 | 4 |
| medium | 32 | 6 px | 8 / 12 / 16 | 8 |
| large | 40 | 10 px | 8 / 12 / 16 | 8 |
| xlarge | 48 | 14 px | 8 / 12 / 16 | 8 |

(Values reference `base.size.N`. Reading N as px is an inference from the naming.) The Primer Button page itself gives only qualitative small / medium (default) / large guidance. — [Primer Button](https://primer.style/product/components/button/)

**Radix Themes** — [base-button.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/components/_internal/base-button.css), [button.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/components/button.css), [space.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/styles/tokens/space.css), [radius.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/styles/tokens/radius.css), [typography.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/styles/tokens/typography.css)
| Size | Height | Padding-x | Gap | Font | Letter-spacing | Radius token |
|---|---|---|---|---|---|---|
| 1 | 24 (space-5) | 8 (space-2) | 4 | 12 px | 0.0025em | radius-1 = 3 px × factor |
| 2 (default) | 32 (space-6) | 12 (space-3) | 8 | 14 px | 0 | radius-2 = 4 px × factor |
| 3 | 40 (space-7) | 16 (space-4) | 12 | 16 px | 0 | radius-3 = 6 px × factor |
| 4 | 48 (space-8) | 24 (space-5) | 12 | 18 px | −0.0025em | radius-4 = 8 px × factor |

All values are multiplied by `--scaling`. `--radius-factor` is 0 / 0.75 / 1 / 1.5 / 1.5 + full (9999 px) for none / small / medium / large / full. Spacing scale: 4, 8, 12, 16, 24, 32, 40, 48, 64.

**Mantine** — [Button.module.css](https://raw.githubusercontent.com/mantinedev/mantine/master/packages/@mantine/core/src/components/Button/Button.module.css)
- Heights: xs 30, sm 36 (default), md 42, lg 50, xl 60 px. Compact: 22 / 26 / 30 / 34 / 40 px.
- Padding-x: 14 / 18 / 22 / 26 / 32 px. Compact: 7 / 8 / 10 / 12 / 14 px. Padding is divided by 1.5 on the side that has an icon section.
- Font weight medium, line-height 1. Font size from `--mantine-font-size-sm` by default; radius from `--mantine-radius-default`.

**shadcn/ui** (new-york-v4, Tailwind) — [button.tsx](https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/registry/new-york-v4/ui/button.tsx)
- xs: `h-6` 24 px, `px-2` 8 px, `text-xs` 12 px
- sm: `h-8` 32 px, `px-3` 12 px
- default: `h-9` 36 px, `px-4` 16 px (`px-3` with an icon)
- lg: `h-10` 40 px, `px-6` 24 px
- Icon-only sizes: 24 / 32 / 36 / 40 px squares
- Shared: `rounded-md`, `text-sm` 14 px, `font-medium`, `gap-2` 8 px, 16 px icons
- Focus: `focus-visible:ring-[3px] ring-ring/50` (3 px ring at 50 % opacity) plus border colour. Disabled: `opacity-50`.

**Shopify Polaris** (deprecated) — [Button.module.css](https://raw.githubusercontent.com/Shopify/polaris/main/polaris-react/src/components/Button/Button.module.css)
- Sizes use min-height `--p-height-700`, `-800` and `-900`, with padding-block `--p-space-100`/`150` and padding-inline `--p-space-200`/`300`.
- Radius `--p-border-radius-200`. Focus is an outline of `--p-border-width-050` in `--p-color-border-focus`.
- px values are **[unverified]**: likely 28 / 32 / 36 heights, 4 / 6 block and 8 / 12 inline padding, 8 px radius.

### Inferences
- A defensible Timber scale is **sm 32 / md 40 / lg 48 px** (Spectrum, Carbon and Radix Themes agree). For a luxury-restaurant feel, pair it with more generous horizontal padding than the product systems use: roughly 16 / 24 / 32 px. That is Spectrum's pill padding plus about 33 %; Carbon's 16 px left padding is the floor.
- Serif display labels need slightly more height than sans labels. A 15–16 px label at md with tracking of about +0.02em to +0.06em is an inference from restaurant / editorial convention, not from any cited system. Radix Themes only goes to ±0.0025em.
- Focus ring: follow Spectrum (2 px thick, 2 px offset) in a high-contrast colour against ivory and against the 3D scene. A translucent 3 px ring like shadcn's may vanish over busy 3D backgrounds.

### Gaps
- Spectrum's *component-level* button spec (which tokens the S2 Button binds to, e.g. pill radius for all sizes) was not fetched. The numbers above are global layout tokens.
- Letter-spacing values for Carbon, Primer, Spectrum and Mantine buttons were not found.

---

## 4. Recommendation for Timber and minimal component list

### Takeaway
Use **Base UI (`@base-ui/react`) as the headless foundation, through shadcn/ui's Base UI variant as copy-in scaffolding**, re-themed entirely with Timber's own Tailwind tokens. Add **one Ark UI component (Slider) for the timeline** if built-in markers matter more than a single dependency. Otherwise render marks yourself on a Base UI slider. React Aria Components is the strong runner-up.

### Cited findings supporting the choice
- Base UI is unstyled, MIT, v1 stable since Dec 2025, latest 1.9.0 (2026-10-09), repo pushed 2026-12-15. It covers every Timber need except chips and kbd, and both are trivial. — [base-ui.com/llms.txt](https://base-ui.com/llms.txt); npm/GitHub data above
- shadcn defaults new projects to Base UI and ships Kbd, Toast (Base UI), Toggle Group, Sheet, Scroll Area and Progress as editable source files. — [shadcn changelog](https://ui.shadcn.com/docs/changelog/2026-07-base-ui-default); [components](https://ui.shadcn.com/docs/components)
- Ark Slider has `Slider.Marker` / `Slider.MarkerGroup`. — [Ark slider](https://ark-ui.com/docs/components/slider)
- React Aria has the deepest accessibility and i18n work, including TagGroup for chips, and a Tailwind Storybook starter, but no ScrollArea. — [react-aria llms.txt](https://react-aria.adobe.com/llms.txt)

### Minimal component list and anatomy (Base UI part names where applicable)
1. **Button** — root, icon slot (leading/trailing), label, optional spinner. Sizes sm 32 / md 40 / lg 48. Variants: primary (chocolate brown fill, ivory text), quiet (ivory with brown hairline border), ghost (text only, for chrome over the 3D scene). States: rest, hover, pressed, focus-visible, disabled, loading.
2. **Toggle Group (segmented speed control)** — `ToggleGroup` + `Toggle` items, single-select, with an indicator for the active segment. Needs a visible selected state that does not rely on colour alone (inference from WCAG practice).
3. **Timeline slider** — Base UI `Slider.Root / Control / Track / Indicator / Thumb / Value`, plus custom marks (era ticks and labels) positioned by percentage. Alternatively Ark `Slider.MarkerGroup/Marker`. Needs a value tooltip / `Value` output and keyboard step = one era.
4. **Collapsible (chat/guide panel)** — `Collapsible.Root / Trigger / Panel`, with height animation via CSS variables.
5. **Dialog / Drawer (sheet)** — `Dialog.Root / Trigger / Backdrop / Popup / Title / Description / Close`. Use `Drawer` for the mobile bottom sheet.
6. **Popover** — `Popover.Trigger / Positioner / Popup / Arrow`.
7. **Tooltip** — `Tooltip.Provider` (shared delay), `Trigger / Positioner / Popup`.
8. **Tabs** — `Tabs.List / Tab / Indicator / Panel`.
9. **Chip** — custom: a `Toggle` styled as a pill (selectable), or a static span (informational).
10. **Scroll Area** — `ScrollArea.Root / Viewport / Scrollbar / Thumb`, for the chat log.
11. **Toast** — Base UI Toast (shadcn ships one).
12. **Input / Textarea** — `Field.Root / Label / Control / Description / Error`.
13. **Kbd** — plain `<kbd>` with a token style (shadcn Kbd as a template).
14. **Progress** — `Progress.Root / Track / Indicator / Value`, for 3D asset loading.

### Trade-offs
- **Base UI + shadcn**: the newest primitive layer, with the most momentum and same-team lineage as Radix. Costs: no built-in slider marks, a smaller ecosystem of third-party examples than Radix, and shadcn's default look (36 px buttons, `rounded-md`, sans) must be fully overridden.
- **React Aria Components**: the best accessibility, i18n and touch handling (useful for Vietnamese text and tablets), with a Tailwind starter Storybook to copy from. Costs: Apache-2.0 rather than MIT, a more verbose API, no ScrollArea, and no slider marks.
- **Ark UI**: the only one with slider markers and segment group. Its Zag state machines are robust. Costs: a smaller community (5.5k stars), and its styled sibling Park UI looks stale.
- **Radix Primitives**: stable and familiar, but no longer shadcn's default. Secondary sources report maintenance concerns.
- **Mantine / Radix Themes / HeroUI**: fast to start, but their visual systems (Mantine's 36 px default and radius scale; Radix Themes' accent-colour model) would compete with Timber's restaurant aesthetic. Mantine 9 also pins React ^19.2.

### Gaps
- No benchmark of bundle size per library was gathered.
- Interop of Base UI and Ark on the same page (focus management and portals coexisting) is untested.
- Whether shadcn's Base UI Slider variant adds marks was not checked.
