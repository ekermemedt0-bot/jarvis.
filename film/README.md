# The Boy Who Bought His Own Grave

60-second vertical (9:16) dark fantasy short, generated entirely from code.

| File | Role |
|---|---|
| `kit.py`, `actors.py`, `sets.py` | Shared by every part: modelling helpers, the boy and the Shadow creature, sets, lights, camera, render loop |
| `film.py` | Part 1 timeline: performance and shots |
| `film2.py`, `cast2.py` | Part 2 timeline, plus the King, Isolde, the army, the giant shadow, the coins and the cage |
| `comp2.py`, `voices2.py`, `score2.py` | Part 2 compositor, voice casting/mastering and score (`env2.json`, `times2.json`, `picks2.json`) |
| `comp.py` | Fog, rain and time-freeze simulation, bloom, lightning, grade, end card |
| `voices.py`, `score.py` | Character voice processing, lip-sync data (`env.json`), orchestral score, sound effects, mix |
| `finish.sh` | Composites the frames and muxes the final video |
| `sheet.sh` | Contact-sheet previews, e.g. `./sheet.sh /tmp/p 5,17.5,24 3` |

Shot timing lives in `update(t)` in `film.py`. Any frame can be rendered alone with `--times`.

## Rebuild

Needs Python 3.13, ffmpeg, fluidsynth with FluidR3_GM, rubberband and Noto Color Emoji, plus
`pip install bpy opencv-python-headless scipy OpenEXR soundfile mido pillow kokoro-onnx`.
Put `CinzelDeco.ttf` (Cinzel Decorative Black) and `Cinzel.ttf` from Google Fonts in `fonts/`.

    python tts.py VO_DIR MODEL_DIR    # Kokoro TTS voice lines
    python voices.py VO_DIR
    for k in 0 1 2 3; do python film.py FRAMES --range $k 1398 --step 4 --spp 4 --threads 1 & done; wait
    python score.py VO_DIR WORK mix.wav
    ./finish.sh FRAMES mix.wav WORK

Part 2:

    python voices2.py takes VO MODEL_DIR && python voices2.py master VO
    for k in 0 1 2 3; do python film2.py FRAMES2 --vo env2.json --range $k 1398 --step 4 --spp 4 --threads 1 & done; wait
    python score2.py VO WORK mix2.wav
    COMP=comp2.py RATE=11M ./finish.sh FRAMES2 mix2.wav WORK2

Raise `--res 1080 1920 --spp 32` for a sharper render on a faster machine.
