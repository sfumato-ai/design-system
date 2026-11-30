# Sfumato · design system

Domain in all material: `sfumato.studio` (placeholder; `sfumato.ai` is taken). Every stat and price shown anywhere is a
placeholder. Placeholder imagery: *La Scapigliata*, Leonardo da Vinci, c. 1500–05, public domain, regraded; credit it
wherever it appears.

---

## Decisions (locked 18 Nov 2026)

| | Decision |
|---|---|
| Direction | **Smoke & Signal** (designer C): soft pictures, hard signal. Dark by default |
| Logo | **Ramp** `░▒▓█` mark + Martian Mono wordmark, always one colour |
| Type | Martian Mono (voice: display, labels, every number) + Host Grotesk (reading); kept over Host Grotesk + DM Mono after an A/B |
| Colour | lamp black, smoke greys, bone; one accent, cinnabar |
| Pictures | **Pixel · sfumato colour**: every picture drawn as Bayer dots in the brand pigments, never shown raw (§ 7) |
| Hero | the four Leonardo women: La Belle Ferronnière, Lady with an Ermine, Mona Lisa, Ginevra de' Benci |
| Code | `tokens.css` (tokens + pigments), `site/treat.js` (the picture treatment) |

---

## 1. Strategy and direction

**Positioning.** For the operators who run AI talent, Sfumato renders the same model, set after set, at the speed of
the feed. Not "create your AI influencer": the model already exists; Sfumato is where she gets shot every week without
drifting.

**Who it is for.**

| persona | needs | fears |
|---|---|---|
| Marco, 31, agency owner (buyer). 12 AI models, 6 VAs, chatters | volume per model per week, one roster view, output VAs can run alone | face drift fans notice, a flagged model, a tool that leaks or dies |
| Lea, 24, solo operator (volume). 2 models, learned ComfyUI on Skool | consistent sets without a GPU or node spaghetti, a price per set | rerolling at 3 a.m., plastic skin, credits that produce nothing postable |
| Sam, 28, creative lead (taste) | a look per model that holds across sets, fast picking, exports per platform | the generic AI look, a feed like everyone else's |

**The gap.** Competitors ([Sozee](https://sozee.ai), [The Influencer AI](https://theinfluencer.ai),
[Higgsfield](https://higgsfield.ai), [Fanvue](https://www.fanvue.com)'s own builder) either talk to beginners
("create your own") or sell a hype suite; the DIY stack has quality and no speed. The category looks like spam:
glossy faces, neon, sparkles, countdowns. No brand is quiet, exact and tasteful.

**Personality.** Fluent · exact · nocturnal · discreet.

**The vibe: Smoke & Signal.** Smoke is everything the operator sells: soft light, grain, warm shadow, no hard edges.
Signal is everything the operator works with: mono type, one-pixel rules, status lines, the ramp `░▒▓█`, one red dot.
Never mix them: no UI chrome on pictures, no softness in data.

**Not:** the adult-industry look (lips, peaches, flames, neon pink, "spicy"); AI sparkle (purple gradients, ✨);
agency cliché (black and gold, Lambos); Renaissance pastiche (gilt, Latin, Mona Lisa jokes); loud (countdowns,
exclamation marks).

---

## 2. Logo

**Mark: Ramp.** `░▒▓█` on a 16 × 16 grid: four columns at 25 / 50 / 75 / 100 % density, drawn with a 4 × 4 Bayer
ordered dither so each step is the exact pattern of the block character. The Bayer map is shifted one cell down and
right, so every column ends on row 15 (the mark stands on the baseline) and the ragged edge is at the top and left.

**Wordmark.** `sfumato`, lowercase, Martian Mono 500 at wdth 87.5, tracked −22 units, outlined to paths.

**Lockup.** Mark height = ascender of the *f*; mark bottom = baseline; gap = 0.42 × mark height.

**Rules.**

- Clear space: one mark height on every side.
- Minimum: lockup 16 px tall, mark 16 px.
- Below 96 px use the mark only at multiples of 16 px (16, 32, 48, 64) so every dither cell is a whole pixel.
  Exports follow the same rule: 180 = 30 cells × 6, 1024 = 32 × 32, 408 = 34 × 12.
- Colours: bone `#f4efe7` on lamp `#0d0b09`, or lamp on bone. One colour only. Never cinnabar, never a gradient, never
  outlined, never rotated, never on a photo without a lamp plate behind it.
- SVGs use `shape-rendering="crispEdges"`; in CSS add `image-rendering: pixelated` when scaling bitmaps.

**Files.** `assets/sfumato-mark.svg` (currentColor), `-dark`, `-light`; `sfumato-lockup*.svg`; `favicon.svg` and
16/32/48 PNG; `apple-touch-icon-180.png`; `app-icon-1024.png`; `avatar-408.png`.

---

## 3. Colour

All OKLCH, warm hue 60–80, one accent. Dark is the default theme.

| token | OKLCH | hex | role |
|---|---|---|---|
| lamp-950 | 0.150 0.006 60 | #0d0b09 | bg (dark) |
| lamp-900 | 0.185 0.007 60 | #151210 | surface |
| lamp-850 | 0.225 0.008 60 | #1f1b18 | raised |
| smoke-700 | 0.330 0.009 65 | #393431 | line |
| smoke-600 | 0.450 0.010 65 | #595450 | line-strong; text-muted (light) |
| smoke-500 | 0.600 0.010 70 | #847f7a | text-faint |
| smoke-400 | 0.700 0.010 70 | #a39d98 | text-muted |
| smoke-300 | 0.820 0.010 75 | #c8c3bd | line-strong (light) |
| bone-200 | 0.900 0.012 80 | #e2ddd5 | line (light) |
| bone-100 | 0.955 0.012 80 | #f4efe7 | text (dark); surface (light) |
| bone-50 | 0.982 0.008 80 | #fcf9f3 | bg (light) |
| cinnabar-400 | 0.700 0.175 35 | #f76f4d | accent-text (dark) |
| cinnabar-500 | 0.640 0.205 33 | #ee4b2b | accent: the live dot, the primary button |
| cinnabar-600 | 0.560 0.190 32 | #cc361e | accent-text (light) |

**Contrast (computed, WCAG 2.x).** Dark: text 17.2, muted 7.3, faint 5.0 (4.7 on surface), accent-text 6.9,
lamp-on-cinnabar button 5.3. Light: text 18.7, muted 7.1, faint 4.8, accent-text 4.9. White on cinnabar is 3.5: never
use it for text.

**Usage.** ~58 % lamp, 25 % smoke, 12 % bone, 3 % cinnabar. Red means *live right now* (rendering, new) and *the one
action that spends a render*. One red button per screen.

---

## 4. Type

| role | font | size / line | tracking |
|---|---|---|---|
| display-xl | Martian Mono 500, wdth 87.5 | 96 / 1.0 | −4.5 % |
| display | Martian Mono 500 | 64 / 1.0 | −4 % |
| h1 | Martian Mono 500 | 40 / 1.05 | −3 % |
| h2 | Martian Mono 500 | 28 / 1.15 | −2 % |
| h3 | Host Grotesk 600 | 20 / 1.3 | 0 |
| body-lg | Host Grotesk 400 | 18 / 1.55 | 0 |
| body | Host Grotesk 400 | 15 / 1.55 | 0 |
| data | Martian Mono 400, tabular | 13 / 1.6 | 0 |
| label | Martian Mono 500, caps | 11 / 1.4 | +12 % |

Both from Google Fonts, SIL OFL 1.1. Headlines are mono, short, two lines, with full stops. Anything longer than a line
is sans. Numbers are always mono. No italics, no bold below h3, no caps outside labels, no positive tracking on display.

---

## 5. Space, radii, icons

- **Space:** 4 px base: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128. 8 inside a control, 16 inside a card, 24 between cards,
  96–128 between page sections. Pictures in a grid sit 4 px apart (2 px on phones), like a contact sheet.
- **Radii:** 2 px prints (every picture), 6 px controls, 10 px cards, 22.5 % app icon. Pills only for the dot.
- **Icons:** characters of Martian Mono first (`▦ ▤ ▶ ≡ ↗ ✓ ✕ + / ● ░ ▓`), on the text baseline, in the text colour.
  When no glyph says it: Lucide, 16 px, 1.5 px stroke, outline only, one colour.

---

## 6. Components that carry the brand

- **The ramp bar.** Progress is a solid bone fill whose leading edge dissolves `▓▒░` (24 px of 2 px dither cells).
- **Frame states.** Picked: 2 px text-colour frame. Cut: 28 % opacity, greyscale, a reason in the tag (`✕ hands`).
  Rendering: the frame as the sampler sees it (noise to face) with `▓ 80%`. Queued: dither.
- **The dot.** 7–8 px cinnabar circle: live right now. Steps, never pulses smoothly.
- **Tags on pictures.** One mono tag, bottom-left, on an 82 % lamp plate. Nothing else on a picture.

---

## 7. Imagery

**Every picture the brand shows is drawn, never shown raw.** The treatment is the brand's signature: a picture resolving out of signal, held at the moment it reads.

- **Pixel · sfumato colour (default).** The picture is cut into a grid of cells; each cell is a 4 × 4 Bayer dot pattern whose density is the cell's brightness (5 levels, ordered dither, auto-levels from the 2nd to the 98th percentile) and whose colour is the nearest pigment. Lamp black is the ground, so shadows dissolve into the page.
- **Pigments** (`--pigment-*` in tokens.css): umber `#603e26`, sienna `#a8562e`, ochre `#d6a052`, bone `#f4efe7`, cinnabar `#ee4b2b`, lapis `#3e5ca0`. Cinnabar and lapis are the primaries: they appear only where the painting has red or blue.
- **Cell size:** 4 px CSS for hero and full-bleed pictures, 3 px for grid tiles, 2 px for avatars under 64 px.
- **Code:** `site/treat.js`. `<script src="treat.js">` treats every `img` under `assets/` or marked `data-treat`; `data-raw` opts out. `?v=pixel-bw | ascii-bw | ascii-color` renders the alternatives (for A/B and special uses only).
- **Sources:** public-domain paintings from Leonardo and his circle (`site/assets/CREDITS.md`), each credited. The hero is the four Leonardo women. Never AI-generated people.
- **Motion:** pictures arrive through the resolve: ramp cells `░▒▓█` → coarse dots → the treated picture (§ 8).
- **Framing:** 4:5 master, 9:16 safe inside it; eyes on the top third; head and shoulders or three-quarter.
- **SFW editorial:** clothed, styled, nothing explicit, no suggestive crops.
- **Don't:** a raw painting or photo; mixing treatments on one surface; neon, glow, "AI" sparkle; the treatment on UI, type or the logo.

---

## 8. Motion

- **Smoke eases:** `cubic-bezier(0.22, 1, 0.36, 1)`, 640 ms. Pictures resolve and cross-fade.
- **Signal steps:** `steps(4)`, 120–240 ms. Counters, spinner (`░ ▒ ▓ █`), cursor, the dot.
- Nothing bounces, springs or slides in from off-screen. The logo resolve: noise settles into the ramp (1.8 s), the
  word types in at 70 ms a letter behind a cinnabar cursor that blinks twice and leaves.

---

## 9. Voice

Short, exact, unbothered: a good operator on Discord at 2 a.m. Numbers over adjectives. Never says what the content is
for; never winks.

| say | don't say |
|---|---|
| Same face. Every set. | Create stunning AI influencers in seconds! |
| 24 photos · 3 min · face lock 0.97 | Ultra-realistic, mind-blowing quality |
| Nora's set 0412 is ready. 2 frames cut: hands, drift. | Your content is ready! 🔥🔥 |
| Shoot 24 more | Generate magic ✨ |
| For operators who run AI talent | Make $10k/month with your AI girlfriend |
| Re-shoot 2 | Oops! Something went wrong 😢 |
| SFW preview | Spicy / uncensored / NSFW unlocked |

Sentence case, full stops on headlines, no exclamation marks, no emoji in product copy, digits for numbers, a space
before units (`3 min`). The model is "she" or her name, never "it".
