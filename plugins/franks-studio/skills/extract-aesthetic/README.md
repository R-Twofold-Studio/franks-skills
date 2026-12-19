# extract-aesthetic

Frank's fork of [charles-extract-aesthetic](https://github.com/LemonFace0309/charles-skills) with a leaner, sounder
proving method: a cheap Contrast climb, a forced-choice blind Certify, and your own 3-minute check at the end.

<!-- TODO before it goes public: real output under the title, from a run that passed. Use a section of its essence
     page that shows none of the source's work (a rules card with our crops, or the palette strip and the rounds
     table), about 1,200 px wide and under 400 KB. -->

Give it a set of work you love, and it extracts the aesthetic so you can recreate it: a guide an agent follows to
make new pieces in the look, tested round after round until blind critics can't tell the new pieces from the
originals. It also tells you what the look is called and why it works.

```bash
# part of the franks-studio plugin
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Names the look and every effect on it (is that film grain or halftone? a duotone or a colour grade?), each one
  proven with a zoomed-in crop.
- Measures what makes it work: the colours and how much of each, the type sizes, how much of the canvas is left
  empty, the grain, and where the type meets the picture, zoomed in, at the size people see it. A critic reads the
  originals cold too, and the guide keeps only the decisions most of the pieces share.
- Writes every rule as a spread, records where the designer's hand varies, and measures how regular a piece is, because
  copies look AI-made mostly by being too even.
- Proves it: up to three cheap rounds where a critic compares two new pieces with the originals and only measurable
  differences get fixed; then a blind test where critics pick the designer's piece out of pairs; then a page where you
  decide in about 3 minutes. If you only want to know what a style is called and why it works, it stops before this part, so it's
  quick.

## Try it

```text
/extract-aesthetic these 15 posters by the same designer on X: <links>
/extract-aesthetic what's the aesthetic on this Pinterest board called, and how would I make it myself?
/extract-aesthetic this landing page's style, so I can build my own pages in it
```

## Needs

Python 3 with Pillow and NumPy, and Chrome. ffmpeg if the reference is a video. Proving the guide runs several
rounds of agents, and an image model when the look has a picture, so it takes a while. Naming and measuring alone
is much quicker.

## Pairs with

- **charles-create-graphics** makes posters in the looks it already has. A new look's guide from here can become one
  of them.
- **charles-color-analysis** goes deeper when the colour is the question.

## Credits

Inspiration from [ibelick's extract-taste](https://github.com/ibelick/skills/tree/main/skills/extract-taste) and
[Easya's three steps for AI pictures that don't look AI](https://x.com/Callmeeasya/status/2128324951598129251), plus my own ideas.
