# 3D maker (Blender bpy, Cycles on CPU): preferred look for all Shorts

Setup: `sh ../maker/setup.sh; pip install --break-system-packages -q bpy` (needs Python 3.13).
- `kit.py`: building blocks. box (limits, bevel), ball, rod (limb), furball, strands (grass, hair), mat (procedural material: two colours, bump, stretch, sheen, coat, emit), area/sun lights, picture + screen, group, show.
- `scene.py`: full example (cinema under a doghouse) with `person(name, pose)`, dog, chairs, garden, day and night, camera presets and `state(...)`, which sets everything for one frame.
- `film.py`: story lines, voice, sounds, and `st(t)`: time -> state. Equal states are rendered once. `video.py`: adds slow zoom, captions, hook and sound.

For a new story make a new folder: copy the four files, build NEW sets and characters, change `L`, `HOOK`, `SLUG`, `times`, `st`.

Timing on 2 cores: 810x1440 with 7 samples plus denoising is about 20 s per picture. Keep a Short to 60-110 unique pictures (20-35 min): move in steps of 1/8 to 1/12 s, hold still pictures and let the 2D zoom carry them.
- First render 3-5 test pictures small (width 400) and LOOK at them: framing (subject fully in view), light, faces, floating or overlapping things.
- Run `film.py frames` in the background and wait with foreground sleeps; it resumes where it stopped.
- People are friendly stylised figures, not real people.
- Captions must not cover faces or the main action.

Voice: lively. am_fenrir and am_liam have the liveliest melody, then am_puck, am_eric, bm_fable, af_heart. Write short sentences with exclamation marks where it fits; speed 1.12-1.18. Scary or sad lines may be calmer.
