---
name: hand-drawn-explainer
description: Draws hand-drawn style infographics (cream paper, mono font, wobbly navy and brick-red frames) that contrast or explain one idea. Use for sketch-style post illustrations, before/after, or heard/saw comparisons.
disable-model-invocation: true
---

# Hand-drawn explainer

A 1600x900 PNG: brick-red title with a wavy underline, 1-3 wobbly panels, simple line art, captions, a one-line takeaway and a footer.

## Steps
1. Turn the user's idea into a short contrasting title, panels (2 by default) and a takeaway that links to a bigger lesson. Write in the user's language and keep their voice.
2. Write a JSON spec like `examples/bath-time.json`, then run `python scripts/draw.py spec.json out.png` (needs `pip install pillow cairocffi`).
3. Look at the image. Fix every WARNING, any text overlapping the art and any unreadable shape before sending it.

## JSON
- `title` (uppercased automatically), `takeaway`, `footer_left`, `footer_right`. The last three are optional. Fill the footer only with a name or website the user gave.
- `panels[]`: `label` (1-3 words), `caption` (bold), `note` (gray), `art[]`, optional `color` (`navy`/`red`) and `ground` (default true).
- The last panel turns red by default: put the reveal or result there.

## Art
Coordinates start at the panel's top-left. Panel width: 660 (2 panels), 1392 (1), 416 (3). The ground is at y=390. Draw between y=60 and 390; standing objects touch 390.

- `{"type":"rect","at":[x,y,w,h]}`
- `{"type":"line","points":[[x1,y1],[x2,y2]]}`
- `{"type":"poly","points":[...],"close":true}`
- `{"type":"circle","at":[cx,cy,r]}`
- `{"type":"text","at":[x,y],"text":"\"All done!\"","size":34}`

Any element also takes `width` (default 3) and `color`.

## Style
- One scene per panel, one to three objects built from basic shapes. No fills, shadows or stock icons.
- Leave plenty of white space. Captions under 6 words, notes on one line.
- Suggest people through objects (a door and a voice), or use simple stick figures.
