#!/usr/bin/env python3
"""Step 4. Verify the delivered files: spec, seam, black borders, moov position."""
import subprocess, json, sys, os, numpy as np, cv2
W, H = 1440, 1080
for f in sys.argv[1:]:
    j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', f]))
    s = j['streams'][0]
    print(f"\n{f}  {os.path.getsize(f)/1e6:.2f} MB  streams={len(j['streams'])} {s['codec_name']} {s['width']}x{s['height']} {s['pix_fmt']} {s['r_frame_rate']} frames={s['nb_read_frames']} dur={j['format']['duration']} range={s.get('color_range')} {s.get('color_space')}")
    if f.endswith('mp4'):
        b = open(f, 'rb').read(200000); print('  faststart:', 0 < b.find(b'moov') < (b.find(b'mdat') if b.find(b'mdat') > 0 else 1e9))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=in_color_matrix=bt709:out_range=full', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    first = prev = None; diffs = []; edge = 0; corner = 0; mean = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        a = np.frombuffer(b, 'u1').reshape(H, W, 3)
        edge = max(edge, a[:16].max(), a[-16:].max(), a[:, :16].max(), a[:, -16:].max())
        mean.append(a.mean())
        if prev is not None: diffs.append(cv2.absdiff(a, prev).mean())
        else: first = a
        prev = a
    seam = cv2.absdiff(prev, first).mean()
    print(f"  frame-to-frame change: median {np.median(diffs):.3f}, range {min(diffs):.3f}-{max(diffs):.3f};  last->first {seam:.3f}")
    print(f"  brightest value in the outer 16 px over all frames: {edge};  mean brightness {min(mean):.2f}-{max(mean):.2f}")
