# macOS app icon rules (late 2026, Tahoe / macOS 27 era)

Condensed from Apple's HIG (Oct 2026), WWDC25 sessions 220/361, the WWDC26 Icon Composer lab, and icon designers (Flarup, Bjango, Rogue Amoeba). Full research report: "macOS app icon design principles".

## The one-line version
One distinctive, front-facing silhouette on a colored gradient, built from a few filled shapes, that still reads in grayscale at 32 px.

## Why the production rules differ from Apple's
Apple now wants square, unmasked layers with no baked effects, because the system masks them and adds Liquid Glass lighting. The Claude desktop app does neither: it shows the PNG exactly as drawn and does not round corners. So we draw the classic shape, padding and shadow ourselves (the template does this), and keep any glass effect quiet. macOS 27 itself moved to sharper, less translucent icons, so understated is also on-trend.

## Fixed layout (already in assets/icon-template.svg; don't change it)
| Part | Value |
|---|---|
| Canvas | 1024×1024, transparent outside the body |
| Body | 824×824 at (100,100), continuous-corner rounded rect, r = 185.4 (22.5%) |
| Corner | 3 cubic Béziers per corner, not `rx` and not a superellipse |
| Drop shadow | black 50%, dy 12, blur 28 (SVG σ 14), body only |
| Glass | top-light gradient, faint top sheen, thin rim bright at top and faint at bottom |
| Content zone | keep the focal object inside roughly 230..794 on both axes, optically centered |

Nothing may stick out of the body. Since Tahoe every Mac icon is a squircle, and out-of-shape icons look legacy.

## Concept
- Find the one thing the app *does* or *is about*, then pick a concrete object that stands for it (a ledger for a budget, a stopwatch for a timer). Prefer a specific object over an abstract symbol.
- One focal object. Supporting shapes are allowed only if they make the silhouette more recognizable.
- Strip detail until the idea breaks, then add back only what is needed.
- Avoid clichés that every app in the category uses (checkmark for to-do, gear for settings, chat bubble for chat) unless you give them a distinctive twist.
- The silhouette and the background color are what tell the app apart in a Dock full of identical squircles. Make both count.

## Drawing style
- Frontal view, flat-ish. No perspective or realistic 3D objects: they fight the glass look.
- Filled, overlapping shapes, not outlines. Depth comes from stacking shapes with different tints or opacity, with crisp, unfeathered edges.
- Rounded corners on shapes, no hairlines. At 1024, treat ~24 px as the thinnest stroke or gap that should survive; anything thinner disappears by 32 px.
- At most a soft lift under the focal object (the template's `#lift` filter). No bevels, glows, heavy inner shadows or lens flares.
- No text. One mnemonic letter at most, and only if the app's identity really is a letter.
- No photos, screenshots, copies of standard UI controls, or Apple hardware.
- Don't imitate another well-known app's icon (shape and color combo), and don't use a brand's logo the user doesn't own.

## Color
- Colored background (one hue, lighter at top, darker at bottom). Avoid pure white or pure black backgrounds.
- Usually 1 background hue + 1–2 foreground colors. White or near-white foregrounds on a saturated background are the safest high-contrast choice.
- Must hold up on both light and dark Dock/wallpaper. The sheet shows both.
- Grayscale check: the icon must still read by value contrast alone. This also covers color-blind users and macOS tinted/clear modes.
- Pick the hue from the app's own accent color when it has one, so the icon and the window feel like one product.

## Review checklist (use for the sheet critique)
1. One concept, readable in a second at 128 px?
2. Silhouette still recognizable at 32 px, and at least a blob with the right color at 16 px?
3. Grayscale still readable?
4. Works on light and dark backdrops?
5. Nothing thin, tiny, or text-like that turns into mush?
6. Focal object optically centered, with comfortable padding, nothing touching the body edge?
7. Effects quiet: would it still look good with the sheen and lift removed? (It should.)
8. Distinct from famous app icons and from the other concepts on the sheet?
