# 3D maker (Blender bpy, Cycles on CPU): preferred look for all Shorts

Setup: `sh ../maker/setup.sh; pip install --break-system-packages -q bpy==5.3.0` (needs Python 3.13; 5.3.1 crashed with "Bus error" on 31 December 2026).
- `kit.py`: building blocks. box (limits, bevel), ball, rod (limb), furball, strands (grass, hair), mat (procedural material: two colours, bump, stretch, sheen, coat, emit), area/sun lights, picture + screen, group, show.
- `scene.py`: full example (cinema under a doghouse) with `person(name, pose)`, dog, chairs, garden, day and night, camera presets and `state(...)`, which sets everything for one frame.
- `film.py`: story lines, voice, sounds, and `st(t)`: time -> state. Equal states are rendered once. `video.py`: adds slow zoom, captions, hook and sound.

For a new story make a new folder: copy the four files, build NEW sets and characters, change `L`, `HOOK`, `SLUG`, `times`, `st`.

Timing on 2 cores: 810x1440 with 7 samples plus denoising is about 20 s per picture. Keep a Short to 60-110 unique pictures (20-35 min): move in steps of 1/8 to 1/12 s, hold still pictures and let the 2D zoom carry them.
- First render 3-5 test pictures small (width 400) and LOOK at them: framing (subject fully in view), light, faces, floating or overlapping things.
- Run `film.py frames` in the background and wait with foreground sleeps; it resumes where it stopped.
- People: use `people.py`, realistic humans (see below). Do not build people from balls and rods any more.
- Captions must not cover faces or the main action.

Voice: lively. am_fenrir and am_liam have the liveliest melody, then am_puck, am_eric, bm_fable, af_heart. Write short sentences with exclamation marks where it fits; speed 1.12-1.18. Scary or sad lines may be calmer.

## Realistic people (`people.py`, data in `humans/`, CC0 MakeHuman; list of sources in humans/LICENSE.ASSETS.md)
`h=Human(gender=1,age=.1,skin='young_caucasian_male',hair='short02',clothes=['male_worksuit01','shoes02'])`, then `h.build('name',pose,face,scale)`. One Human can be built in several poses; show one at a time (see `person()` and `state()` in scene.py).
- gender 0 female, 1 male; age 0..1 = 18..90 years (adults only); african/asian/caucasian weights; muscle, weight, height 0..1. Vary people across stories.
- Skins: {young,middleage,old}_{african,asian,caucasian}_{female,male}. Match skin, age and gender with the shape.
- Hair, clothes, shoes, hats: see `proxies/` file names. male_casualsuit04 and female_casualsuit02 carry the MakeHuman logo: avoid those two.
- Pose: `aim` (direction per bone), `hand`/`foot` (target in metres plus elbow/knee direction), `turn` (axis, degrees), `curl` (fingers), `root`. Body axes: x = the person's left, y = up, z = forward. Start from STAND, LEGS, grip().
- Face: mouthSmile, mouthFrown, jawOpen, browInnerUpLeft/Right, browDownLeft/Right, eyeWideLeft/Right, eyeBlinkLeft/Right, mouthPress. Combine a few and look at a close-up.
- Set `scene.cycles.transparent_max_bounces=10` for hair. Shorts for grown-ups with faces close to the camera look best with soft side light.

## Tense narrator (asked by the user on 30 December 2026: "a better, more exciting voice")
See `captain_out_the_window/film.py`: a blend of two voices (`.55*bm_lewis+.45*am_fenrir`, give the blended style array to `K.create`), and every sentence has its own speed, loudness and pause: slow and low for dread (.92-1.0), fast and loud for danger (1.12-1.2), a short silence before a bang or the ending. Captions follow the sentences (`sub`). Vary the blend per story, but keep this way of telling. Never let loose papers or props pass through faces.

## New in `thirteen_wax_figures/` (31 December 2026)
- `gaze` in a pose turns only the eyeballs; `Human.cut` removes hair above a height so that a hat fits; `paint()` draws make-up on the skin (clown, wax, beard); `attach()` fixes hats, glasses, tears and phones to a bone; `cu(name,distance,yaw)` in shots.py puts the camera in front of any face.
- Speed: `denoising_quality/prefilter='FAST'` and 6 samples at 810 wide: about 30 s per picture on 2 cores (moving shots at 648 wide about 20 s). Test sheets at 270 wide cost 5 s per shot: test ALL shots that way first.

## Realistic voice and pictures: the standard for EVERY Short (asked by the user on 1 January 2027)
Full example: `who_woke_up/` (31 s, 64 pictures, about 40 minutes of rendering on 2 cores).
- **Voice**: use `voice.py` (Pocket TTS), not Kokoro directly. `ref=reference(blend,text,speed)` makes a synthetic reference voice from two Kokoro voices; never use a recording of a real person as reference. `say(text,ref,10)` makes ten takes, checks the words with speech recognition and returns `(score, samples at 24 kHz, word errors, melody, heard text)`. Accept only 0 word errors; otherwise reword the sentence. Vary the blend per story; give each speaking character its own reference. The emotion of the reference text colours the voice: write a lively or tense reference sentence that fits the story. Tempo per sentence .92-1.10 with `atempo`, real pauses between sentences. Write numbers as words in the spoken text, digits in the caption.
- The voice model is CC BY 4.0: the YouTube description must contain "Voice: Pocket TTS by Kyutai (CC BY 4.0)".
- **Faces**: `faces.py`: `real_face()` paints stubble, uneven skin and tired eyes (leave out the stubble for women and smooth faces), `sleepwear()` makes clothes without prints. Rougher hair (.75) and cloth (.92), skin roughness .52, subsurface .22. Brown or grey eyes look more real than bright blue.
- **Light and lens**: one clear light source that really exists in the scene (window, lamp, screen, open door), dark background, f/1.8-2.8 depth of field, focus on the eyes. Details in the room: skirting board, coats, shoes, lamp, planks.
- **Finish in `video.py`**: film shots get grain, soft glow, a slight hand-held drift; hidden-camera, phone or archive shots get noise, lens bend and a clock. Use the security-camera look only when the story asks for it, not in every video.
- `ffmpeg` inside Python scripts needs `-nostdin`, otherwise it can hang.
- Speed: camera shots 540 wide with 12 samples, moving faces 720/12, still film shots 810/24: 15-45 s per picture.

## New in `lake_down_the_drain/` (1 January 2027)
- Outdoor water (`watermat`, `funnel`, `water()`: whirlpool, splashes, flat lake), drained crater with waterfall, live oaks, haze, spray clouds that face the camera (`puffs`), flooded mine, hard hats with lamps (`hat()`), lorry, jeep, barges, oil rig.
- `video.py` makes smooth motion between pictures with optical flow, so 3-4 pictures per second are enough for water and slow movement. Keep steps small; fast objects (falling rig, running people) go in `STEP` and need 5-6 per second.
- 135 pictures at 560 wide (7 samples) and close-ups at 684 (10 samples) took about 50 minutes; the video itself 5 minutes in two halves. Voice takes in `tts.py` (kept in takes.pkl), text in `lines.py`.

## New in `street_landing/` (1 January 2027)
- City street at night (`street`: brick houses with fire escapes and windows, lampposts that really give light, parked 1950s cars, bar with neon), a bus, a car you can look into, small high-wing plane with pilot (`plane()`, people parented to the plane with `par=`), sleeping city from above, airfield, bar room, court, cell. Peaked caps (`cap()`), other cloth colours with `retex()`.
- `video.py`: `flow()` goes from coarse to fine and `between()` does not mix pixels that do not match, so fast planes no longer leave a double image. Names in `DBL` (film.py) get twice as many pictures.
- Hide every loose prop: an object that is not placed in a shot still stands at the origin. Keep parts of a vehicle in the vehicle's own part.
- 167 pictures at 576 (7 samples) and close-ups at 684 (10 samples): 14-17 s each on 2 cores. Higher settings (600/8, 740/14) cost 20-24 s.

## New in `knock_under_the_sea/` (1 January 2027, horror)
- Undersea station (round window you can film through from both sides, steel door, hatch with pool, lever, red alarm light), station from outside, diving suit with helmet, gloves, tank and written boards (`man(...,diver=1,board=...,air=...)`), black visor to hide a face, mist on glass and breath clouds (`fogmat`, `puff`), rising water behind glass.
- Lamps for the camera are not seen in mirrors (`visible_glossy=False`), so they never show in glass.
- `film.py`: shots as lists of steps; 'K' = hand follows the knocks, 'V' = mouth follows the voice. 93 pictures at 756-810 wide took about 75 minutes (40-60 s each): use 756/12 from the start.
- Voice check on the FINISHED sound per sentence (speech recognition on each piece) found two lines drowned by effects: always do this.

## New in `rocket_lightning/` (2 January 2027)
- Moon rocket with fire, smoke and lightning in storm clouds (`rocket`, `mkbolt`, `puffmat`: glowing see-through clouds that cost no light calculation, about 10 s per picture at 756 wide), launch tower, Mission Control with console screens (good and garbled), cockpit with instrument panel, real-size switch, white space suits with clear bubble helmets and headset caps (`snoopy`, `bubble`), shirts with ties, headsets and glasses (`office`), Moon with lander, capsule with fire trail, parachutes over the sea.
- `real_face(..., beard=)` sets how much stubble. `mkbolt`/rain/white flash: rain is drawn in `video.py` (`RAIN`), not in 3D.
- `voice.py`: the recogniser needs `max_tokens_per_second`, otherwise it cuts long sentences; `NUM` turns numbers into words for the check. `asr.py` checks the finished sound per sentence.
- 133 pictures at 756 (10-12 samples) took 47 minutes, the video 5 minutes.
