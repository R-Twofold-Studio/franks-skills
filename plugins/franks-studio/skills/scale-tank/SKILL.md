---
name: scale-tank
description: Models the exterior of any real tank to scale in Blender and proves the accuracy in inches. Use when asked to model, rebuild or check a real tank or armoured vehicle from photos, drawings or data sheets.
disable-model-invocation: true
---

# Scale tank

Turn every photo and drawing into a solved camera, build from the solved 3D points, then grade the model on photos it never used. Exterior only. Welds and rivets stay cheap.

Scripts are in `scripts/` beside this file (`K` below). Work in one folder `T`. Inches, -Y = front, +X = tank's LEFT, Z up, ground Z=0, turret axis at X=Y=0. The .blend is real scale in metres.

Setup: `pip install bpy trimesh rtree scipy opencv-python-headless scikit-image shapely` (add `--break-system-packages` if pip asks).

## Rules that decide accuracy
1. **Never eyeball a major shape.** Every major corner gets a mark and a solved position.
2. **Hold photos out.** Put 2 good photos in `HOLDOUT` before the first solve: different sides of the tank, together showing 5+ hull, 4+ turret and 4+ running-gear marks, the gun and the casting. Never hold out the only view from a direction. The first gap-free solve locks the list; swapping it later voids the PASS. Never tune to them. Keep front, front-quarter, side and rear views in the fit set, or depth is never measured. If a held-out photo shows an error, fix the cause using the fit photos or a published size.
3. **Drawings are often stretched.** Each axis gets its own scale; the solver does this. One scale for both axes has been 6% wrong on an Army plate.
4. **Organic castings need crease marks,** not just outlines. An outline-only fit put the gun-shield ridge far too high on three builds out of three.
5. **One vehicle version.** Check variant, hull type and turret in every photo; reject the rest. Say which later parts a museum vehicle has.
6. **Left and right often differ.** Ports, hatches, stowage, even turret side angles (M24: 20 deg left, 25 deg right). Look at both sides before mirroring. If they differ, use two CENTER points (`port_L`, `port_R` work there), each marked in 2+ photos.
7. **A held-out mark may be dropped only if the feature cannot be seen in that photo.** List it in `DROPPED=[('H1','name','why')]`; check.py prints it and you report it.
8. **Report what is guessed.** No source means "guessed" in the report, not silence.

## Who should run it
Reading marks off photos decides everything, so use the strongest vision model available. In testing a smaller model finished faster but was 2-3 times less accurate.

## Steps
Budget: about 13 minutes plus finding references. Most of the time is yours, not the scripts', so save turns:
- Ask for everything you need in one turn: all grids in one command, all images read in one parallel batch, chained commands (`solve && build && prove`).
- Never wait for a script you can work beside. Start castfit.py in the background, then write build.py while it runs.
- Write spec.py, cast.py and build.py in one go each. Fix by editing lines, not rewriting files.
- Fix several errors per round, then re-run once. Look at images only when you will mark or judge them.

### 1. References (3 min)
Want: a data sheet (sizes, plate angles, wheel/track data), one side drawing or cutaway, and 7+ photos covering front, side, rear, both front quarters, high and low, plus 3+ close-ups of each casting from different sides.
- Good open sources: archive.org technical manuals (PDF + `_djvu.txt` text), AFV Database manual plates, museum walkarounds, Wikimedia Commons (slow down, it rate-limits).
- Commons: the plain `Category:` page and `Special:FilePath/NAME?width=1280` work with a 2.5 s pause; its API refuses quickly.
- Identify yourself honestly when downloading. If a site refuses, skip it. Do not fake a browser or referring page, and skip "restricted" files.
- `python3 K/fetch.py T/refs url url ...` (or a text file, one `url name` per line) downloads in parallel and makes `contact.jpg`. Choose from that one image and list the chosen files with their variant.

### 2. Mark (5 min)
`python3 K/grid.py T/g refs/a.jpg refs/b.jpg refs/a.jpg@500,100,760,300 ...` draws labelled grids for everything at once (`@x0,y0,x1,y1` = a crop, enlarged for you). The labels are ORIGINAL pixels, whatever the zoom: write marks in label numbers. First the whole photos, then crops: four to a sheet (the photo's name is on each) for turret corners, lamps and hubs, and `@x0,y0,x1,y1!` for a full-size picture of each casting view. Marks read off a wide grid were 2-5 in wrong on the turret.
**Do not save time by marking less.** In tests 30% fewer marks made the model 20% less accurate, and 7 photos instead of 10 cost 15%. Use every photo that shows something the others do not, 220+ marks in all, and 150+ more on the casting. Splitting the marking among helper agents was tested too: no faster, twice the tokens.

Write `T/spec.py`:
```python
IMAGES=dict(F='refs/front.jpg', Q='refs/quarter.jpg', H1='refs/museum.jpg')   # key -> file (relative to T)
DRAWINGS=dict(C=('refs/side.png','side'))      # side | right | front | rear | top. Solved as a flat camera with separate axis scales
HOLDOUT=['H1']
POINTS=dict(w1=(40,-50,12), dt=(28,-28,63))    # mirrored points, first guess of the LEFT one; mark as w1_L / w1_R
CENTER=dict(muzzle=(0,-82,76))                 # one-off points; x=0 keeps it on the centre line
TURRET=['tft','port']; GUN=['muzzle','shT']    # parts that turn: each photo gets its own turret yaw and gun elevation
PIVOT=(-25,76)                                 # gun trunnion y,z
MARKS=dict(F=dict(w1_L=(310,402), muzzle=(199,105), tw_L=(277,None)))   # None = only that coordinate is known
PRIORS=[('muzzle.z',76,.3), ('w1.z-w2.z',0,.2), ('(dt.y-db.y)-tan(17)*(dt.z-db.z)',0,.3)]   # (expression, value, sigma)
PUBLISHED=[('length',"dy('HULL_','FENDER_','TRACK_')",178.4,1.5), ('driver plate angle','angle(db_L,dt_L)',17,1.5)]  # check.py rows
OUTLINES=dict(H1={'TURRET_':[(391,28),...], 'SHIELD_':[...]})           # unobstructed silhouette points, by object prefix
CASTINGS=['SHIELD_main']
```
`PUBLISHED` can use landmark names with .x .y .z, `dx dy dz lo('z',..) hi('z',..)` over object prefixes, `angle(a,b)` from vertical, and `contact('TRACK_',pitch=5.5)`. Always include a turret width (or ring + walls), both gun-length rows at 1.5 in tolerance or less, every plate angle, and the running gear sizes. Published length may include lamps, flaps or sandshields, so name the prefixes that stick out. Names made by `gear()` and `side()`: `WHEEL_1_L`, `SPROCKET_main_L`, `IDLER_main_L`, `TRACK_main_L` (a prefix such as `'IDLER_'` spans both sides). Two rows the damage test usually needs: the turret wall centred on the ring axis (`hi('y','TURRET_main')+lo('x','TURRET_main')` = 0 for a round turret), and a running-gear place such as `wheel1_L.y-nose_top_L.y` from the drawing.

Mark these, they pay most: all wheel/sprocket/idler/roller hubs, top and bottom of a tyre of published diameter, every armour plate corner, turret front-plate corners, turret wall edges, base and roof line, ports and hatches, muzzle, casting extremes and gun/sight ports, lamps, tow points, rear boxes. Get 12+ marks per photo, spread in depth.
Centre marks: mark the silhouette top of a dome as an outline point, never as its centre. Cutaway drawings can be part schematic (sprocket, idler and cupola were up to 8 in off in one manual): mark them, then drop what the photos reject.
Mark traps: points hidden behind a fender, a nut on an arm instead of the wheel centre, the wrong corner of a slanted cheek. Skip it if you cannot see it.
Priors that pay most: overall width and length, gun height, ground clearance, tyre diameter, hub heights equal, every plate angle as `dy = tan(angle)*dz`, vertical corners sharing x and y. For a round turret without a bustle only: rear wall = half the turret width. Cap outer plates at half the published width.

### 3. Solve (1 min)
`python3 K/solve.py T` (seconds). Read the residuals:
- Fit images should reach a median of 0.6 in or less, held-out ones about 1 in or less.
- **Read `suspects.png` after every solve, before anything else.** It enlarges each doubtful fit mark: green = your mark, red = where the other photos put it. If red sits on the right feature, move your mark there. If green is right, leave it: another photo or a prior is wrong. If neither, delete it. For points marked in only one photo it shows where to look for them elsewhere: add the mark if you can see the feature, never by copying red blindly. Apply all fixes at once and solve again; twice is normal.
- Same point off in 3 photos: bad prior or a real difference between vehicles.
- `COVERAGE GAP`: add a photo from that direction before going on.
- `LOOSE POINTS`: nobody has measured these. Mark them in another photo, or add a prior only if you have a real source for it, never just to silence the line. Do this until 3 or fewer are left.
- `PRIOR PULLED`: the photos disagree with a published size. Find out which source is wrong.
Details seen in one photo: `S=solve.load(T); S.ray('F',(px,py),plane_point,normal)` gives the 3D point on a known plate. Use it for doors, hatches, hinges, handles, grilles.

### 3b. Vote (optional, biggest gain for a shaky first solve)
Two more people or agents mark the same photos without seeing your marks, and their solved points vote on yours.
1. Give each one the fit photos (never the held-out ones), the axes, the published sizes, and your point NAMES with a one-line meaning each. Never your coordinates or marks. Each returns a `solve.json`. They do not build anything.
2. In spec.py: `VOTES=['vote1/solve.json','vote2/solve.json']`, then solve again. A point counts only when the voters agree within 1.5 in, so a bad voter is ignored. Use exactly two: with more, all of them must agree.
3. Read the `VOTES used for` line. Under 10 points used means the voters do not match each other: check names and axes. An ignored point is one that people read differently, so look at it again yourself.
Also give the published length, width and gun height a sigma of 0.3 or less, or the extra points outvote them.
Measured on the M3A1 with photos no builder had seen: weak first solves improved about 0.4 in on average, good ones about 0.04 in. Tested and dropped because they did not help: fitting to raw photo edges, neural depth, generative 3D, pooling everyone's raw clicks, and refitting with the held-out photos.

### 4. Castings (1 min of yours)
For the mantlet, and any cast turret or nose, write `T/cast.py` and run `python3 K/castfit.py T` in the background (15-30 seconds: four quick starts, then a fine finish of the best):
```python
PART='gun'        # moves with the gun ('turret' or 'hull' for other castings)
PRIMS=[           # first is the dome, then what is blended on. (start, allowed change); leave out what you do not know
 ('dome','dome',dict(a=(10.5,.6),bu=(9,.5),bd=(9,.5),zc=(76,.3),f0=(30,.8),d=(5,1))),        # half width, up, down, centre z, base forward of axis, bulge
 ('nose','block',dict(w=(4.3,.5),zt=(76,.6),zb=(68,.5),f=(37.5,1),s=(.2,.1),k=(.4,.2))),     # slab with a round arch on top: half width, arch centre z, flat bottom z, front face, slope, fillet
 ('sight','boss',dict(xc=(5.8,.4),zc=(76,.4),rad=(1.3,.2))), ('mg','scoop',dict(xc=(-5,.4),zc=(76,.4),rad=(1.6,.3)))]   # scoop = a hole or groove; close a port with a cyl() plug and put its landmark on the plug
RIM=dict(r0=(30,.6),rt=(.1,.08),c4=(.5,.6))   # rim plane, lean, and dips at the sides and top
CAM=dict(CU1=(25,-5)); IMAGES=dict(CU1='refs/closeup.jpg')   # close-ups not in spec.py: yaw 0 = straight in front, +90 = tank's left side; pitch + = from above
MARKS=dict(CU1={'out':[...],'rim':[...],'crease:nose':[...],'edge:nose':[...],'pt:sight':(x,y)})
THICK=2.0
```
- **First primitive comes from the side profile.** Bowl or ball: `dome`. Same profile across a wide mantlet: `loaf` (half width a, height bu above and bd below the ridge zc, depth d, `edge:` = ridge line, `low:` = lower front edge). Then add `block`, `tube` (gun snout, sight barrel), `boss`, `scoop`. All parameters are listed in `DEF` at the top of castfit.py.
- `out` silhouette, `rim` the rim edge where seen inside the silhouette, `crease:X` the valley round X, `edge:X` the rounded front edge of a block, `pt:X` a port centre.
- Use 6+ views: near front, BOTH quarters or one quarter plus a close-up, one true side profile (a turret cutaway counts). Every primitive needs crease, edge or pt marks in 2+ views, and one of them must be a quarter view, or its depth is invented. 150+ marks in all, 8-20 points per list. Read castings off full-size crops (`!`). If a view fits badly, fix its marks; do not drop the only side profile. `CAST COVERAGE` must say ok: anything else blocks the PASS. In a wide fillet click the darkest middle of the valley, not the shine line.
- Look at `cast_overlay.png` once: green marks must sit on the red creases, yellow edges and magenta rim. Aim for 0.25 in or less on every list. Above 0.5 in, the primitive list is wrong: look at the photo again for where each bump starts and ENDS, and add a block, tube, boss or scoop.
- **Size and place are corrected for you.** The `PLACE` line compares the fit with the solved cameras and shifts the mesh in scale, height and front-to-back (front-to-back needs a solved side view or side drawing: mark the casting in one). Do not shift it again by hand in build.py. Put the casting's silhouette in `OUTLINES` for 2+ fit photos and 1 held-out photo; check.py is the real proof.
- Load it with `add('SHIELD_main',casting('cast.npz'),0)`; `snap('cast.npz','top')` and `snap('cast.npz',(x,z))` give landmark points on it.

### 5. Build (3 min)
Type only what is special about this tank: hull, turret, doors. Everything that is the same on most tanks is one line:
```python
zw=gear(P,dict(names=['wheel1',...],tire=1.3,spokes=5),R=10,w=5.4,links=66,track_w=11.6,xc=36.5, sprocket=dict(teeth=14,pr=12.28,gap=10.5,hub_r=5),
        idler=dict(R=15,w=5.4,ground=True), rollers=dict(names=['roller1',...],r=3.3,w=5.2))      # wheels, sprocket, idler, rollers, track AND their landmarks
bogie(1,P['wheel1'][1],P['wheel2'][1],zw,pivot_z)                                                  # volute-spring bogie; returns the pivot-nut point
add('TURRET_aagun',aagun(x,y,z,cal=30,post=10)); side('FITTING_guard',lampguard(x,y,z,floor_z)); add('HULL_grille',grille(x0,x1,y0,y1,z))
base,whip=antenna(x,y,z); side('FITTING_can',can(x,y,z0,z1)); side('HULL_riv',rivets(a,b,14,(1,0,0)))
```
Then look in the closer worked example for the part you are missing, rather than reading all of it.
One `T/build.py`, no typed-in positions: read them from the solve.
```python
import sys; sys.path.insert(0,K); from parts import *; import solve; S=solve.load('.'); P=S.P; reset()
```
`parts.py` has the shapes, so use it before writing geometry: `hull(points)` and `planes()` for armour boxes, `loft`, `plate` for bent sheet, `horseshoe` turret, `wheel`, `sprocket`, `belt`/`track`, `barrel`, `casting`, `lamp`, `clevis`, `door`, `port`, `periscope`, `skirt`, `eye`, `near` (snap a point to a plate and get its normal), `weld`, plus all of `tanklib.py` (`box ext lathe cyl ring rod tube rivet put handle orient`). `add(name,geometry)`, `side()` makes the _L/_R pair, `lr()`/`c1()` record landmarks, `finish()` fixes shading, checks landmarks and saves.
- Two overlapping faces in the same plane render black: offset one by 0.05 in.
- Object names start with HULL_ FENDER_ TURRET_ SHIELD_ GUN_ SPROCKET_ IDLER_ WHEEL_ ROLLER_ BOGIE_ TRACK_ FITTING_.
- Landmark names = your spec names (`_L`/`_R`), placed on the BUILT geometry, never copied from the solve.
- Free proof of the running gear: the printed track path must equal links x pitch within 1%. If not, a wheel, sprocket or idler position is wrong (usually the idler or sprocket, which a drawing may show schematically). Belt radius = tyre radius + half shoe; for the sprocket use the pitch radius.
- Hub height = tyre radius + shoe thickness. Use it to check the solve.
- Main shapes first, then doors, hatches, grilles, lamps, stowage, tools. Rivets with `put(rivet(),points,normal)`, welds with `weld()`.

### 6. Prove (1-2 min a round)
`python3 T/build.py && python3 K/prove.py T` is one round (about 30 s). It does all of this from one load:
- **Check:** re-solves each photo from the model and prints misses in inches. `cannot be trusted` lines mean the proof is missing, whatever the score says: fix each one with more marks or photos. Target line: PASS (held-out median 0.75 in or less, 90% within 2.5 in, outlines 0.75 in or less, every published size in tolerance).
- **Damage test:** breaks the model on purpose six ways. Any "MISSED" line means the check is blind there: add marks or published rows before trusting the score.
- **`proof_photos.png`:** the model's red edges on the held-out photos and the worst fit photo. Name more photos with `prove.py T Q,S`. This finds shape errors that numbers miss.
- **`proof_views.png`:** four renders plus the casting close up, for broken faces and casting shape.
Read both images in one turn. Fix the biggest error first. Two rounds is normal; stop when the next fix is under 0.3 in. To look closer at one thing: `overlay.py T KEY 1400 x0,y0,x1,y1`, or `view.py T/tank.blend out.png --views q1 --only TURRET_`.

## Worked examples
`references/m3a1-stuart/` (round turret, bowl mantlet, bogies) and `references/m24-chaffee/` (sloped hull, wide mantlet, torsion bars): each has the spec.py, cast.py and build.py that passed. Copy their structure and helpers (bogies, grilles, idler arm, cupola), never their numbers for another tank.

## Saved tanks
Tanks that passed are kept in `tanks/` at the top of Frank's `franks-skills` GitHub repo (`STORE` below), never inside this skill: the installed copy is replaced on every update. Use a copy of the repo you can already reach; do not stop the build to get one.
- **Before step 1**, if `STORE` is reachable: `python3 K/archive.py list STORE`. If this tank is already there, tell Frank, with its score and whether an older version of the skill made it.
- **After a PASS:** `python3 K/archive.py save T STORE "M24 Chaffee"`. It refuses a tank that did not pass or changed since the last check. It keeps the scripts, the render, the score, links to the photos and a fingerprint of this skill, and rewrites the log `STORE/README.md`. Add any photo link it says is missing.
- The repo is public. Never add the reference photos or `proof_photos.png` (it contains them). Ask Frank before committing or pushing.
- No repo within reach: save to `T/tanks` instead, zip it and send it to him.
- Always send him `tank.blend` too. It is not in the archive.
- Saved tanks are a record, not worked examples. Never copy numbers from one. Call one marked "older version" that whenever you show it.

## Report
Give: the PASS line with held-out median and 90% figures, casting error, published sizes that fail, which version was modelled, what is guessed, and what was not checked. Do not call it "completely accurate"; give the number.
