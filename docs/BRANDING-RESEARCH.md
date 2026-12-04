# Branding research: the late-1990s browser look (for Webscape Netfarer)

Written 2026-12-04 for the brand_v1 art (`art/brand_v1/`). Purpose: capture *why*
Netscape Navigator 2-4 (1995-1998) and its peers felt the way they did, so Netfarer,
Tracker and Deskbar can borrow the **era feel** (proportions, bevels, palette families,
animation conventions) while every mark stays our own.

Web pages were read as data only. Facts marked *(memory)* come from period familiarity
rather than a fetched source and should be treated as approximate.

## 1. The throbber

| Fact | Value | Source |
|---|---|---|
| Name origin | Navigator 1.0's big blue "N" grew and shrank ("throbbed") while loading | Wikipedia, *Throbber* |
| Placement | Permanently enabled button at the **far right of the top-most toolbar**; clicking it opened the home site | Mozilla UI spec (1998) |
| Sizes, Communicator 4.x | **30x30** (toolbar "Picture & Text") and **16x16** (picture-only / text-only, or when the Location bar is top-most) | Mozilla UI spec |
| Sizes, Windows strips | 2.x/3.x: **30x30 and 48x48** BMP strips; 4.0: **40x40** | Brasington throbber pages |
| Meteor-shower animation (2.x/3.x era) | about **60x60** in its larger form | Eryn Wells, *netscape meteors* |
| Frame count | Communicator: **38 frames**; spec says do not exceed **40**. Third-party sets of 13, 16 and 37 frames were common | Mozilla UI spec; Brasington |
| Frame rate | **6-10 fps**, low priority, so a single frame may freeze for seconds. **Every frame must look fine on its own** | Mozilla UI spec |
| Idle state | **Frame 0 is the resting frame**. Playback runs 1..N and loops back to 1, skipping 0 | Mozilla UI spec |
| Pacing advice | Users often see only 10-20 frames, so motion must show **within the first 5-8 frames**. A slow 20-frame build-up is wrong | Mozilla UI spec |
| Formats | Win: horizontal BMP strip; Mac: ICL8/ICL4 + ICS8/ICS4 resources (8-bit and 4-bit); Unix: one GIF per frame | Mozilla UI spec |
| Colour | Each platform's own system palette (256 colours, with a 16-colour fallback) | Mozilla UI spec |

What made it work: a **small, dark, deep-space square** in a sunken well, a bright
logo in front, and motion (meteors, stars) in the background, so the logo stays readable
on every frame. Animation was the only "alive" thing in an otherwise static grey window,
which is why it became the symbol of "the Web is working".

## 2. Toolbars, buttons and bevels

- **Navigator 2/3** *(memory)*: a row of large labelled buttons (Back, Forward, Home,
  Reload, Images, Open, Print, Find, Stop): a ~23x21 16-colour picture over a short text
  label, each button raised with a full Windows-95 bevel all the time. Below it the
  **Location:** field and a row of "directory buttons" (What's New, What's Cool...). Throbber
  at the right of the button row, spanning its height.
- **Communicator 4** (1997) *(memory)*: buttons Back, Forward, Reload, Home, Search, Guide,
  Print, Security, Stop. Buttons are **flat until hovered** (bevel appears on hover, sinks on
  press), icons stay in colour. Each toolbar has a **ribbed "grippy" tab** at its left end to
  collapse it. Status bar: padlock, progress meter, "Document: Done" text, plus a small
  component bar at the bottom right.
- **Security cue**: 2.x/3.x showed a **key** (broken when insecure) at the bottom-left,
  4.x a **padlock** *(memory)*.
- **Windows 95 bevel** (the shared vocabulary of all of these): face #C0C0C0; a raised
  control has an outer top-left #FFFFFF, inner top-left #DFDFDF, inner bottom-right #808080,
  outer bottom-right #000000. Sunken fields reverse it (#808080/#000000 at top-left, white
  outside bottom-right). Text fields are white with a 2px sunken edge. *(memory; well known)*
- Layout rhythm: generous labelled buttons (~50-60 px wide at 640x480/800x600), 1-2 px
  separators, small 8-pt sans text (MS Sans Serif on Windows, Helvetica/Chicago on Mac).

## 3. Palette

- **8-bit era colour**: most users ran 256 colours. Netscape popularised the **216-colour
  "browser-safe" cube** (channels 00, 33, 66, 99, CC, FF) to avoid dithering on 8-bit
  displays. Art made for it has stepped ramps and visible **ordered dithering** in gradients.
- Chrome greys: #C0C0C0 face, #808080 shadow, #FFFFFF light, #000000 dark edge;
  title bars navy (#000080) to blue gradients on Win98.
- Brand colours of the era: deep space navy/indigo, electric cyan-blue horizon glow, white
  logo, and small hot accents (gold/orange/red sparks). **Netscape 4's marketing used a teal
  and green family; the user wants Netfarer BLUE** (Beacon navy #003262), which also keeps us
  visually separate.

## 4. Splash and About screens

*(memory)*: a landscape card (~400-480 x 260-300 at 1x) shown while loading: the big logo
artwork on the left or top, the product name in large type, "Version x.y", a block of tiny
legal and licence text, often "Loading..." status text at the bottom. About pages (the
`about:` URL) repeated the logo, version, a long credits/licence list and the legal lines.
The cards were **framed** (a raised bevel or a thin dark line), used a **dark, starry or
gradient field** behind the logo, and set the product name in a **bold serif or extended
sans with a drop shadow or bevel**, the standard "3D type" look of 1996-98.

## 5. Typography

- UI text: small bitmap sans (MS Sans Serif 8 pt, Chicago/Geneva on Mac, Helvetica on
  Unix). **Aliased, 1-bit, crisp**: this is a big part of the feel.
- Marketing type: the company wordmark was custom; product names were set in bold
  serifs or wide sans, often with an embossed/bevelled fill or a soft drop shadow.

## 6. Period peers

- **Internet Explorer 3/4** (1996-97) *(memory)*: the "Coolbar"/rebar, flat toolbar
  buttons that are **grey until hovered, colour on hover**, animated corporate logo at the
  top right as the throbber. IE4 merged into the desktop (Active Desktop, channels).
- **NCSA Mosaic** (1993-95) *(memory)*: the throbber was its logo with a **turning globe**:
  a turning globe as "loading" predates Netscape and is generic web iconography.
- **BeOS R3-R4** (1998) *(memory)*: panel grey **#D8D8D8** (216,216,216) with 1px light and
  dark bevels, **yellow window tabs** (~#FFCB00), black 1px outlines on controls, icons drawn
  in a **3/4 isometric perspective** lit from the top-left at 32x32 and 16x16 in the 256-colour
  BeOS palette, UI font Swis721 (Helvetica-like) and Dutch801 (Times-like). Deskbar: a
  vertical panel at the top right with the Be menu, a replicant tray and a clock; Tracker
  windows with icon and list views. Haiku keeps this look, which is why it suits Netfarer.

## 7. What made it *feel* that way (summary for designers)

1. One animated, glowing thing in a calm grey window (the throbber).
2. Hard, consistent light from the top-left: every control is a little 3D object.
3. Limited, stepped colour with ordered dithering in gradients.
4. Crisp aliased pixels at small sizes; no blur, no translucency.
5. Labelled buttons, generous and literal ("Reload", "Print", "Stop").
6. Deep-space navy as the "Internet" colour, with a bright horizon glow.

For 2027: keep 1-6, but draw a real 2x/4x version of everything (not blurry upscales),
keep dithering as *texture* at large sizes, and use clean anti-aliased edges only at 64 px
and up.

## 8. Deliberately avoided (legal line)

Netscape's names, the **N logo**, the **meteor/comet-shower-over-the-N composition**, the
**ship's wheel** (Navigator component icon) and the **lighthouse** artwork are marks or
copyright of others. brand_v1 does not use or imitate any of them:

- **No N** anywhere. Our letter is a **W** (a bold slab-serif W with a navy outline and
  bevel), generated by Grok from our own description; the prompts never mention Netscape.
- **No meteor shower and no comets** in the brand_v1 throbber. The motion is the globe
  turning, a glint travelling across the W, and a few twinkling stars. (The older
  emblem v3-v5 in `art/emblem` has one comet; brand_v1 drops it on purpose.)
- **No horizon/planet-rising composition** (letter over the edge of a big planet at the
  bottom). Our globe is a whole sphere, centred, with the W standing in front of it.
- **No ship's wheel, lighthouse, sextant or other nautical icon** despite the "-farer"
  name. Note: the older Grok toolbar icon `art/toolbar` "Netfarer" button in the 2026-11
  mockup is a ship; brand_v1 does not use it.
- **No orbit ring around the letter** (that is Internet Explorer's "e" mark).
- No Netscape green/teal palette as the brand colour: ours is Beacon navy + sky blue + gold.
- No "Navigator", "Communicator" or "Netscape" wording; the About mockup carries the
  not-affiliated lines.

## Sources

- Mozilla UI spec, animation (1998): https://www-archive.mozilla.org/docs/reflist/user-interface/visual/animation/
- Wikipedia, Throbber: https://en.wikipedia.org/wiki/Throbber
- Leigh Brasington, throbbers for Netscape 3.x and 4.0: https://www.leighb.com/throbn3.htm
- Eryn Wells, netscape meteors (2023): https://erynwells.me/blog/2023/08/netscape-meteors/
