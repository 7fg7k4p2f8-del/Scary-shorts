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
