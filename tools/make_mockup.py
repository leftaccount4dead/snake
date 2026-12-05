#!/usr/bin/env python3
"""Renders an HTML mockup of the game screen from the reference engine.

Used to eyeball layout/contrast on a machine without Xcode. The output is a
throwaway preview, not part of the app.
"""

import json
import random
from pathlib import Path

SRC = Path(__file__).resolve().parent / "engine_reference.py"
ns = {}
exec(SRC.read_text().split("# ------------------------------------------------------------------ checks")[0], ns)
Engine, UP, DOWN, LEFT, RIGHT = ns["Engine"], ns["UP"], ns["DOWN"], ns["LEFT"], ns["RIGHT"]

random.seed(42)
engine = Engine(columns=18, rows=18)
engine.start()

# Play a few greedy moves so the mockup shows a realistic mid-game board.
for _ in range(120):
    if engine.state != "playing" or engine.score >= 7:
        break
    hx, hy = engine.head
    fx, fy = engine.food
    for option in ([UP, DOWN] if fy != hy else []) + ([LEFT, RIGHT] if fx != hx else []):
        if option in (UP, DOWN):
            option = DOWN if fy > hy else UP
        else:
            option = RIGHT if fx > hx else LEFT
        before = engine.head
        engine.turn(option)
        engine.step()
        if engine.state != "playing":
            break
        if engine.head != before:
            break

cell_of = lambda c: {"x": c[0], "y": c[1]}

payload = {
    "columns": engine.columns,
    "rows": engine.rows,
    "snake": [cell_of(c) for c in engine.snake],
    "food": cell_of(engine.food),
    "score": engine.score,
    "direction": engine.direction,
}

HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Snake preview</title>
<style>
  :root {
    --bg:#0f141c; --board:#1a212b; --grid:rgba(255,255,255,.055);
    --body:#59e69c; --head:#8cfac2; --eye:#0f1a1e;
    --food:#ff6b70; --glow:#ff9980; --muted:rgba(255,255,255,.55);
    --accent:#59e69c; --text:#fff;
  }
  * { box-sizing:border-box; }
  body {
    margin:0; min-height:100vh; display:flex; align-items:center;
    justify-content:center; gap:48px; flex-wrap:wrap; padding:32px;
    background:#05070a;
    font-family:-apple-system,BlinkMacSystemFont,"SF Pro Rounded",system-ui,sans-serif;
  }
  .phone {
    width:390px; height:844px; border-radius:44px; background:var(--bg);
    padding:26px 20px; display:flex; flex-direction:column; gap:16px;
    border:1px solid rgba(255,255,255,.08);
    box-shadow:0 30px 80px rgba(0,0,0,.6);
  }
  .header { display:flex; align-items:center; gap:12px; }
  .back {
    width:34px; height:34px; border-radius:50%; background:var(--board);
    display:grid; place-items:center; color:#fff; font-size:15px;
  }
  .title { font-weight:800; letter-spacing:3px; font-size:22px; color:var(--text); }
  .sub { font-size:11px; color:var(--muted); }
  .best { margin-left:auto; background:var(--board); border-radius:12px;
          padding:8px 14px; text-align:center; }
  .best b { display:block; font-size:10px; letter-spacing:1.5px; color:var(--muted); }
  .best span { font-size:20px; font-weight:700; color:var(--accent); }
  .stats { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }
  .stat { background:var(--board); border-radius:12px; padding:8px; text-align:center; }
  .stat b { display:block; font-size:10px; letter-spacing:1.2px; color:var(--muted); }
  .stat span { font-size:18px; font-weight:700; color:var(--text); }
  .board {
    position:relative; width:100%; aspect-ratio:1; border-radius:16px;
    background:var(--board); border:1px solid rgba(255,255,255,.08);
    overflow:hidden; --cell:calc(100% / var(--cols));
  }
  .grid { position:absolute; inset:0; }
  .cell { position:absolute; width:var(--cell); height:var(--cell); }
  .seg {
    position:absolute; width:calc(var(--cell) * .92); height:calc(var(--cell) * .92);
    background:var(--body); border-radius:22%;
    transform:translate(calc(var(--cell) * .04), calc(var(--cell) * .04));
  }
  .seg.head { background:var(--head); border-radius:34%; z-index:2; }
  .eyes {
    position:absolute; inset:0; display:flex; gap:17%;
    align-items:center; justify-content:center;
    transform:translateY(-17%);
  }
  .eyes i { width:16%; aspect-ratio:1; border-radius:50%; background:var(--eye); }
  .food {
    position:absolute; width:66%; height:66%; border-radius:50%;
    background:var(--food); border:2px solid var(--glow);
    box-shadow:0 0 18px rgba(255,153,128,.6);
    transform:translate(26%,26%);
  }
  .controls { display:flex; gap:12px; margin-top:auto; }
  .btn { flex:1; border-radius:14px; padding:14px; text-align:center;
         font-weight:700; font-size:16px; }
  .btn.primary { background:var(--accent); color:#0f141c; }
  .btn.ghost { background:var(--board); color:var(--text);
               border:1px solid rgba(255,255,255,.1); }
  .caption { color:var(--muted); font-size:13px; max-width:280px; line-height:1.6; }
  .caption b { color:#fff; }
</style>
<script id="state" type="application/json">__STATE__</script>
<body>
  <div class="phone">
    <div class="header">
      <div class="back">&#8249;</div>
      <div>
        <div class="title">SNAKE</div>
        <div class="sub">Classic</div>
      </div>
      <div class="best"><b>BEST</b><span>14</span></div>
    </div>
    <div class="stats">
      <div class="stat"><b>SCORE</b><span id="score">0</span></div>
      <div class="stat"><b>LENGTH</b><span id="len">3</span></div>
      <div class="stat"><b>SPEED</b><span id="spd">1.0x</span></div>
    </div>
    <div class="board" id="board">
      <div class="grid" id="grid"></div>
    </div>
    <div class="controls">
      <div class="btn primary">&#10074;&#10074;&nbsp; Pause</div>
      <div class="btn ghost">&#8634;&nbsp; Restart</div>
    </div>
  </div>
  <p class="caption">
    <b>Mockup of the game screen</b>, drawn from the same engine rules as the
    Swift code, at iPhone width (390 pt). Used to check spacing, contrast, and
    cell sizes before opening Xcode.
  </p>
<script>
  const s = JSON.parse(document.getElementById('state').textContent);
  const board = document.getElementById('board');
  const grid = document.getElementById('grid');
  board.style.setProperty('--cols', s.columns);

  for (let i = 1; i < s.columns; i++) {
    const v = document.createElement('div');
    v.style.cssText = `position:absolute;top:0;bottom:0;left:${100*i/s.columns}%;width:1px;background:var(--grid)`;
    grid.appendChild(v);
  }
  for (let i = 1; i < s.rows; i++) {
    const h = document.createElement('div');
    h.style.cssText = `position:absolute;left:0;right:0;top:${100*i/s.rows}%;height:1px;background:var(--grid)`;
    grid.appendChild(h);
  }

  const rot = {up:0, right:90, down:180, left:-90};
  s.snake.forEach((seg, i) => {
    const d = document.createElement('div');
    d.className = 'cell';
    d.style.left = `${100*seg.x/s.columns}%`;
    d.style.top = `${100*seg.y/s.rows}%`;
    const inner = document.createElement('div');
    inner.className = 'seg' + (i === 0 ? ' head' : '');
    if (i === 0) {
      inner.innerHTML = `<div class="eyes" style="transform:translateY(-17%) rotate(${rot[s.direction]}deg)"><i></i><i></i></div>`;
    }
    d.appendChild(inner);
    board.appendChild(d);
  });

  const f = document.createElement('div');
  f.className = 'cell';
  f.style.left = `${100*s.food.x/s.columns}%`;
  f.style.top = `${100*s.food.y/s.rows}%`;
  f.innerHTML = '<div class="food"></div>';
  board.appendChild(f);

  document.getElementById('score').textContent = s.score;
  document.getElementById('len').textContent = s.snake.length;
  document.getElementById('spd').textContent =
    (1 / Math.max(0.065, (0.17 - s.score * 0.0045)) / 6).toFixed(1) + 'x';
</script>
</body>
</html>
"""

out = Path(__file__).resolve().parent.parent / "tools" / "preview.html"
out.write_text(HTML.replace("__STATE__", json.dumps(payload)))
print("wrote", out, "| score", payload["score"], "| length", len(payload["snake"]))
