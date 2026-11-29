# Publishing guide

This repository holds 100 articles on sea export operations, trade finance, Incoterms, customs, freight tech, supply chain risk, specialised cargo and careers. Each one has a matching 8-slide Instagram carousel.

## Where things live

| Path | What it is |
|---|---|
| `content/NNN-*.md` | **Source of truth.** One file per topic: blog post body, carousel slide text and Instagram caption. Edit these. |
| `_posts/` | Generated website posts. Don't edit by hand; they're rebuilt from `content/`. |
| `assets/carousels/NNN/01.jpg … 08.jpg` | Generated carousel slides, 1080×1350 JPEG (Instagram 4:5 portrait). |
| `instagram/schedule.json` / `.csv` | Posting schedule: date, time, caption, post URL and the public image URLs for each carousel. |
| `tools/schedule.yml` | Start date, posting weekdays, time, site URL and the footer text on slides. |
| `tools/build.py` | Builds `_posts/` and the schedule from `content/`. Also checks every post is 700–850 words and every carousel has 7–8 slides. |
| `tools/render-slides.mjs` | Renders the carousel images with Playwright. |

## Schedule

Two posts a week (Tuesday and Friday, 09:00 IST), starting 1 December 2026 and ending 12 November 2027. Categories are interleaved so consecutive posts cover different subjects. Change the schedule in `tools/schedule.yml`, then rebuild.

The website and Instagram use the same dates. Jekyll hides future-dated posts, and `.github/workflows/publish-scheduled-posts.yml` rebuilds the site every morning so each post appears on its date.

## After editing content

```bash
python3 tools/build.py
```

```bash
node tools/render-slides.mjs            # all carousels
node tools/render-slides.mjs 12 45      # only topics 12 and 45
```

Then commit and push.

## Automating Instagram

Each row in `instagram/schedule.json` has everything a scheduler needs:

```json
{
  "topic_id": 1,
  "date": "2026-12-01",
  "time": "09:00:00 +0530",
  "post_url": "https://charles0282.github.io/datascientist.github.io/blog/rolling-cargo-crisis/",
  "image_urls": ["https://charles0282.github.io/datascientist.github.io/assets/carousels/001/01.jpg", "..."],
  "caption": "..."
}
```

The image URLs are public once the site is live on GitHub Pages, which is what the Instagram Graph API needs for carousel posts (create one media container per image with `is_carousel_item=true`, then a `CAROUSEL` container with the caption, then publish). Tools like Buffer, Later or Meta Business Suite can also import the CSV.

## Before going live

- Set your name, bio, avatar and social links in `_config.yml` (the `author:` block) and in `_pages/about.md`.
- Set your Instagram handle in `tools/schedule.yml` (`handle:`) if you want it on every slide, then re-render.
- In the repository's **Settings → Pages**, publish from the `master` branch, root folder (`/`), not `/docs`.
