# Hand-drawn explainer

A Claude skill that draws hand-drawn style infographics: cream paper, a mono font, and wobbly navy and brick-red frames. Each image contrasts or explains one idea.

![Two hand-drawn panels. Left: a closed door and a voice saying "All done!". Right: a pile of lego bricks and a phone, captioned "Nobody has bathed".](examples/bath-time.png)

This image comes from [`examples/bath-time.json`](examples/bath-time.json).

![Two hand-drawn panels about a stack. Left: push(C) puts C on top of A and B. Right: pop() takes C out first.](examples/stack.png)

This image comes from [`examples/stack.json`](examples/stack.json).

## Use it as a skill

Clone the repository into your Claude Code skills folder:

```bash
git clone https://github.com/quando1910/hand-drawn-explainer ~/.claude/skills/hand-drawn-explainer
```

Then start a new session and call the skill by name:

```text
/hand-drawn-explainer draw a before/after about code review
```

The skill runs only when you call it. To let Claude start it on its own, remove `disable-model-invocation: true` from `SKILL.md`.

## Run the script directly

You need Python 3.9 or later and the [cairo](https://www.cairographics.org/) library (`brew install cairo` on macOS, `apt install libcairo2` on Debian or Ubuntu).

```bash
pip install pillow cairocffi
python scripts/draw.py examples/bath-time.json out.png
```

The output is a 1600x900 PNG. The script prints a `WARNING` when text had to shrink a lot or a shape falls outside the art area.

If Python cannot find cairo from Homebrew on macOS, set `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` before the command.

## Write your own

A spec is a JSON file with a `title`, 1 to 3 `panels`, and an optional `takeaway` and footer:

```json
{
  "title": "Before and after",
  "panels": [
    {
      "label": "Before",
      "caption": "One big box",
      "art": [{ "type": "rect", "at": [200, 190, 260, 200] }]
    },
    {
      "label": "After",
      "caption": "One small circle",
      "art": [{ "type": "circle", "at": [330, 320, 70] }]
    }
  ],
  "takeaway": "Smaller is easier to carry"
}
```

See [`SKILL.md`](SKILL.md) for all fields, shapes and coordinates.

## Font license

The bundled JetBrains Mono font is licensed under the [SIL Open Font License 1.1](assets/fonts/OFL.txt).
