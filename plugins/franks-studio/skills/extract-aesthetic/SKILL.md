---
name: extract-aesthetic
description: "Frank's leaner fork of charles-extract-aesthetic: extracts a look from real examples (posts, a board, a site), writes a guide an agent follows to make new pieces, and proves it with a cheap Contrast climb, a forced-choice blind Certify and Frank's own 3-minute check, about 4x fewer tokens and built against the regular, averaged look that gives copies away as AI-made. Use instead of charles-extract-aesthetic to extract, recreate or break down a style."
compatibility: "python3 with Pillow and NumPy for kit/essence.py; ffmpeg for video frames. Google Chrome or Chromium to render pieces made in HTML and to screenshot sites. Proving the essence needs subagents (the Agent tool), and an image model in the session for the look's pictures."
disable-model-invocation: true
---

# Goal

A visual aesthetic extracted from a body of work so it can be recreated later: `STYLE.md`, the guide a fresh agent
follows to make new pieces in the look, on subjects the set never had, that a blind critic can't pick out from the
originals. The guide holds the look's essence, the few decisions that make every piece look like it belongs, named in
the field's own words and measured, and it is climbed round by round until it stops improving. For someone who only
wants to know what the look is and why it works, a breakdown stops at a page with zoomed crops as evidence.

This is a fork of charles-extract-aesthetic with a different proving method (step 7 and
[references/blind-rounds.md](references/blind-rounds.md), "Why this format"). The main finding behind it: copies
looked AI-made because of the method, not the image model. Pieces drawn entirely in code were caught too, always on
regularity, because the guide described the set's average piece. So step 4 writes spreads instead of medians,
records each original's irregularities, and the kit measures regularity.

Why both halves: a description nobody has tested is an opinion ("moody, cinematic lighting" is how generated pictures
end up looking generated), and a copy made without understanding is a costume that has the props and misses the
decisions.

This skill extracts and proves. One poster in a look charles-create-graphics already has is that skill's job, and a
colour critique of one piece is charles-color-analysis'.

`<skill>` is this folder and `<kit>` is `<skill>/kit` (`<kit>/README.md` lists every command). `E` below means
`python3 -I <kit>/essence.py`, written out in full in each command. Work in `essence/<slug>/` in the current project,
or where the person or the project's instructions say: `refs/` (the set), `work/` (sheets, crops, measurements),
`essence.json` (the one data file), `STYLE.md` and its pictures page `PICTURES.md`, `page/`, `rounds/`, `keys/` and
`LOG.md` (one line per decision, with the time).

# Steps

```
What do they want?
├── One piece, one crop or one effect ("is this halftone?", "what grain is this?", "what screen is it?"), even with
│     "recreate it exactly"
│     → THE SPOT CHECK: no set, no search, no agents (below)
├── To make pieces in it, now or later (the skill's main use): extract it, recreate it, a guide, "make my own", a new
│     look for another skill to make
│     → THE FULL RUN: all seven steps
└── Only to know what it is: its name, its effects, why it works ("what's this style called", "break down this vibe")
      → THE BREAKDOWN: steps 1 to 3 done by you alone, with no sub-agents: skip step 2's taggers, checkers and
        critic's reading (they feed the rounds), tag the pieces yourself, and run one zoom and one probe per effect.
        Search until the set has at least 8 pieces. Then the rules as what holds in at least 80% of the set, each
        with its number (step 4, items 1 to 3), then `E check` and `E page`. No STYLE.md and no rounds. Mark the rules "measured,
        not tested", and end by offering the full run
```

**The spot check.** On the piece or crop they gave: `E grid`, then `E zoom` at 6x to 8x where the effect is plainest,
`E probe` on flat tone there (`edge`, `palette` or `ink` when the question is type or colour). Decide inside the
effect's confusable group in [references/effects.md](references/effects.md), never by impression. Answer with the
effect's key, what the crop shows, what you ruled out and by which number, and a recipe with numbers (strength,
size or softness, where it sits). If their guess is wrong, say so first. End by offering the breakdown. Why: one
effect is a measurement, and gathering a set for it costs an hour and answers nothing more.

Why the split: the rounds cost the better part of an hour of agents, and only someone making pieces needs them. For them the
rounds are the point, because they find the decisions nobody sees by looking: first copies that follow every written
rule still look wrong beside the originals.

## Run it in short steps

A full run is many agents, and most of what it costs is agents re-reading their own conversations: an agent reads
everything it has seen again at every step, so one that lives through all the rounds pays for round 1 in every round
after it. A run whose lead agent held all its rounds spent more on that lead than on all its makers and critics.

- **No agent outlives its step.** The study (steps 1 to 6) is one agent. Each round of step 7 is run by a script
  where the session can run one (a workflow): it freezes the guide, launches the makers and critics with their
  prompts word for word, scores, and stops by step 7's rule, and one fresh agent a round climbs. Without one, a fresh round agent does all of it and replies in under 150 words. State lives in files
  (`LOG.md`, `STYLE.md`, `rounds/log.jsonl`), so the next agent reads where the run stands instead of remembering it.
  Why a script: a round agent made about 140 model calls a round to keep books a script keeps for nothing.
- **Wait on disk, never on notifications.** A step waits in Monitor for what its agents leave: a maker's piece, and
  each agent's reply, which `E reply <its output file>` prints once the agent has finished (blind-rounds.md, "A
  round"). Why: a finished agent's notification can reach the session above the one that started it, rounds have
  waited on replies that had already arrived there, and a subagent's Write of a report file can be refused.
- **Time every step** in LOG.md, start and end. A guide written from finished tags has taken 14 minutes, a round with
  makers at high effort 20 to 30, and a round at max about an hour. A step past twice that: look for a stalled agent
  first (blind-rounds.md, "A round"). Never cut a step short to make a time. Why: the times are for planning and for
  seeing a stall, and a step cut short costs a round.
- **Look at the smallest image that answers the question:** the phone copy for layout and hierarchy, a crop for
  texture and small type, a full-size file only to measure. Never open a sheet to check one piece, or an image to see
  that it exists. Why: every image stays in the conversation and is paid for again at every later step.
- **One script, not twenty commands,** for a chore across many files (crops, probes, sheets, renames).
- **Nothing waits for a person until step 7's last phase:** no prompts, logins or approvals before it, and never
  delete a path built from a variable. Why: a run that stops for an answer nobody gives holds its agents for hours.
  The person's page comes after every agent has finished, so nothing is held while it waits.
- **Parallel runs share one usage limit:** give each run one phase's agents at a time, and add runs while the limit
  holds.
- **A usage limit stops every agent at once,** each with its files and conversation intact. Resume each one by
  messaging it rather than starting it again, and plan against the weekly limit as well as the five-hour one. Why: a
  restarted agent pays again for everything it had done, and a batch of runs can spend a week's limit overnight.

## 1. Gather the set

The pieces the person gave are the set. Gather more only while it has fewer than 12, and only by searching for the
look, never by reading one maker's posts.

```
What did they give?
├── Pieces: files, posts, a board or a folder → those pieces. X posts: E fetch <post-url>... --out refs. Other
│     sites: save the full-size files through a browser, or note the gap in LOG.md. A board or folder that mixes
│     looks: keep only the pieces that share one look; split a mixed board into one set per look, do the largest
│     first and list the others in the delivery
├── A creator or an account, to study their own look → the finished pieces on the account's main page, newest and
│     most shared first, at most 30. Never its archive, replies or deleted posts
├── A website or an app → each distinct screen at 1440x900 and 390x844, and site.js's digest of each
│     (references/looking.md, "Websites")
├── A video → a still at every cut (E frames <video> --scenes 0.3 --out refs/frames) and each shot's length
└── One image, or only a look's name ("grainy gradient poster"), for a breakdown or a full run → search for the look (below). A look with a
      history (Swiss style, Bauhaus) takes its canonical pieces from museum collections first, each with its
      source, because a search returns today's copies of it
```

**Fewer than 12 pieces: search for the look.**

1. `E search "<the look's name>" --out work/search/<words>`, then again with the words for what it looks like
   ("blurred sprinter poster"). It searches Cosmos signed out and saves every result at full size, with a sheet.
   Pinterest shows no pins to a script: search it only in a browser the session already has, signed out, and never
   make a script pass for a browser. Why: a site that turns scripts away has said no.
2. Look once at each `sheet.jpg`, and keep only finished pieces in the same look: posters, covers, stamps. Never
   wallpapers, textures, mockups, inspiration packs or photographs that only share a subject.
3. Copy each piece you keep into `refs/`, with its `refs.json` entry from `search.json`.
4. Stop at 12 pieces or 20 minutes, whichever comes first, and write each search in LOG.md with how many pieces it
   gave.

Why search and not the maker: the person wants the look of the pieces in front of them, and a look shows in many
makers' work. A set from many hands also keeps one maker's habits out of the rules. One run read a single maker's
archive for 1 hour 47 minutes, looked at about 2,800 images and added nothing to its 4 pieces.

- 12 to 30 pieces, never fewer than 8 without saying so. Why: an aesthetic is what repeats, and below 8 a rule can't
  be told apart from one piece's subject.
- Full-size files, never feed screenshots: a screenshot halves the resolution and adds the app's compression, which
  measures as grain and blur that aren't in the work.
- Every file goes in `refs/refs.json` (`fetch` writes it; add entries by hand for saved files): file, source, maker,
  date, likes when known, and one line on why it's in the set. `refs/` is git-ignored (`fetch` writes the
  `.gitignore`; write one when saving by hand): the pieces are someone else's work.

## 2. Look at the set, then at every piece

1. **The wall.** `E sheet refs --labels --out work/wall.jpg`. Look once and write in LOG.md the 3 things
   every piece shares and the 3 that change most, before measuring anything. Why: thumbnails show what repeats, and
   a first impression written down early gets tested later instead of quietly confirmed.
2. **The set's numbers.** `E set refs --width 1080 --json work/set.json`. Read across the rows: a column with a
   narrow range is a candidate rule (near-black in all of them, 45 to 60% flat ground). A shared aspect is not: it is
   the test sheet's shape (step 6). Measure at 1080 px wide, the size the critics see: two runs had to measure their
   grain again at 1080 in a climb.
3. **Every piece**, at full size, then every surface that carries texture or small type at 3x to 8x (`grid` to find
   the boxes, then `zoom` and `probe`). Record it in `essence.json` → `pieces`, axis by axis
   ([references/looking.md](references/looking.md) has the axes and how to measure each).
   - An effect is named only from a crop someone looked at. Its `seen` says what the eye sees in the crop, and
     `probe` gives the numbers wherever texture is the question. Why: on a contact sheet, film grain reads as
     halftone and a one-ink print reads as duotone.
   - For each confusable group in [references/effects.md](references/effects.md), record in `checked` what you
     looked for and didn't find.
4. **Where the parts meet, on every original.** Crop at 4x where the type meets the picture and where the light
   meets the ground, and record in `pieces`:
   - what the picture does to the type: crosses it, cuts it, hides part of it, blooms its edges, carries its grain
     into the letters, or nothing;
   - the type's edge rise with `edge`, on a display letter and on a line of the smallest type;
   - the grain inside the letters beside the grain on the ground (`probe --width 1080`).

   Why: in 13 of 16 runs, round 1's critics caught ours by type the picture never touched, and in 11 by light and
   grade. A whole sheet hides both, and a 4x crop shows them. One run's tags called its type "crisp, ungrained" from
   whole sheets, and its round 1 critic caught ours on just that: "pixel-sharp over a soft, grainy photo".
5. **More than 10 pieces:** tag in depth the 12 that span the set (its darkest and palest, each kind of picture, each
   layout), in batches of 6, one tagger agent per batch (it gets looking.md, effects.md, the kit and its pieces).
   Then a fresh checker per batch, whose job is to disprove each tag from the crops and the probe numbers. A tag
   stays only if the checker can't disprove it, and one that says clean, crisp, flat, even or untouched stays only
   when 4x crops of 4 originals show it. Count every rule across all the pieces, from the wall and from crops.
   Why: one agent tagging 30 pieces drifts, and a second look that tries to disprove catches the misreads. Those
   five words are read off whole sheets: one run wrote "every solid and every ramp is clean" after measuring only
   the solids. A rule is a count across the set, which doesn't need every piece tagged in depth.
6. **The critic's reading.** Before any rule, one fresh critic reads 8 to 12 originals that span the set, alone
   (blind-rounds.md, "The critic's reading"). Write its answer in LOG.md. Why: in 8 runs, round 1's same-hand critic
   named the decision the guide had missed ("sharp hairlines always meet grainy, soft-focus light"), and that cost a
   round to learn.

## 3. Name it

- **The look:** the name people in the field use, then what else it's called, then where it comes from (who, where,
  when, and two named works), with each fact from a page you opened (a museum's, the maker's own), never from
  memory. [references/looks.md](references/looks.md) lists common looks by what's visible.
- **Its nearest neighbours:** one or two looks it could be mistaken for, each with the difference you can see.
- **No name fits:** describe it by what it does ("one object alone in a dark field, almost no type"), say it has no
  established name, and never stretch one to fit. Why: the name is what people search and ask for, and a wrong one
  teaches the wrong thing.
- **Each effect** by its key in `<kit>/vocab.json`. One the vocabulary lacks goes in `essence.json` → `terms`, with
  a definition naming a real example and a test you can run at zoom.

## 4. Find the rules: count what every piece does

Write the rules from the tags, the crops of where the parts meet and the critic's reading. No copies come before the
rules (copies made before any rule cost one run 75 minutes): the guide is tested by step 7's Contrast, once it's
written.

1. **Count each decision across the set,** from the tags and the wall, in this order:
   1. the largest type's size and weight;
   2. type spacing (tracking, leading);
   3. ink and colour: the values, how many colours, where the accent repeats;
   4. the picture: kind, crop, camera height and angle, light direction and hardness, depth of field;
   5. empty space, and where the mass sits;
   6. edges, rules and marks;
   7. texture;
   8. the idea;
   9. the words: which facts, which years, whose names, and where they come from. Why: invented words (a fictional
      museum, a year still to come, a dummy barcode) gave ours away in 7 runs.
2. **Keep a decision as a rule** when it holds in at least 80% of the set (count it: "17 of 20"). A decision the
   critic's reading names is counted like any other, and goes in only if it holds. Then delete every rule a good
   designer follows anyway ("the type is legible", "one focal point"): it costs the maker attention and changes
   nothing. Why: the decisions that make a look are the ones a capable model misses, and everything else it already
   knows. One run took a critic's "sheet-wide wear" without counting it, and only 3 of its 12 originals had it.
3. **Write each rule as one line with a number and a why.**
   - Colour: OKLCH and hex with its share.
   - Type: size as a share of the canvas width, tracking in em.
   - Layout: shares and relations ("the subject sits in the lower third; 55% of the canvas is empty ground"),
     never coordinates. Every size, margin and gap is the set's range ("margins 0 to 3% of the width"), never one
     value. Why: one run's 50 px margins gave its pieces away beside the set's 0 to 35.
   - Texture: as a recipe (grain σ 4/255 with clumping 0.6, on the darks only).
   - The picture and its surface (light, colour, grain, texture): also as the words an image model is asked in, which
     go in `PICTURES.md` (step 6).
   - **Every number is a spread, never one value:** the set's range plus how its pieces sit in it ("grain σ 3 to 9;
     most pieces 4 to 6, two at 8 to 9"), written so a maker draws a value from it. Never write the median alone.
     Never calibrate on the piece the critic's reading called least like the rest.
   - **Within a piece, too:** how much a stroke width, a gap, a margin or a texture's strength varies inside one
     original (`E regularity` measures it), so the maker doesn't give every element the same value.

   Why: a rule without a number is read back as an adjective, and a rule with one number is read back as a template.
   Both are how copies come out looking made. The old guide wrote medians, and the critics' top tell in 13 of 16
   runs was "too regular".
4. **The irregularity record.** For every original, list the decisions where the designer's hand varies: a stroke
   that's 40% heavier, a margin that breaks the grid, an off-register edge, a mark that misses, uneven spacing. The
   critic's reading's question 2 seeds it, the 4x crops prove it. In STYLE.md, write each class as a rate and a size
   across the set ("3 of 9 tiles have one stroke about 40% heavier than the rest"), so some pieces get none. Never a
   fixed number per piece: that becomes a new template.
5. **What changes from piece to piece** goes in `variables`, with what decides it (the subject, the idea) and the
   set's full distribution, weighted: say where most pieces sit and where the few outliers go. A variant only one
   original has stays out until the first Certify has passed. Why: one run's variables ran evenly from the set's min
   to its max, and two of its three pieces came out darker than 10 of its 11 originals; the old fix (the middle half
   only) cut off the very variation that made the set look human.
6. **Layouts** are the arrangements 2 or more originals share, each written as relations and ranges. A layout never
   carries an original's coordinates, words or placeholder content. Why: three of ours on one template, or an
   original restaged on a new subject, gave ours away in 8 runs ("the cropped numeral matches d's within 2 px").

## 5. Split essence from subject

Two lists in `essence.json`. `keep` is what stays when the subject changes: the rules, the palette roles, the type,
the texture, the logic of the composition. `swap` is the subject, scene, story, words, names, logos and the specific
picture.

- Test every kept item on the set's two most different pieces. If it doesn't hold on both, it belongs to a subject:
  move it to `swap` or `variables`.
- When the pieces share a kind of idea (each picture a pun on the subject's own world, each poster stating one fact
  its picture proves), write the `moves`: how an idea is found, as steps, with 2 to 3 pieces from the set as
  examples. Why: some looks are decided more by the idea than the surface, and a guide with only surface rules makes
  handsome pieces about nothing.

## 6. Write STYLE.md and the page

- `STYLE.md` is everything a maker reads, with `PICTURES.md` for its pictures. Its sections, and good and bad lines,
  are in [references/write-up.md](references/write-up.md). It stays under 150 lines for the whole run: from the first
  round, a fix that adds a line removes or merges one. Why: a maker given a long guide averages it.
- **`PICTURES.md`, the pictures page,** for a look with a picture (untested until a run uses it): the words an image
  model makes the look's pictures from. Its first line under the title is "The image model makes this look's
  picture.", then:
  - which parts of the picture's surface (the light, the grain, a texture, a treatment) the model makes and which the
    style folder's tools make in code. Where it says nothing, the model makes the plain picture and the tools make
    every treatment. Why: a treatment baked into a picture can't be tuned or removed, so it goes to the model only
    when the rounds show the model's closer to the set;
  - the request, built from step 4's counts of the picture and its surface (write-up.md, "Picture prompts come from
    measurements");
  - the fallback for a session with no image model, no credit or a request refused on 3 tries: the look's found or
    drawn picture, when it has a tool for one.

  Every picture in a round is made from these words alone, and the rounds climb them with STYLE.md, judged
  blind as before. Why: the study learns the look in words, and the words are what ships.
- `STYLE.md` describes the look, never a format: every size and position is a share of the sheet, with no fixed
  sheet, aspect, orientation or medium, so the look carries to any poster, screen or medium. The rounds still make
  pieces at the set's own shape, and STYLE.md names that as the test sheet's shape. Why: a blind critic sorts pieces
  by shape, so ours must match the originals' (blind-rounds.md, "Preparing pieces for a critic").
- Before the first round, STYLE.md answers every tell in blind-rounds.md's "Tells to answer before the first round" that the set
  contradicts, with the set's own numbers, measured on every original at 1080 px wide. Why: critics found those tells
  in the first rounds of every run, and guides that answered them from feed-size tags or from one original were
  still caught on them.
- **A check script** in the style folder measures a rendered piece the way the tags measured the set, and prints a
  PROBLEM line for every number outside the set's range: the grade (the darkest 1%, the median, the chroma of the
  lights), the grain on each surface and inside the letters, the type's edge rise, every size STYLE.md gives, and
  `E regularity` against the originals (texture evenness, repeats, stroke-width and spacing spread). `E screen` runs
  the set's numbers and regularity in one command; the check script adds what only this look has. STYLE.md tells the
  maker to run both before saving. Test it both ways before the first round:
  - every original passes it;
  - the template rendered with the tells left in (crisp type over the picture, one even grain, one value for every
    margin, marks at a steady interval) prints a PROBLEM for each;
  - each texture tool rendered with three seeds puts its marks in three different places.

  Why: a tell a number can catch costs one command, and a critic costs a round. Three runs' round 1 pieces passed
  their checks with 0 PROBLEMs and were caught 3 of 3, and one run's critic caught "the same blotches in the same
  places".
- `E check essence/<slug>`, then `E page essence/<slug>`. Open `page/index.html` and read it as the person will.
  Fix what's wrong in `essence.json` and rebuild, never in the HTML. Why: one data file drives every section, so a
  fix there can't leave two sections disagreeing.

## 7. Prove it: Contrast, Certify, the person

[references/blind-rounds.md](references/blind-rounds.md) has every prompt word for word, the commands, the scoring and
why this format replaced the old one. In short:

1. **Contrast, at most 3 rounds** (2 makers + 1 critic + 1 climb agent a round). Two fresh makers follow the frozen
   guide, each renders 6+ seeds, keeps the one `E cull` ranks first, and clears `E screen`. One contrast critic, told
   which pieces are ours, lists how they differ from 3 originals, only within the run's fixed tell list. A difference
   becomes a fix only when the kit measures it outside the set's range or it shows on both pieces. Stop when nothing
   passes that filter, or after 3 rounds.
2. **Certify, blind** (3 makers + 2 critics). Three fresh makers on the person's own setup (max effort, the best
   image model). `E pairs` builds forced-choice pairs; each critic picks the designer's piece in each pair with a
   confidence, never hearing the word AI. `E certify` scores it: PASS when two valid critics together pick the real
   piece in at most 4 of 6 ours-pairs and are no surer on ours than on their originals-only pairs. FAIL: one more
   Contrast round on what decided the pairs, then Certify once more. A second FAIL still goes to the person.
3. **The person, the final gate** (about 3 minutes). `E human` builds one page: an AI-made? grid with originals mixed
   in, and 8 pairs. Send it, wait for their `human-answers.json`, and score it with `E human --score`. SHIP when they
   flag ours no more often than the originals and pick the real piece in at most 5 of 8 pairs. Otherwise what they
   name becomes one Contrast round, then the page once more. Their verdict ends the run. Why them: blind critics
   catch defects well and predict taste badly, and "doesn't look AI-made" is a judgment about people's eyes.

**A tell that comes back after 2 fixes is a pipeline limit:** change how that part is made (a scanned texture,
hand-traced paths, an image model for the picture, another renderer), never a third rewrite of the rule. Why: fixes in
words for type, light and texture came back in new forms in every run that tried them.

**Is it the image model or the design?** For a look with a made picture, run Certify once with `--swap`: our layout
with a held-out original's picture. Caught as often as ours: the design gives it away. Caught only on ours: the
picture does, so fix PICTURES.md or the model, not STYLE.md.

**What ships** is a guide a phase tested, never the live `STYLE.md` or `PICTURES.md`: the guide frozen for the last
Certify (or the person's last page), plus any later fix marked untested. A run stopped from outside ships the last
frozen guide that was judged.

- **Never edit STYLE.md or PICTURES.md while a maker runs,** never show a maker the refs or your notes (the kit's
  scripts read `refs/` and print numbers; the maker never opens an image there), and never reuse a maker or a critic.
  Why: a maker who saw the refs copies them, and a critic who saw an earlier round isn't blind.

# Never

- **Never copy a reference piece's subject, words, layout or picture, and never give a reference image to an image
  model.** The essence travels as words and numbers, or the result is a copy. The one exception is step 7's swap composite: a
  held-out original's picture under our layout, for one Certify only, never shipped, deleted after scoring.
- **Never put the source's name, signature, logo, watermark, handle or tagline on a piece.** Take the taste, never
  the branding.
- **Never commit or publish the refs, or a page or sheet that shows them.** They stay local, or private to the
  person who asked.
- **Never name an effect you haven't seen in a zoomed crop,** and never state a lineage fact you haven't read in a
  source.
- **Never judge a round yourself in place of a critic or the person,** and never count a VOID critic.

# Deliver

The spot check: the effect's key and the recipe with numbers, what was ruled out and by which number, and one line
offering the breakdown.

The breakdown:
1. Three lines: the look's name (and what else it's called), its essence in one sentence, and its 3 strongest rules.
2. The page: its path, or a private link when the person reviews on another device. Say its rules are measured, not
   tested.
3. One line offering the full run, and what it takes: up to 3 cheap Contrast rounds, one blind Certify, 3 minutes of
   the person's time at the end, and an image model if the look has a picture.

The full run:
1. Three lines: the look's name (and what else it's called), its essence in one sentence, and the 3 rules a copy
   gets wrong.
2. The page: its path, or a private link when the person reviews on another device.
3. The paths of the shipped `STYLE.md` and `PICTURES.md`, and the person's page.
4. One line per Contrast round (what passed the filter, what changed), one per Certify (verdict, ours-pairs called
   right, confidence on ours against originals-only, the swap result if run), and the person's score.
5. What the last critic or the person still says gives ours away, and anything that wasn't checked.
