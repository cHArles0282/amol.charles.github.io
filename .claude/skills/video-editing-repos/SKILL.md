---
name: video-editing-repos
description: Use whenever the user asks to edit, make, animate or record a video or film (motion graphics, explainers, simulators, styled shorts). Pull in 1 to 30 public GitHub repos of video/film skills as references and build on them instead of starting from scratch.
---

# Video editing with reference repos

When the user asks to edit or make a video, do not start blank. Bring in existing open-source video-skill repos, study them, and reuse their runtimes, styles and capture pipelines.

## How many repos

- **1 repo** for a clear, narrow request (one style, one machine, one short film). Pick the best fit from the list below.
- **20 to 30 repos** when the user asks for a broad survey, wants many options, or the request is open-ended. Clone them shallow and compare before choosing.
- If unsure, start with 1 to 3 and say how many you used and why.

## Known repos

| Repo | What it gives you |
|---|---|
| `lemomo-ai/lemo-opuscar` | 99 film styles, each with a `STYLE.md` the agent follows. Films are made entirely in code (HTML/Blender/Python). Read `CLAUDE.md`, `AGENTS.md`, `styles/README.md`. Works best at `/effort high`. |
| `elvarofficial/teardown` | Skill that builds an offline 3D machine simulator in one HTML page and records a 60 fps mp4 with procedural sound. Read `SKILL.md`; `sims/build.mjs` bundles, `sims/capture.mjs` renders. Needs Node 20+, Playwright chromium, ffmpeg, Python 3. |
| `annnguyentt/anatomy-reveal-skill` | Builds any physical object (from a photo or just a name) as an isometric exploded-view "anatomy" figure, then outputs an interactive dissection page and a reveal MP4 (9:16, 4:5, 1:1 or 16:9, 30 fps, 3 to 60 s). Read `SKILL.md`, start from `template/`. Needs Node 20+, Chrome/Chromium, ffmpeg, ImageMagick 7. |
| `motion-canvas/motion-canvas` | TypeScript library that programs vector animations with generators, plus a real-time editor, voice-over sync and an ffmpeg render package. Good for explainers and informative 2D animation. Monorepo: `packages/2d`, `core`, `template`, `examples`, `ffmpeg`. Scaffold with `npm init @motion-canvas@latest`. |
| `ManimCommunity/manim` | Python animation engine for explanatory math videos (the 3Blue1Brown style). Write a `Scene` class, render with the `manim` CLI. See `example_scenes/` and `docs/`. Install with `pip install manim`; needs ffmpeg. |
| `Leonxlnx/cinetic` | Cinetic v3 "Studio": motion design skill for launches, feature demos, product updates and explainers. Helps write the script, animate the artwork (Remotion kit), cut to music and check the export; you get the film and editable code. Skill is in `skills/cinetic-studio`; see `docs/studio.md`, `docs/setup.md`, `examples/`. Install: `npx skills add Leonxlnx/cinetic --skill cinetic-studio`. |
| `alchaincyf/huashu-art-motion` | "Art in Motion": 36 art styles, 9 explainer animation grammars, 8 parameterized clip types and reference code for narrated films, all as code. Skill text is mostly Chinese (README.en.md is the English guide). Read `SKILL.md`, `references/`, `defaults/`, `scripts/`. Install: `npx skills add alchaincyf/huashu-art-motion`. |
| `whaleyxbt/claude-motion` | Runtime, frame capture, sound engine and review rules that teardown builds on (MIT). |
| `Barty-Bart/motion-graphics` | CC0 sound samples and motion-graphics prep. |

Add new repos here as the user shares them.

## Procedure

1. Pick the repo(s) by what the picture should look like and what the user is making.
2. Attach and clone each (public repos are readable without credentials):
   - Call `add_repo` with owner and repo.
   - Run `find . -maxdepth 1 -name '*:*'` in the target folder first, then
     `GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/<owner>/<repo> /home/user/<owner>/<repo>`.
   - Clone one at a time; on HTTP 429 wait 5 s and retry once.
3. Read each repo's `CLAUDE.md` / `AGENTS.md` / `SKILL.md` / README before using it.
4. Build the video following the chosen repo's rules and review loop. Keep outputs in the user's repo or scratchpad, not inside the clones.
5. Tell the user which repos were used and any limits (clones are read-only; LFS files arrive as pointer stubs).

## Tooling notes (learned in a cloud container)

- **anatomy-reveal-skill**: `encode.mjs` calls `magick` (ImageMagick 7). If only `convert` exists, put a symlink named `magick` to it on `PATH`. The film renders about 1 s of wall time per sub-frame (a 10 s 16:9 film took about 30 min); run `render.mjs blur` in the background and wait for the process to exit before encoding. Build the object from world-axis boxes (`prismZ` polygons are x,y; extrude along z); screen-right at yaw 0 is world -x.
- **manim**: `pip install manim` needs `libpango1.0-dev libcairo2-dev pkg-config` first (`apt-get update` then install). Use `Text`, not `Tex` (no LaTeX here). Render with `manim -r 1920,1080 --fps 30 file.py Scene`.
- Past outputs and sources live in `videos/` (AT&T handhole anatomy film, pole riser conduit explainer).
