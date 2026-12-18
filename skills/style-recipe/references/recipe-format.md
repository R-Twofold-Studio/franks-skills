# STYLE.md format

Written for an AI that has never seen the references. Every line must be actionable on its own.

```markdown
---
name: <slug>
look: <field name of the look, or "unnamed: <plain description>">
neighbors: <closest look> — <the visible difference>
made-with: <tool, e.g. generate-free-image (HTML/CSS) | model + seed>
test-sheet: <the refs' aspect, e.g. 4:5 portrait>
version: 1
approved: YYYY-MM-DD
---

# <Look name> recipe

## Target
![[approved/<piece>.png]]
Source: [[approved/<piece>.html]]   ← rebuild from this when using the same tool

## References
![[refs/1.png]] ![[refs/2.png]] ![[refs/3.png]]
- 1: <what it contributes>  2: <...>  3: <...>

## Essence (keep on every piece)
- Palette: #0B0B1A ground ~55%, #FF3D7F accent ≤8% on one element only (6 of 6)
- Type: condensed heavy sans, headline 18–24% of width, tracking -0.02em (5 of 6)
- Layout: subject in the lower third; 40–60% empty ground (5 of 6)
- Texture: grain on the ground ≈ <stats grain median>, also inside letters (6 of 6)
- Edges: <edge range from stats>, no drop shadows

## Variables (change per piece)
- Background value: <p25–p75 range>, decided by <the subject's mood>
- Layout A / Layout B: <relations, never coordinates>

## Swap (never copy from refs)
- Subjects, words, names, logos, the specific photos

## Never (Frank's fixes)
- Never drop shadows — Frank: "looks cheap" (round 2)
- Never center the headline — left-aligned at 6–8% margin (round 3)

## Picture prompt (only if a model makes the picture)
<the request in plain words, built from the measured rules: light direction, grain, crop, palette>

## Make a new one
1. Read this file and look at the Target.
2. Pick the Variables for the new subject.
3. Build with <tool>; start from the Target's source when the layout fits.
4. Run `measure.py check <piece> --against stats.json`, fix each PROBLEM.
5. Check every Never line before showing it.
```

## Good and bad lines

| Bad | Good |
|---|---|
| Moody, cinematic lighting | Light from upper left, hard; darkest 1% ≈ 8/255 |
| Bold typography | Headline 20% of width, weight 800, tracking -0.02em |
| Plenty of whitespace | 45–60% of the canvas is empty ground |
| Gritty texture | Grain 3–5 (measure.py) on ground and inside letters |
| Make it pop | Accent #FF3D7F on one element only, ≤8% of area |
