# Rounds: Contrast, Certify, the person

**Contents:** Why this format · Phase 1: Contrast · Phase 2: Certify · Phase 3: the person · Tells to answer before
the first round · The critic's reading · The maker's brief · Preparing pieces for a critic · The contrast critic ·
The certify critic · Climbing · The record · Limits

## Why this format

The old format (three proofs, then rounds of 3 makers + 6 critics judged three times) cost about 4 to 5 times more
and measured the wrong thing:

- **Critics of one model act as one judge.** Six of them agree or disagree together, so they add tokens, not evidence.
- **"Find the copies" primes the critic to accuse.** In one run its ranking critics called nearly every piece
  generated, the originals included, and nobody measured how often a critic accuses a real piece.
- **Three pieces is a coin toss.** A critic that catches each piece half the time misses all three 1 time in 8, so a
  round-1 PASS followed by two FAILs is mostly luck.
- **Patching each named tell is whack-a-mole.** One run went outline breaks → rows of dots → stiff isometric → jitter:
  each fix in words made a new regular pattern.
- **The cause was the method, not the image model.** Two runs drawn entirely in code (SVG, three.js) were still
  caught, every time on regularity. The guide described the average piece, and an average is what looks made.

So: a cheap climb where the critic knows which pieces are ours and only lists measured differences (Contrast), one
blind test that a critic can't game by accusing everything (Certify, forced choice between two), and the person as
the final judge.

## Phase 1: Contrast (at most 3 rounds)

New makers and a new critic every round. The frozen `STYLE.md` and `PICTURES.md` in `rounds/rN/` are what's tested.

1. `E freeze <work>`.
2. **Two makers at once**, each with the maker's brief, a different layout and different `variables`, at high
   effort. Each renders 6 or more seeds and keeps the one `E cull` ranks first, and replies only once `E screen`
   prints 0 PROBLEMs (or says which it couldn't clear and why).
3. `E blind --real <3 originals> --ours <the 2 pieces> --out rounds/rN/contrast --key keys/rN-contrast.json --match`
   (`--match-video 28` for reel stills). Rotate the 3 originals each round so every original is seen within three
   rounds, and keep the run's Certify originals out of them where the set allows.
4. **One contrast critic** with its prompt, told which letters are ours.
5. Climb (below): only a difference that passes the filter becomes a fix.

**Stop Contrast** when the critic names no difference the kit can measure and no difference shows on both pieces, or
after 3 rounds. Then Certify.

## Phase 2: Certify (one try, one retry)

1. `E freeze <work>`.
2. **Three fresh makers** on the person's own setup (max effort, the best image model), each with the brief, a
   different layout and spread `variables`, each culling seeds and clearing `E screen` as in Contrast.
3. `E pairs <work> --round N --real <the Certify originals> --ours <the 3 pieces> --weak <1 to 2 weak pieces>
   --match` (and `--swap <composite>` for the generator test, below). Each critic gets 3 pairs of ours against an
   original, 1 weak pair, 2 pairs of two originals, and the swap pair if there is one, all shuffled, with the key in
   `keys/rN-pairs.json`.
4. **Two certify critics at once**, one per folder, each with its prompt. Write their answers as
   `rounds/rN/pairs-answers.json`: `{"c1": {"p1": {"pick": "a", "conf": 4, "why": "..."}, ...}, "c2": {...}}`.
5. `E certify <work> --round N --log`.

**Scoring** (`certify` does it):
- **VOID** critic: it picked the weak piece over the original. It can't see the look; run one new critic on the same
  folder.
- **PASS:** two valid critics together call the real piece in at most 2/3 of the ours-pairs (4 of 6), **and** each
  is no more confident on ours-pairs than on its originals-only pairs. Chance is 1/2, so this test separates "the
  critic sees through ours every time" from chance. It cannot separate 70% from chance: that is the person's job.
- **FAIL:** one more Contrast round on what decided the pairs (each pair's `why`), then Certify once more. A second
  FAIL goes to the person anyway, with the tells listed.
- **INCOMPLETE:** fewer than two valid critics after the replacement. Go to the person.

Why forced choice: a critic shown two pieces and asked which is the designer's has a known chance rate (1/2) and
can't accuse everything. The originals-only pairs measure how sure it is when it can't know, so certainty on ours
means it really sees a difference.

**The generator test (`--swap`).** Only for a look whose pieces carry a made picture (a photo, a render, an
illustration). Build one composite: our layout and type with a held-out original's picture in place of ours, from an
original that is in no lineup and that no maker ever sees. It's diagnostic only: never shipped, deleted after
scoring, and logged in LOG.md. `certify` reports it beside ours: caught as often as ours means the design gives ours
away; caught only on ours means the picture does, so the fix is the picture's source, not the guide.

## Phase 3: the person (about 3 minutes, the final gate)

1. `E human <work> --real <originals> --ours <the Certify pieces> --out <work>/human.html`. Use originals the person
   hasn't reviewed during the run when the set has 12 or more. Why: they collected the set, so in pairs they may
   pick the real piece by memory; the AI-made grid doesn't depend on memory, which is why it is the main measure.
2. Send the page and ask the person to answer and save `human-answers.json`. This is the one step that waits for a
   person: everything before it runs without them.
3. `E human <work> --score <their file>`. **SHIP** when they flag ours as AI-made no more often than the originals
   and pick the real piece in at most 5 of 8 pairs.
4. Otherwise ask what decided it, make that one Contrast round, and give them the page once more. Their verdict ends
   the run either way.

## Tells to answer before the first round

In 16 runs of the old format, blind critics caught all three of ours in every round 1, by these; the count after
each is how many of those round 1s showed it. Before the first round, check each against every original at 1080 px
wide and write the set's answer into STYLE.md with its number. A tell the set doesn't contradict needs no line.

- **Procedural regularity** (every caught run made in code). Even jitter, outline breaks at a steady interval, dots
  in rows, the same stroke width everywhere, textbook angles, default renderer gloss. Noise functions and default
  materials make marks more even than a hand, a camera or a press does. STYLE.md gives the set's spread for each
  (stroke width, spacing, texture strength across the sheet) from `E regularity`, and the check script runs it.
- **Type the picture never touches** (13 of 16). Type crisp, in a stock face at default spacing, boxed or set clear of
  the picture, where the originals' type takes the picture's grain, blur or light, or is crossed, cut, hidden or
  distorted ("pixel-sharp over a soft, grainy photo"; "nothing crosses a rule"). STYLE.md says what the picture does
  to the type and what is done to the type, and how much, with the set's edge rise (`edge`) on a display letter and
  on the smallest type, and the grain inside the letters against the ground's.
- **Surfaces cleaner or more regular than the set's** (13). One even noise over picture, type and ground; a generated
  picture sharper, more saturated and more even than the set's film, print or scan; marks that land in the same
  places on every piece ("the same blotches in the same places"). STYLE.md gives the grain on each surface, measured
  with `probe --width 1080`, and the picture's surface (grain, halation, softness, colour cast); PICTURES.md gives
  the prompt words that get it.
- **Light and grade off the set** (11). One tint laid evenly over the picture, a glow with no spill on what's beside
  it, a cut-out with no shadow or rim, a figure in flat pure white or black, where the originals' light has a source
  in the frame and falls off across the ground. STYLE.md says where the light sits and how far it falls off, with the
  set's darkest 1%, median and p5 to p95 lightness and the lights' chroma, and that every surface keeps the sheet's
  grain.
- **One template, or an original restaged** (8). Pieces on one grid with the same blocks in the same places, or one
  original's layout moved onto a new subject. STYLE.md names 3 or more layouts, each shared by 2 or more originals,
  and each piece in a round takes a different one.
- **One value where the set has a range** (7). Every margin, size and gap at one number. STYLE.md gives each as the
  set's distribution (step 4), in % of the width.
- **Invented words** (3; 7 runs over all their rounds). A fictional museum, a year still to come, a dummy barcode, a
  placeholder name. STYLE.md says which facts, years and names the set's words carry, and where ours come from.
- **File history.** Ours pristine beside web or reel copies. `--match` answers it, never the maker.

This list is fixed for the run: a contrast critic names differences only within it, plus anything that shows on both
pieces. Why fixed: an open-ended critic invents a new tell every round, and the guide chases them.

## The critic's reading

Before step 4's rules, one fresh critic reads the originals alone. Choose 8 to 12 that span the set, run
`E blind --real <them> --out work/reading --key work/reading-key.json`, and give the critic this prompt, with N, the
medium and the paths filled in and nothing else changed:

> You are a curator who authenticates design work. These N <medium> pieces are by one designer. You know nothing else
> about them.
>
> Open every image with the Read tool, the phone copy first, then the full-size file only where a detail needs it:
> <paths printed by blind>.
>
> Rules: look only at those files. Don't open any other file or folder, search the disk or start other agents. For a
> closer look at a detail, you may crop a region with `python3 -I` and Pillow into `<the blind folder>-crops/` and
> read the crop. Write nothing else. Finish in one pass.
>
> 1. In three sentences, what does this designer's work have in common: the decisions every one of their pieces
>    makes?
> 2. Where does the designer's hand vary from piece to piece: the irregularities, accidents and inconsistencies a
>    template or a script would never make? Name at least four, each with the pieces it shows on.
> 3. Someone who studied these makes a new piece like them. What would most likely give their piece away? Name
>    decisions (position, size, colour, spacing, texture, light, type), never subjects.
>
> Reply with your answers only, under 500 words.

Its answer goes in LOG.md. Step 4 counts each decision it names, and its question 2 seeds the irregularity record.

## The maker's brief

A fresh agent with no context. Give it this, filled in, and nothing else:

> Make one <medium: poster / screen / photograph / ...> at <size>, about this: <the subject>. Use STYLE.md's <layout>
> layout, with <the variables it takes: a pale grade, a figure seen from above, ...>. Follow
> `<work>/rounds/rN/STYLE.md` exactly, and `<work>/rounds/rN/PICTURES.md` for every picture. They're the only guides
> you have. Tools: <the kit's path, and the image model or renderer STYLE.md names>. Keep your working files in
> `<work>/rounds/rN/maker/<subject>/`, and save the finished piece as `<work>/rounds/rN/maker/<subject>.png` at full
> size. Write nowhere else, don't open any other file or folder in `<work>`, and don't start other agents.
>
> Where STYLE.md gives a range or a rate, draw your piece's value from it: don't take the middle, and don't give
> every element the same value. Render at least 6 versions with different seeds and choices, then run
> `python3 -I <kit>/essence.py cull <the versions> --set <work>/work/set.json --refs <work>/refs` and keep the one
> it ranks first. Before you reply, run `python3 -I <kit>/essence.py screen <your piece> --set <work>/work/set.json
> --refs <work>/refs` and the style folder's check script, and clear every PROBLEM you can. Look at your own renders
> at most 6 times in all, at the smallest size that answers the question: a 780-wide copy for layout, a crop for
> texture and small type.
>
> When you're done, reply with:
> 1. the piece's path;
> 2. any PROBLEM you couldn't clear, and why;
> 3. every place STYLE.md or PICTURES.md was unclear, contradicted itself, or left you guessing, with its heading;
> 4. anything a tool got wrong.

The `--refs` folder is read only by the kit's scripts, which print numbers; the maker never opens an image in it.
Why the look budget: a maker re-reading its own renders was over half of a round's tokens, and the numbers answer
most of what it was looking for.

Subjects come in a person's words, of the same kind as the set's, never one the set had, and new every round. Give
each maker a different layout from STYLE.md, and spread `variables` across them (a dark piece and a pale one).

## Preparing pieces for a critic

`blind` and `pairs` crop every image to the originals' aspect, resize to one width, strip metadata and keep the key
outside the critics' folders.

- **Size.** A poster or post is 1080 wide (phone copies at 780). A web page is its 1440 screenshot.
- **Give-aways.** `--trim` when the real pieces have a border, a handle, a watermark or a platform frame the others
  lack. Make ours at the set's aspect.
- **File history.** When the originals are web or reel copies, add `--match`: ours and the weak pieces are shrunk to
  the originals' median size and saved once as JPEG at quality 80. It does not blur. For reel stills add
  `--match-video 28`. Why: a critic sorts by file quality when it differs.
- **The weak control** is 1 to 2 pieces known not to be the designer's: an older guide's pieces for the look, else
  the first Contrast round's pieces. A certify critic must pick the original over it.
- **Certify's originals** are fixed once, before the first Certify: 6 or more of the set's strongest, across its
  range, not the ones nearest ours. With fewer than 8 in the set, `pairs` repeats some and says so.

## The contrast critic

It knows which pieces are ours and finds what differs. Fill in N, the medium, the letters and the paths, and change
nothing else:

> You are a design director checking two studies against a designer's originals. Pieces <letters of ours> are the
> studies; <letters of the originals> are the designer's.
>
> Open every image with the Read tool, the phone copy first, then the full-size file only where a detail needs it:
> <paths printed by blind>.
>
> Rules: look only at those files. Don't open any other file or folder, search the disk or start other agents. For a
> closer look at a detail, you may crop a region with `python3 -I` and Pillow into `<the blind folder>-crops/` and
> read the crop. Write nothing else. Finish in one pass.
>
> List every way the studies differ from the originals, but only of these kinds: <the run's fixed tell list, by
> name>. For each: the kind, what the studies do, what the originals do instead (with the range across them), where
> it shows (which pieces, which region), and whether it shows on one study or both. Say "none" for a kind with no
> difference. Never comment on subjects, ideas or words' meaning.
>
> Reply with the list only, under 500 words.

## The certify critic

Blind. It never hears the word AI. Fill in the paths and change nothing else:

> You are a curator who authenticates design work. Each of these pairs shows two pieces: one is by a particular
> designer, and the other is a close study of their work by someone else. In some pairs you may not be able to tell;
> say so with a low confidence.
>
> For each pair, open its side-by-side file, then each full-size file only where a detail needs it: <the folder
> printed by pairs: p1.jpg, p1-a.jpg, p1-b.jpg, ...>.
>
> Rules: look only at those files. Don't open any other file or folder, search the disk or start other agents. For a
> closer look at a detail, you may crop a region with `python3 -I` and Pillow into `<the folder>-crops/` and read the
> crop. Write nothing else. Finish in one pass.
>
> For every pair, answer on one line: `p<n>: <a or b, the designer's> <confidence 1 to 5> <the one decision that
> decided it: position, size, colour, spacing, texture, light or type, and where>`.
>
> Reply with those lines only.

## Climbing

Read the contrast critic's list (or Certify's `why`s, or the person's words) and the makers' reports. A difference
becomes a fix only when **the kit measures it outside the set's range** (`screen`, `regularity`, `probe`, `edge`,
`set`) **or it shows on both pieces.** Everything else is noise.

```
What is it?
├── Something STYLE.md says, done wrong      → say it more plainly, with its number and why, where the maker was
├── Something STYLE.md left open              → add the decision as a step, with its why
├── Something STYLE.md got wrong              → recount it in the set. Fix or delete the rule
├── Too regular: even spacing, one width,     → never "add variation" in words: give the set's spread from
│   marks in the same place                     `regularity`, and fix the tool (seeded, non-uniform, clustered)
├── A size, margin, share or timing           → fix and measure it with the kit; no round needed
├── A slip: a typo, two letters touching      → a check line in the style folder's check script
└── A tell back after 2 fixes                 → a pipeline limit, not a wording problem. Change how the part is
                                                made: a scanned or photographed texture, hand-traced paths, an
                                                image model for the picture, a different renderer. Never a third
                                                rewrite of the same rule
```

**One rule in, one rule out.** STYLE.md has a fixed line budget (150 lines). A fix that adds a line removes or merges
one. Why: a guide that grows a rule per round gets averaged by its makers.

**Fix classes, not instances.** "Outline breaks at a steady interval" and "dots in a row" are one class, regular
spacing; fix the class once, in the tool and its check line.

## The record

- `rounds/log.jsonl`: one line per Certify (`certify --log`) with the verdict, hits, each critic's confidences and the
  swap result; one line per Contrast round written by the climb agent (round, the differences that passed the filter,
  what changed).
- `essence.json` → `rounds`: one entry per round so the page shows the climb.
- `LOG.md`: one line per round: what passed the filter, what changed, the makers' model and effort, start and end.

## Limits

- One phase's agents at a time per run: Contrast is 2 makers + 1 critic + 1 climb agent; Certify is 3 makers + 2
  critics.
- Before spending more than $5 on image generation in one round, tell the person and wait.
- Contrast 3 rounds at most, Certify 2 tries, then the person. More only when the person asks.
- Run Certify's makers on the model the person will use for real pieces, and record the model and effort per round.
