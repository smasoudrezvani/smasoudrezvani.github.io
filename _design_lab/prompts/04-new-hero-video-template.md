# Template: ask claude.ai for a new home page video

Fill the parts in `[brackets]`, attach a screenshot or screen recording of the look you want, and
paste into claude.ai. It is the prompt that worked in December 2026 (`02-...`) with the subject taken out.

```text
I need a looping hero video for the home page of my portfolio website. [The attached file shows the
style I mean. It is a reference only: make your own, do not copy it.]

What it should show
- [SUBJECT: one sentence. Example: a neural network made of thousands of glowing particles.]
- [MOTION: what moves and how. Example: it turns slowly while signals travel along the links.]
- [DETAIL: what must read clearly.]
- [COLOURS: example: cyan and electric blue.]
- Pure black background (#000000). No text, no interface elements, no camera shake.
- The subject right of centre, everything faded to black before the edges, because the video is
  blended into a dark page with text on its right.

Technical
- 1440x1080, 30 fps, 8 seconds, seamless loop: the last frame must run into the first without a jump.
- H.264 MP4 (yuv420p, faststart, no audio). Aim for under 5 MB.
- Make an original render. If you use a 3-D model or other asset, it must be free for commercial
  use, and tell me where it came from.

How to work
- Show me two or three still frames early, then carry on without waiting for me.
- Check the loop seam, report the file sizes, and include the script.
- If you can't produce a video file here, tell me right away instead of handing me something else.
```

Then, with the downloaded MP4 (PLAYBOOK.md, section 4):

```bash
uv run --no-project python _design_lab/tools/encode_hero.py path/to/clip.mp4 --name my-new-video
```

Keep the script it sends in a new folder under `mockups/motion/`, so the video can be rebuilt later.
