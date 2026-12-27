# Prompt for an AI video tool (particle head)

The text the redesign started from, found while researching the Arthean reference on 2026-12-27.
Use it in a text-to-video tool, then process the result as PLAYBOOK.md section 4 describes.

## Prompt and settings

```text
Prompt:
A futuristic 3D digital human head made entirely of thousands of glowing neon cyan and electric blue light particles (point cloud). The head is shown in a three-quarter profile, slowly rotating in place while delicate, flowing trails of glowing digital dust and light waves drift softly backward from it. Centered composition with generous empty space around the head. Pure solid black background (#000000), high contrast, minimal, smooth continuous motion, seamless loop, 4K, no text, no UI elements, no camera shake.

Recommended generation settings:

Aspect ratio: 1:1 (square) or 16:9 depending on your hero section layout.
Loop: Enable "Seamless Loop" if the tool supports it, so it does not jump when restarting.
Negative prompt (if available): text, watermark, grey background, gradients, camera movement, flickering, realistic skin, solid surfaces.
```

## The research note that came with it

```text
Pre-rendered Looping Video (What Many Agencies Actually Do)

If you don't need the head to react to mouse movement, the cleanest and most reliable approach is to render the 3D animation once (in Blender or After Effects) and embed it as a compressed, muted looping video.

Technologies: HTML5 <video> + CSS (mix-blend-mode: screen).
Why it works well: Setting mix-blend-mode: screen (or matching the exact dark background hex code) makes the black background of the video disappear seamlessly into your webpage.
Pros: Zero 3D coding, works on mobile without draining the battery, and loads fast if compressed as .webm / .mp4 (usually under 1–2 MB for a 5-second loop).
```
