# claude.ai's report for the home page video (2026-12-27)

Copied as received. Its source files are in `../mockups/motion/particle-head-hero - claude.ai/`.

````text
I'll render this as real H.264 and AV1/VP9 files. First I'm starting the clock, then checking the tools and your two drafts.

The eyes, nose, lips and ear all read now, and the loop closes mathematically. Rendering all 240 frames and encoding.

The hero loop is done, rendered from scratch as real video files. It took 15 min 4 s (20:42:01 to 20:57:05).

File	Format	Size
particle-head-1440x1080.mp4	H.264, yuv420p, faststart, no audio	4.67 MB
particle-head-1440x1080.webm	AV1, 10-bit, no audio	4.03 MB
particle-head-poster.jpg	First frame	0.22 MB
particle-head-source.zip	Scripts, 3-D model, licence, README	1.5 MB

Both videos are 1440x1080 at 30 fps, 240 frames, exactly 8 seconds.

What's better than the draft

Face: the eyes now have lids, irises and a catch-light. The nose, lips and chin are the brightest areas without washing out.
Edges: the draft's stream was cut off at the left edge. Here the outer 16 pixels are pure #000000 in every frame of both files.
Loop: the draft jumped at the end. This one closes.

Loop seam

Render: the frame after the last one is identical to the first.
Compressed files: the last-to-first change averages 1.65 (MP4) and 1.48 (AV1) on a 0–255 scale. A typical frame-to-frame change is 2.2, but the frames right beside the seam change by about 1.1. So there is a very slight compression refresh there, which I don't expect you to notice.

3-D model: the head comes from the MakeHuman base mesh, released as CC0. That allows commercial use with no credit needed. I blended six averaged male and female shapes, so it isn't a real person.

To use it, list the AV1 file first so browsers that can't play it fall back to the MP4:

html
<video autoplay muted loop playsinline poster="particle-head-poster.jpg">
  <source src="particle-head-1440x1080.webm" type='video/webm; codecs="av01.0.08M.10"'>
  <source src="particle-head-1440x1080.mp4" type="video/mp4">
</video>

I checked the decoded files but haven't played them in a browser, so watch a few loops on your page. If your page background isn't pure black, add mix-blend-mode: screen to the video. The face ends about 225 px from the right edge. If your text needs more room there, the head's position and size are set on one line of the script, explained in the README.
````
