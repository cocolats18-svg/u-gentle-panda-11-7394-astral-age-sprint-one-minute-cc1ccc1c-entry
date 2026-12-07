# Astral Age Sprint: One Minute of Star Magic

A 45-second vertical pilot for an 80s New Age space magic fantasy series: a hooded traveller walks a glowing ridge under aurora and nebula skies toward a star portal, and returns in the final shot. Every visual and sound is generated procedurally from scratch — no borrowed footage, art, music, or characters.

## Run it

```bash
python3 generate_video.py   # renders 900 frames to a scratch dir
ffmpeg -framerate 20 -i <frames>/frame-%04d.png -i <audio> \
  -vf scale=1080:1920:flags=lanczos -c:v libx264 -pix_fmt yuv420p \
  -crf 20 -c:a aac -b:a 128k -shortest video.mp4
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # copies keyframes.jpg to entry.png
```

`main.py` copies the pre-rendered `keyframes.jpg` sheet (8 stills of `video.mp4`) to `$MAKEFUN_OUTPUT_DIR/entry.png` and prints its path.

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/cocolats18-svg/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c-entry/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/cocolats18-svg/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c-entry/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
