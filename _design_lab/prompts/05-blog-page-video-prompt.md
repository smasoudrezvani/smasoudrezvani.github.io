# Prompt: Blog page video ("one book, four worlds")

Paste into claude.ai. Attach a screenshot of the current home header so the style matches.
Encode the result with `tools/encode_hero.py clip.mp4 --name blog-book` (PLAYBOOK.md, section 4).

```text
I need a looping header video for the Blog page of my portfolio website. The blog is my notes on books and
courses, in four series: reinforcement learning, machine learning papers, game theory, and data-intensive
systems. The attached screenshot shows my home page, so the two feel like one site. Do not copy its subject.

The idea: one book, four worlds
An open book made of fine glowing particles floats in the dark, seen slightly from above. A page lifts and
turns, and the dust coming off it builds a small living world above the book. The next page turn dissolves
that world and builds the next. Four turns, then we are back where we started.

The four worlds, each doing the real thing and not a decoration of it
1. Reinforcement learning: a grid landscape where value spreads out as a wave from a goal (run value
   iteration), and one bright agent then follows the best path.
2. Papers: a stack of loose pages that unfolds into an attention pattern, threads linking a row of tokens,
   some much brighter than others.
3. Game theory: points inside a triangle circling a centre under rock-paper-scissors replicator dynamics,
   leaving trails.
4. Data systems: one leader node sending pulses to followers. The leader goes dark, the followers hold an
   election, a new one lights up and the pulses resume.

Make it surprising. If you see a stronger way to connect the four (for example the text lines of the page
themselves becoming the grid, the threads, the trails and the log), propose it in two sentences and use it.

Look
- Pure black background (#000000). No text, letters, numbers or interface elements: my site draws the
  keywords over the video itself.
- One accent colour per world (amber, violet, green, cyan) over a cool white book. Calm and formal,
  no lens flares, no camera shake.
- Subject right of centre, faded to black before every edge, because text sits on the left.

Technical
- 1440x1080, 30 fps, 16 seconds (4 seconds per world), seamless loop.
- H.264 MP4 (yuv420p, faststart, no audio), under 8 MB. Original render.

How to work
- Show me one still of each world early, then carry on without waiting for me.
- Check the loop seam, report the file size, include the script, and tell me the start and end time in
  seconds of each world, so my keywords can change with it.
- If you can't produce a video file here, tell me right away.
```

Keywords the site would show with each world (all from the posts):

| World | Keywords |
| --- | --- |
| Reinforcement learning | Bellman equations, Policy gradient, PPO and GRPO |
| ML papers | Muon optimizer, Causal inference |
| Game theory | Nash equilibrium, Mixed strategies, Bayesian games |
| Data systems | Replication, Sharding, Consensus, Stream processing |

The page needs one change before it can use the clip: the video header is wired to the home page only
(`_includes/hero/head.liquid`), so it needs its own video name, text and keywords per page.
