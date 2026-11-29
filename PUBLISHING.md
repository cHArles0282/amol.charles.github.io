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

## Instagram autoposting

`.github/workflows/instagram-autopost.yml` runs every day at 09:40 IST. It runs `tools/instagram_post.py`, which posts whatever carousel is due from `instagram/schedule.json` through Instagram's official API, then records it in `instagram/posted.json` so nothing is ever posted twice. If a day is missed, it catches up one post per day. If anything fails (expired token, site not live, Instagram error) it posts nothing for that topic and the workflow run fails, and GitHub emails the repo owner.

Test it without any account: `python3 tools/test_instagram_post.py`

### One-time setup

**1. Move the site to her GitHub account**

1. Create her GitHub account, then a **public** repository named `<her-username>.github.io`. The site will then live at `https://<her-username>.github.io`.
2. Copy this repository's files into it and push to its default branch (`main` or `master`).
3. Edit the address in two places:
   - `_config.yml`: `url: "https://<her-username>.github.io"` and `baseurl: ""`
   - `tools/schedule.yml`: `site_url: https://<her-username>.github.io`
   Then run `python3 tools/build.py`, commit and push.
4. **Settings → Pages**: source "Deploy from a branch", the default branch, folder `/ (root)`.
5. **Settings → Actions → General**: allow GitHub Actions, and under "Workflow permissions" choose **Read and write**, so the workflow can save `posted.json`.

**2. Prepare the Instagram account**

1. In the Instagram app, switch **@kousalya_official** to a **Professional account** (Creator or Business). The API can't post to personal accounts.
2. Recommended: create a Facebook Page for her and link it to the Instagram account (Instagram → Settings → Accounts Center, or from the Page's settings).

**3. Get API credentials**

Meta's screens change often; the steps below are the general flow.

*Option A, recommended (token doesn't expire):*
1. Go to business.facebook.com, create a Business portfolio, and add her Facebook Page and Instagram account to it.
2. At developers.facebook.com, create an app of type **Business** and connect it to that Business portfolio.
3. In Business settings → **System users**, create an admin system user, assign it the app, the Page and the Instagram account, and **generate a token** with these permissions: `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`.
4. Find the Instagram account ID: open `https://graph.facebook.com/v21.0/me/accounts?fields=instagram_business_account&access_token=TOKEN` in a browser. The number under `instagram_business_account.id` is `IG_USER_ID`.

*Option B, simpler, no Facebook Page needed:* create an app with the **Instagram API with Instagram Login** product, add @kousalya_official as an Instagram tester, and generate a token with `instagram_business_basic` and `instagram_business_content_publish`. Set the repository variable `GRAPH_BASE` to `https://graph.instagram.com/v21.0`. These tokens last **60 days** and must be refreshed and the secret updated before then. Put a calendar reminder in.

**4. Add them to her repository**

Settings → Secrets and variables → Actions:

| Kind | Name | Value |
|---|---|---|
| Secret | `IG_USER_ID` | the Instagram account ID |
| Secret | `IG_ACCESS_TOKEN` | the token |
| Variable | `SITE_URL` | `https://<her-username>.github.io` |
| Variable (Option B only) | `GRAPH_BASE` | `https://graph.instagram.com/v21.0` |

Never paste the token into a file in the repository.

**5. Test before the first scheduled day**

Actions → **Instagram autopost** → Run workflow:
1. Tick **check**: it should print `OK: connected to @kousalya_official`.
2. Tick **dry run**: it shows what would be posted.
3. Optionally, enter a topic number to post one carousel immediately as a real test.

### Day to day

- **Change a post:** edit `content/NNN-*.md`, run `python3 tools/build.py` and `node tools/render-slides.mjs NNN`, commit, push. Do it before the post's date.
- **Skip a post:** add its topic id to `instagram/posted.json` with any value, e.g. `"12": {"skipped": true}`.
- **Pause everything:** Actions → Instagram autopost → ⋯ → Disable workflow.
- **Change the schedule:** edit `tools/schedule.yml`, run `python3 tools/build.py`, commit, push.

Instagram API posts can't include music or product tags, and Instagram allows a limited number of API posts per day (far more than this schedule needs).

## Instagram profile bio

A suggested bio (Instagram allows 150 characters):

> Sea export docs · LC & UCP 600 · Incoterms · Customs
> Ex-UPS Supply Chain Solutions
> Practical trade ops tips every Tue & Fri 👇

Put her website address in the profile's link field so "link in bio" works.

## Portfolio home page

The home page (`index.html`) is a standalone animated portfolio. The theme's article list moved to `/articles/`. Edit the text directly in `index.html`. Instagram, LinkedIn and email buttons come from `_data/profile.yml`: a blank value hides its button. When `avatar:` is set in `_config.yml`, her photo replaces the "K" monogram.

## Still to do

- Add her photo: save it as `assets/images/bio-photo.jpg` and set `avatar: "/assets/images/bio-photo.jpg"` in `_config.yml`.
- Social links: fill the `url:` lines in the `author:` and `footer:` blocks of `_config.yml`.
