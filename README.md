# Proud of the Lopsided Loaf

[![bounty](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/fynix39/robot-lopsided-loaf/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/fynix39/robot-lopsided-loaf/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny, earnest kitchen robot — dusted head to shoes in flour, chef hat
slipping sideways — proudly holds its sourdough overhead. One side of the
loaf ballooned huge and golden; the other droops flat and sad. The robot
could not be prouder.

Entry for the make.fun bounty
[One Image: A Friendly Robot Trying to Bake Bread](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef).

## How it works

- `draw.py` draws the whole illustration in code with PIL at 4x supersample
  (4096x4096) and downscales to 1024x1024 with LANCZOS for smooth edges.
  Fixed seed, no external assets: `python3 draw.py` regenerates `entry.png`.
- `main.ts` is the entrypoint. It carries the finished PNG embedded as
  base64, validates it (PNG magic, IHDR 1024x1024, at most 1 MiB), writes
  it atomically to `entry.png` in `$MAKEFUN_OUTPUT_DIR` (or `/output`),
  and verifies the readback is byte-identical.

![entry](entry.png)
