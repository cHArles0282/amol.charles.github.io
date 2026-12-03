# datascientist.github.io

Telecom and fiber blog, built with Jekyll (Minimal Mistakes) and deployed to GitHub Pages by GitHub Actions.

## How automatic publishing works

- `_queue/` holds the unpublished posts, named `NNN-slug.md`. The lowest number goes out next.
- `.github/workflows/publish-and-deploy.yml` runs **every day at about 08:40 IST** (100 posts = 100 days). It moves the next
  queued post into `_posts/` with today's date, commits it, then builds and deploys the site.
- Every push to `master` also rebuilds the site, so edits go live without publishing a new post.
- To publish one right now: GitHub → Actions → "Publish next post and deploy site" → Run workflow.
- To change the schedule, edit the `cron:` line (it is in UTC).

## Editing the queue

- Edit any post in `_queue/` before its turn. Reorder by renaming the number prefix.
- `_queue/IMAGE_MAP.md` lists which posts have Gemini images and which use the plain title card.
  To add an image, put it in `assets/images/posts/` and change the post's `header:` lines.
- Dry run: `python scripts/publish_next.py --dry-run --count 4`

## One-time setup

GitHub → Settings → Pages → Build and deployment → Source: **GitHub Actions**. Custom domain: **amolcharles.com** (set in the same Pages screen, with Enforce HTTPS).

## Reels on blog posts

Add `reel_youtube: VIDEO_ID` and/or `reel: https://www.instagram.com/reel/XXXX/` to a post's front matter.
With a YouTube ID the Short is the player (plus video data for Google) and Instagram becomes an "Also on Instagram" link;
with only an Instagram link, the reel itself is embedded. Works for queued posts too.

## Instagram carousels and LinkedIn PDFs

- `_carousels/NNN.json` holds the slide copy and caption for post NNN (cover, stake, one idea per slide, recap, CTA).
- `node scripts/render_carousel_v2.js 012 outDir lightpath` renders the current design (days 1-70: `lightpath`, days 71-100: `section`).
  The older `scripts/render_carousel.js 012` renders the original plain design plus a LinkedIn PDF and `linkedin.txt`, into `_site_carousels/012/`.
- `.github/workflows/instagram-carousel.yml` posts the carousel for that day's blog post every day at 19:30 IST,
  using the `IG_ACCESS_TOKEN` secret (Instagram API with Instagram Login). Slides are served from the `ig-media`
  branch; `posted.txt` there records which days are already on Instagram, so nothing is posted twice.
- Manual run: Actions → "Post daily carousel to Instagram" → Run workflow. "Dry run" (on by default) builds the
  carousel on Instagram but does not publish it.
- `.github/workflows/instagram-insights.yml` builds a weekly report every Sunday at 09:43 IST (reach, saves, shares,
  likes, comments and save rate per carousel, plus the all-time top 5). Open the run in the Actions tab to read it.
  The token needs the `instagram_business_manage_insights` permission.
- The token is renewed every Monday. Saving the renewed token needs a `GH_SECRETS_PAT` secret
  (fine-grained token, this repo only, permission "Secrets: read and write").
