# KHU RỪNG BIẾT ĐI — production bible
45.000 s · 1920×1080 · 60 fps · 72 BPM · 54 beats · **1 beat = 50 frames** · 2700 frames · original score.
A brand film for **Nature's Way Việt Nam**, nature style. Goal: people gasp, then want to watch it again.

## The idea (read twice)
The brand is called Nature's Way. The film is *nature's way, spoken in Vietnamese.* The Vietnamese language already knows that people are nature:
the body is named with plants — **lá** phổi (lung = "leaf"), **trái** tim (heart = "fruit"), **mạch** máu (blood vessel = "spring/vein of water"), **vân** tay (fingerprint = "wood grain"), **hoa** tay (whorl on a fingertip = "flower") —
and the land is named with the body — **mặt** trời (sun = "face"), **chân** trời (horizon = "foot"), **lưng** đồi, **sườn** núi, **lòng** sông, **cánh** rừng (a stretch of forest = "wing").
We take every pair LITERALLY and make the picture do what the word says. Then the punchline: *Mỗi đứa trẻ là một khu rừng biết đi.* (Every child is a forest that has learned to walk.) A small child made of everything we have seen takes its first steps. Then the name.
Every transformation must make a Vietnamese viewer think "ờ đúng rồi!" half a second before they read the word.

## Five rules of the film
1. **One golden drop** (`Drop` in kit.js, `baton()` in 2D) crosses the whole film and is the baton between shots: dew → sap → light in the blood → heart of the wood → core of the flower → glint in the eye → the accent that falls and turns *mắt* into *mặt* → the sun → heart of the child → the dot under the ệ of Việt. If a shot has no better idea, follow the drop.
2. **One way of growing.** Leaf veins, bronchi, vessels, river delta, twigs all come from the same `grow()` in kit.js. Repeat the same branching silhouette on purpose.
3. **Words are pairs with a colour code**: nature words green (`C.nat`, on light grounds `C.natD`), body words coral (`C.body`/`C.bodyD`), shared words gold (`C.both`/`C.bothD`: mạch, vân). When a pair changes, the shared word does not move; its partner is replaced by a physical action.
4. **Marks are alive.** Vietnamese tone/vowel marks are separate objects here (`sel()` in 2D, `.marks` in 3D). A word slams in on the hit; its marks land 2–5 frames later as little physical things (drop, seed, leaf) with one small bounce. This is our signature; do it in every word, never the same way twice.
5. **54 heartbeats.** 72 BPM is a resting heart. 54 = 1+1+2+3+5+8+13+21. Something must land on EVERY beat in `cues.js`. Light travels from dark (inside the body) to bright (outside).

## Look
Nature documentary macro × monumental type. Real light: warm low sun as key, cool sky as fill, translucency (light THROUGH leaves, petals, arils, wings), wet highlights, shallow depth of field, mist. Rich micro-detail that rewards a pause: veins, pores, fibres, hair, spores. Fully 3D lit scenes; 2D only for type and for the hand-off pictures. Every single frame must work as a poster: one clear subject, strong silhouette, big scale contrast, deliberate empty space.
Palette = `C` in engine.js: night, forest, deep, moss, leaf, sprout, sun, amber, coral, laterite, bark, wood, stone, mist, sky, water, warm + nat/body/both.
Forbidden: recycling logos, hands holding a sprout, globes, golden-spiral overlays, icon hearts ♥, lens-flare sprites, random particles without a job, glitch, neon, HUD, flat vector look, stock "swoosh" ribbons, fades/dissolves as transitions, linear motion, wiggle, any text not in this document. **No logo of the brand, no product shots, no health claims, no numbers.**
Type: Fraunces Soft (organic, swollen like fruit). lower case except the name and the first letter of the sentence. wg 1 (black) at rest; growing = wg 0→1. Pair words are HUGE: em ≥ 280 px on screen, unless noted. Always leave ≥ 60 px margin; never crop a mark, never cover a mark, contrast ≥ 4:1 while it must be read. Each pair must be fully readable for ≥ 0.9 beat.
Motion: anticipation → violent start → long soft settle (`E.oX`, `E.o5`, `spring`). The camera never stops (slow drift in the direction of the next cut). Velocity continues across cuts. Impact ON the beat: the fastest frame is 1–3 frames BEFORE the hit, the landing frame is the hit.
Photosensitivity: whole-frame brightness must not alternate light/dark more than 2 times per second; no fast full-frame stripes; whips get the full shutter and high N.

## Timeline and owners (beats)
| beats | words | module |
|---|---|---|
| 0–4 | lá → lá phổi | a.js |
| 4–7 | trái → trái tim | a.js |
| 7–12 | mạch máu → mạch nước | a.js |
| 12–15 | vân gỗ | b.js |
| 15–17 | vân tay | b.js |
| 17–20 | hoa tay | b.js |
| 20–25 | mắt → mặt → mặt trời | b.js |
| 25–28 | chân trời | c.js |
| 28–33 | lưng đồi · sườn núi · lòng sông · (silence 32.5–33) | c.js |
| 33–41 | cánh rừng | c.js |
| 41–46 | Mỗi đứa trẻ / là một khu rừng / biết đi. | a.js |
| 46–54 | Nature’s Way / Việt Nam | b.js |

### Hand-off pictures (exact; functions in kit.js, e.post at defaults, last ~3 frames of the outgoing and first frame of the incoming shot)
- **H1, beat 12, a→b:** `pool(g)` — still teal water from above, the drop (r 26) touching it at 960,540, no type. Impact is exactly beat 12.0 (b.js).
- **H2, beat 25, b→c:** `dawn(g)` plus the word `trời`: `text(g,'trời',985,330,300,{fill:C.nat})` (left edge x 985, baseline 330, em 300) and `text(g,'mặt',925,330,300,{al:1,fill:C.body})`. In c.js `trời` stays exactly there; at 25.0 `mặt` is replaced by `chân` (same right edge x 925).
- **H3, beat 41, c→a:** `warmMist(g)` — warm mist, the drop (r 14) at 960,640.
- **H4, beat 46, a→b:** `whiteMist(g)` — white mist, the drop (r 16) at 960,700.

---
## a.js — inside the body (0–12) and the child (41–46)
**0–4 lá → lá phổi.** Near-black green air, warm sun BEHIND the leaf, a few motes in the beam.
Leaf = *lá bàng* (sea-almond leaf: narrow at the stalk, broad towards the end) hanging from its stalk, so one leaf already has the outline of a lung lobe. Fine mesh (≈50×90) + textures baked once with `grow()` inside the outline: vein mask, distance-from-stalk along the veins (for travelling light), fine net cells between veins. gT for backlight; veins thicker/darker against the light.
- 0.00 frame one is already a poster: macro, the leaf fills the frame like a landscape, veins like rivers, shallow focus, the golden drop exactly touching the surface. Impact: the blade dips and rebounds, a crown of tiny gold droplets, golden light races outward through the veins; the camera flies backwards with the light front.
- 1.0 the whole leaf hangs in frame; `lá` (green, em ≈ 600) slams in behind it: the leaf overlaps the letters and we see them glow through the blade. The sắc lands late.
- 2.0 the leaf opens like a book: its mirror twin swings out from behind round the shared stalk (0.35 beat, overshoot). Forked stalk with rings between them = windpipe. `lá` shoves left, `phổi` (coral) slams right. It IS a pair of lungs (slightly different lobes, cardiac notch on one side).
- 2.05–3.0 inhale: the blades swell from flat to volume, coral blush spreads from the stalk along the bronchi. 3.0 exhale on the hit: they sink, a cloud of golden pollen is breathed towards the lens and pushes the letters away.
- 3.5–4.0 the golden drop runs down to the leaf tip, falls; the camera falls with it.
**4–7 trái → trái tim.** Dark, one warm rake light, one cool rim.
- 4.0 the drop hits the crown of a hanging **pomegranate (trái lựu)**, gold runs over the skin; the fruit swings (damped pendulum). Waxy red-gold skin with speckles and fine cracks, six-sepal crown. `trái` slams in (green).
- 5.0 "lub": in 0.3 beat the fruit becomes a real heart: the crown's sepals stretch into aorta arch, pulmonary trunk, vena cava; the body leans and loses its symmetry; coronary branches (`grow()` over the surface) race across it. `tim` slams in (coral). 5.35 "dub". Use `heart(b)`-like contraction (twist + squeeze, not uniform scale). No ♥ icon, it must look like fruit AND anatomy.
- 6.0 lub: the skin tears along a seam; inside, packed ruby arils lit from within by the golden drop. 6.35 dub: wider. 6.5–7.0 dive in: translucent arils tumble past the lens.
**7–12 mạch máu → mạch nước.**
- 7.0 the arils flatten into red blood cells; we ride inside a vessel, soft ribbed wall glowing red-orange from behind, hundreds of cells streaming, flow surges on 7, 8, 9 (lub-dub velocity). `mạch` (gold) `máu` (coral) as huge 3D letters ahead in the stream; cells wash around them; we fly past/through them around 8.8.
- 8.0 and 9.0 the vessel forks, the camera banks into one arm, then the other. 9.4–10 it narrows, light ahead.
- 10.0 BIG: we burst out and up: high above, the network is a **river delta** at golden hour, grown by the same `grow()`. Red drains out to the sea, teal water with sun glints takes its place. `mạch` stays, `máu` is washed away, `nước` (green) surfaces. 11.0 the sun's glint sweeps along every channel from the sea to the source.
- 11.4–12.0 vertical dive into one still pool, the drop falls beside us → H1.
**41–46 Mỗi đứa trẻ là một khu rừng biết đi.** The emotional peak; tender, funny, true.
- From H3 the drop lights up inside a chest. 41.0–41.6 around it a small child assembles at speed: roots → feet, trunk-twigs, fern and moss skin, two leaf-lungs breathing, the pomegranate heart beating with the drop in it (visible through an open chest of branches), tiny flowers on the fingertips, a tuft of sprouts as hair, two glossy black seeds as eyes (nothing else on the face; one blink at 43.5). Toddler proportions: head ≈ 1/3.3 of the height, short legs, round belly. A puppet of rigid groups (torso+head, 2×2 arm parts, 2×2 leg parts), joints hidden by leaves; volume from hundreds of overlapping small leaves.
- 42, 43, 44, 45 one wobbly first step per beat, arms out for balance, body swaying, each footfall squashes, and grass and small flowers spring up where the foot was. Heel lands exactly on the beat. Camera low, at the child's eye level, tracking.
- Words, large, beside the child, landing on 41.5 `Mỗi đứa trẻ` · 42.5 `là một khu rừng` · 44.0 `biết đi.` (đứa trẻ bodyD, khu rừng natD, the rest C.forest; em ≈ 130–170). The letters of `biết đi` toddle too: each one rocks from foot to foot.
- 45.5 crouch, then the child jumps for joy straight up out of the frame; the drop slips out and hangs → H4 (background moves from warm to white mist during the scene).

## b.js — grain, finger, flower, eye, sun (12–25) and the name (46–54)
**12–15 vân gỗ.** From H1: at 12.0 the drop hits, ripples run outward and each ripple front HARDENS into a growth ring: water turns to honey-coloured wood from the centre out. Every `RINGS` cue adds one ring with a visible snap while the camera pulls back and slowly turns. `vân` (gold) `gỗ` (green, dark enough to read on wood or framed by pale sapwood) are the knots of this tree: the rings flow around the letters (`sdf()` of the words blended into circles further out). Raking light over real relief: dark latewood edges, pores, medullary rays, radial cracks opening on 13 and 14, bark rim arriving by 14.6.
**15–17 vân tay.** 15.0: the same lines are now the ridges of a giant fingertip pressing against glass. `gỗ` sinks, `tay` (coral) rises, `vân` stays. Rings deform into a whorl with loops, ridge endings and forks, rounded ridges with sweat pores, warm skin with soft subsurface red, raking light. 16.0 the finger presses: ridges flatten and pale where they touch, a ring of moisture spreads; the drop glows at the core.
**17–20 hoa tay.** 17.0 `vân` is thrown out, `hoa` (green) lands, `tay` stays. The whorl BLOOMS: every ridge peels up and splits into petals (vertex morph: petal starts as an arc lying in the ridge ring, ends as a curved translucent petal; the ridge lines stay on it as veins). Layers open on the `BLOOM` cues, outside to inside, golden-angle arrangement, coral → rose → gold core, dew on the petals. The words sit clear of or behind the petals and stay readable 17.2–19. 19–20 dive into the golden core; the ring of stamens becomes radial fibres.
**20–25 mắt → mặt trời.** The best trick of the film: one falling accent turns *eye* into *sun*.
- 20.0 it is an eye: stamens = iris fibres, huge black pupil, wet cornea with a sky reflection, dark limbal ring; amber-green iris with real crypts and collarette. Inside the pupil the word `mắt` (coral, em ≈ 260, centred); **its sắc is the golden drop**, the glint of the eye. Pupil reacts to `HEART` 20, 21; at 21.0–21.35 it blinks: two coral petals close and open.
- 22.0 the accent lets go and falls through the word; 22.5 it lands BELOW as the nặng: `mặt`. Everyone must see this: hold still, clear space, the only moving thing. Splash of light: the pupil ignites from the dot outwards, black → white gold.
- 23.0 `trời` (green) lands; the burning pupil is the sun, the iris fibres its corona; `mặt` has moved to its H2 position. 23–25 pull back: the limbal ring expands into the dark teal sky, the sun sinks onto the horizon, ridges with mist rise from below → H2 (`dawn(g,{land})` can be animated into place; add rays, birds, mist on the way, all gone by 24.9).
**46–54 Nature’s Way / Việt Nam.** White mist, soft daylight, real shadows on a pale ground.
- 46.0 BIG: the drop splits into seeds, one per letter; `Nature’s Way` shoots up from hairline seedlings to full black letters (wg 0→1, from the ground up, staggered in a wave that lands on the beat). Each letter is a material we have seen: wood rings, leaf veins, fingerprint ridges, river, petals, arils, iris fibres, moss/forest… 47.0/48.0 `Việt Nam` the same (coral family). Marks land one by one: the apostrophe is a leaf, the i-dot a ladybird that flies in, the ^ of ê a two-winged seed (hạt chò) spinning down.
- 50.0 BIG: the golden drop falls from above and lands as the nặng under ệ. A wave of calm spreads from it: every letter settles into clean deep green (`C.forest`; Việt Nam in `C.bodyD` or green — whichever is the stronger lockup), the ground is still, small shadows. This is the poster: perfectly spaced, centred, generous margins (Nature’s Way em ≈ 300, Việt Nam em ≈ 170–200).
- 50–53 hold, alive but calm (a breath of wind, one bee, the drop glows with the last heartbeats). 53.0 the dot swells and a second drop buds off, falls out of the bottom of the frame by 53.8 (it is the drop of frame one). The name stays complete until the last frame. The words of the name must live in ONE constant at the top of the scene so they can be changed.

## c.js — the land is a body (25–41). One continuous flight over one world.
**25–28 chân trời.** From H2, in real 3D: the sun on the horizon, a huge misty land. Colossal legs of light (soft volumetric shafts from the clouds, slightly bent at a knee) come walking from the horizon towards us: 25, 26, 27 a foot lands: the ground lights up green, mist is blown outwards in a ring, trees bend. `chân` (coral) is planted next to `trời` (stays) on 25.0. Scale: the legs are kilometres tall; tiny white egrets flush from each footfall.
**28–33 lưng đồi · sườn núi · lòng sông.** The camera drops into the land, low and fast, sun ahead: the land is a sleeping giant and it is breathing. 28.0 `lưng đồi` — tea rows (contour lines) over a real back: shoulder blades, the groove of the spine; it rises and falls. 29.5 `sườn núi` — rice terraces are the ribs of a flank; they spread as it inhales; water steps mirror the sky. 31.0 `lòng sông` — the valley at the waist opens, a river whose light pulses like blood. Words are big solid letters standing in the land (sunlit, shadows falling downhill), body word coral, land word green; we fly past each. 32.0–32.5 the land takes one huge breath in: everything rises. **32.5–33.0 silence: nothing moves but mist**, the camera sinks into warm mist.
**33–41 cánh rừng.** THE image of the film. 33.0 BIG: we shoot up through the mist and the whole forest heaves: the canopy is the upper side of a colossal **wing** and it beats. First we believe it is a forest (trees with real crowns, mist streaming between them, `cánh` `rừng` standing in the canopy, readable 33.3–35.5), then the horizon bends, the far edge breaks into flight feathers made of trees, and by 37.0 we are thrown back far enough to see it all: a bird whose two wings are forests, flying over a sea of cloud towards the sun. Down-strokes start exactly on `FLAP`; tip lags root; mist and leaves stream off the trailing edge; flocks of small birds scatter for scale. 37–40 second phrase: new angle, closer, faster, more joyful. 40–41 it folds its wings and dives past the camera into the mist, leaves swirl, one golden drop is left → H3.

---
## Code contract
Module: `export default async(eng)=>[{b0,b1,N,scene,draw(b,e,s,N){...;return true},overlay?(b,e,s),ov,under}, ...]`; b0/b1 in film beats, contiguous, inside your ranges.
- Everything is a **pure function of b** (frames are rendered out of order by parallel workers): no Math.random/Date/state carried between frames; use `rnd(i)`, `rng(seed)`, `noise1`.
- `draw(b,e,s,N)` runs once per sub-frame s of N: call `e.look(pos,target,fov,{roll,ap,fd,sx,sy,up})`, set `e.light` and `e.post` (both reset to defaults every sub-frame), move things, return true if the 3D scene must be rendered (false = only the 2D canvas `e.g`). `overlay` = 2D type over the 3D (1920×1080 px units), `ov:'sub'` redrawn every sub-frame (motion blur) | `'frame'` once (cheap, for still type) | `false`. `under:true` = you paint `e.ug` (background canvas) behind the 3D. `e.proj(x,y,z)` → pixel position of a world point.
- `e.light` = {dir,soft,key,sky,amb,keyC,skyC,bg,fa,fb (linear fog),hf:[density,y0,falloff] (height mist),zen,glow,sunC (sky model used by `skyDome()`, by fog and by wet reflections),env:1 (reflect sky instead of studio lamps),F:{x,y,z,r,d} (centre/radius covered by shadows — keep r tight)}.
- `e.post` = {bloom,th,vg,ca,gr,flash,flashC,ray,rx,ry,rth,rl (sun shafts from screen point rx,ry)}.
- Materials: `custom({col,gloss,emi,side,uniforms,decl,vdecl,surf,albedo})`; GLSL colours are linear; set `gT` in albedo() for light through thin things; per-instance data with `inst.attr(name,size,fn)` + `vdecl`. Heavy noise: bake it once with `paintTex()`; fbm per pixel per sub-frame is expensive.
- Type: 2D `text/trace/outline/warp/markAt/layout`, 3D `solid(str,em,depth,mat,{al,tr,bevel,markMat})` (letters and marks separate), `glyphGeo(ch,em,depth,op,wg,bevel,part)` for growing letters, `sdf()` for fields around type, `scatter()` for points inside type.
- Read `engine.js`, `kit.js`, `cues.js` before you write. **Do not edit shared files** (engine, kit, cues, film, render, index, glyphs, BIBLE); put your own helpers in files starting with your letter (`a_*.js`). If a shared file has a bug or lacks something you really need, message the director (SendMessage to "main") and work around it meanwhile. Vietnamese strings: copy them from this document; the curly apostrophe is ’.
- Budget: final 1920×1080 frame ≤ 6 s on ONE thread (average ≤ 4 s) at your final N. N: 16–24 calm, 32–48 for whips and fast instanced motion (N may be a function of b). Triangles ≤ ~1.5 M per sub-frame incl. shadows; cull instances behind the camera; low-poly versions far away. Set-up ≤ 40 s per module.

### Render commands (always from way-film/, always with `LP_NUM_THREADS=1`, one render process at a time per agent, files into `stills/<your letter>_*.png`)
`M=a node render.mjs still "0,1,2.05" 960 0 stills/a_x.png` · `M=a node render.mjs strip 1.9 2.4 12 480 6 stills/a_y.png` (motion around a hit) · w=1920 only for final checks of single frames. Keep each command under ~100 s; look at every sheet with Read.

### Work order
1. Block all your scenes roughly end to end (camera, silhouettes, timing on the cues, words) in ≤ 25 minutes; look at a sheet with 2 frames per beat. 2. Then raise each scene to final quality, hardest image first. 3. Then transitions and hand-offs. 4. Then polish: marks, secondary motion, light. Commit nothing; the director does git.

### Checking your work (do it, do not assume)
Sheets at 2–4 frames per beat for the whole module · strips of 10+ frames across every hit: is the landing exactly on the beat, is the motion eased and unbroken? · the hand-off frames against the kit pictures · every word: spelled exactly, marks correct and complete, readable for ≥ 0.9 beat, not cropped · no popping, no black/empty frames, no z-fighting, no console errors · frame time at 1920 for your slowest shot · ask of every sheet: "would a jury stop scrolling here?" If not, change the picture, not the polish.
Final message to the director: what is done, N and seconds/frame per scene, anything unfinished, plain and short.
