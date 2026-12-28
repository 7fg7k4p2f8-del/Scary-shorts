# Short maker

1. `sh setup.sh`
2. Write `stories/<slug_with_underscores>.py` (copy the shape of an existing one). `STORY` has `title`, `hook` (2-4 words, shown big for 1.5 s), `voice`, `speed` (1.10-1.20) and `L`: lines of (picture, spoken text, pause after in s, sound or None). Two or more pictures in one line: `"a|b"`. Optional: `caption_y` {picture: y} and `glitch` (picture names).
   - Sounds: static, buzz, shutter, ding, hit. The last line must end with "hit". New sounds go in `FX` in `engine.py`.
   - Voices: am_fenrir and am_liam are the liveliest, then am_puck, am_eric, bm_fable, af_heart; af_nicole only for whispering. Rotate them.
3. Draw new pictures for the story as functions that make `p=P()`, draw, and `return p.out()`. Canvas 1188x2112. Helpers in `draw.py`: grad, r (rectangle, radius, glow), poly, el (ellipse), line, tx, pool (light), shade (vignette). Colours are always 6-digit hex. Keep the main subject between y=300 and y=1350; captions sit around y=1560.
4. `python3 engine.py <slug> check`, then look at `/tmp/short/sheet.png` and `/tmp/short/frames.png` and fix what looks wrong.
5. `python3 engine.py <slug> render` writes `videos/<slug>.mp4`.

## Drama stories (bullying, breakups, standing up for yourself)
- Set `'mood': 'drama'` in `STORY`: soft chords instead of drone and heartbeat.
- End the last line with "warm" (satisfying or hopeful end, no camera shake) or "hit" (plot twist). Extra sound: "slam" (door, locker).
- Use lighter, warmer pictures: daylight, school hall, bedroom, cafe, phone chats. Show feeling through posture, light and distance between people. Lower `shade` values.
