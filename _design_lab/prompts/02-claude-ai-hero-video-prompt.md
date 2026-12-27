# The prompt that produced the current home page video

Pasted into claude.ai on 2026-12-27 with the other agent's draft video attached
(`../mockups/motion/particle-head-hero/particle-head-desktop.mp4`). It delivered in 15 minutes;
its answer is in `03-claude-ai-report.md`.

```text
I need a looping hero video for the home page of my portfolio website. The attached video is a draft made by another tool. Make a better one and give me the actual video files.

What it should show
- A human head made of thousands of glowing cyan and electric-blue particles. Realistic proportions, not any real person.
- It turns slowly from a profile facing right to a three-quarter view and back.
- The face reads clearly: eyes, nose, lips and chin are brighter than the rest.
- Behind the head, streaming to the left: rippling sheets of dotted lines, a loose web of connected points, and fine drifting dust.
- Pure black background (#000000). No text, no interface elements, no camera shake.
- Head right of centre, everything faded to black before the edges, because the video is blended into a dark page with text on its right.

Technical
- 1440x1080, 30 fps, 8 seconds, seamless loop: the last frame must run into the first without a jump.
- H.264 MP4 (yuv420p, faststart, no audio), plus an AV1 or VP9 version if you can. Aim for under 5 MB each.
- A poster image of the first frame.
- Make an original render. If you use a 3-D model, it must be free for commercial use, and tell me where it came from.

How to work
- Run `date` when you start and again when you hand over, and tell me the elapsed time.
- Show me two or three still frames early, then carry on without waiting for me.
- Check the loop seam, report the file sizes, and include the script.
- If you can't produce a video file here, tell me right away instead of handing me something else.
```

Notes: if claude.ai will not take a video, attach a few screenshots instead. For a new subject,
start from `04-new-hero-video-template.md`.
