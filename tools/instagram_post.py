#!/usr/bin/env python3
"""Publish due Instagram carousels from instagram/schedule.json via the Instagram Graph API.

Runs daily from .github/workflows/instagram-autopost.yml. Uses only the Python standard library.

For every schedule entry whose date/time has passed and that isn't recorded in
instagram/posted.json, it:
  1. checks every slide image URL is publicly reachable (GitHub Pages must be live),
  2. creates one carousel-item container per image,
  3. creates the CAROUSEL container with the caption,
  4. waits until Instagram has processed it,
  5. publishes it and records the media id in instagram/posted.json.

Environment:
  IG_USER_ID       Instagram professional account ID (required unless --dry-run)
  IG_ACCESS_TOKEN  Access token with instagram_content_publish permission (required unless --dry-run)
  SITE_URL         Public base URL of the site, e.g. https://kousalya.github.io  (overrides the
                   URL baked into schedule.json, so moving the site needs no rebuild)
  POSTED_FILE      Where published posts are recorded, default instagram/posted.json
  GRAPH_BASE       API base, default https://graph.facebook.com/v21.0
                   (use https://graph.instagram.com/v21.0 with an "Instagram Login" token)

Usage:
  python3 tools/instagram_post.py                 # publish everything that's due (max 1 per run by default)
  python3 tools/instagram_post.py --dry-run       # show what would be posted, call nothing
  python3 tools/instagram_post.py --topic 12      # post one topic now, ignoring its date
  python3 tools/instagram_post.py --max 3         # allow catching up on up to 3 missed posts
  python3 tools/instagram_post.py --check         # verify the token and account, post nothing
"""
import argparse, datetime as dt, json, os, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEDULE = ROOT / "instagram" / "schedule.json"
POSTED = pathlib.Path(os.environ.get("POSTED_FILE", ROOT / "instagram" / "posted.json"))
CAPTION_LIMIT, HASHTAG_LIMIT, CAROUSEL_MAX = 2200, 30, 10


class GraphError(RuntimeError):
    pass


def graph(method, path, params, base, token):
    """Call the Graph API and return parsed JSON, raising GraphError with Meta's message on failure."""
    params = dict(params, access_token=token)
    url = f"{base}/{path.lstrip('/')}"
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                msg = json.loads(body)["error"].get("message", body)
            except Exception:
                msg = body
            if e.code >= 500 and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise GraphError(f"{method} {path} -> HTTP {e.code}: {msg}") from None
        except urllib.error.URLError as e:
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise GraphError(f"{method} {path} -> {e.reason}") from None


def image_urls(entry, site_url):
    urls = entry["image_urls"]
    if site_url:
        site_url = site_url.rstrip("/")
        urls = [site_url + "/assets/" + u.split("/assets/", 1)[1] for u in urls]
    return urls


def check_public(urls):
    bad = []
    for u in urls:
        try:
            req = urllib.request.Request(u, method="HEAD")
            with urllib.request.urlopen(req, timeout=30) as r:
                ctype = r.headers.get("Content-Type", "")
                if r.status != 200 or "jpeg" not in ctype:
                    bad.append(f"{u} ({r.status}, {ctype})")
        except Exception as e:
            bad.append(f"{u} ({e})")
    return bad


def validate(entry):
    caption = entry["caption"]
    problems = []
    if len(caption) > CAPTION_LIMIT:
        problems.append(f"caption is {len(caption)} characters (limit {CAPTION_LIMIT})")
    if caption.count("#") > HASHTAG_LIMIT:
        problems.append(f"caption has more than {HASHTAG_LIMIT} hashtags")
    if not 2 <= len(entry["image_urls"]) <= CAROUSEL_MAX:
        problems.append(f"{len(entry['image_urls'])} images (carousels take 2-{CAROUSEL_MAX})")
    return problems


def publish(entry, urls, ig_user, base, token, log):
    children = []
    for i, u in enumerate(urls, 1):
        res = graph("POST", f"{ig_user}/media", {"image_url": u, "is_carousel_item": "true"}, base, token)
        children.append(res["id"])
        log(f"  slide {i}/{len(urls)} container {res['id']}")
    parent = graph("POST", f"{ig_user}/media",
                   {"media_type": "CAROUSEL", "children": ",".join(children), "caption": entry["caption"]},
                   base, token)["id"]
    log(f"  carousel container {parent}")
    for _ in range(30):  # up to ~5 minutes
        status = graph("GET", parent, {"fields": "status_code,status"}, base, token)
        code = status.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise GraphError(f"carousel container {parent} {code}: {status.get('status')}")
        time.sleep(10)
    else:
        raise GraphError(f"carousel container {parent} still processing after 5 minutes")
    media_id = graph("POST", f"{ig_user}/media_publish", {"creation_id": parent}, base, token)["id"]
    try:
        link = graph("GET", media_id, {"fields": "permalink"}, base, token).get("permalink", "")
    except GraphError:
        link = ""
    return media_id, link


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true", help="verify credentials and account only")
    ap.add_argument("--topic", type=int, help="post this topic id now, whatever its date")
    ap.add_argument("--max", type=int, default=1, help="most posts to publish in one run (default 1)")
    ap.add_argument("--now", help="pretend the current time is this ISO timestamp (testing)")
    args = ap.parse_args()

    base = os.environ.get("GRAPH_BASE", "https://graph.facebook.com/v21.0").rstrip("/")
    ig_user, token = os.environ.get("IG_USER_ID", ""), os.environ.get("IG_ACCESS_TOKEN", "")
    site_url = os.environ.get("SITE_URL", "")
    log = lambda m: print(m, flush=True)

    if not args.dry_run and not (ig_user and token):
        sys.exit("IG_USER_ID and IG_ACCESS_TOKEN must be set (or use --dry-run)")

    if args.check:
        me = graph("GET", ig_user, {"fields": "username,media_count"}, base, token)
        log(f"OK: connected to @{me.get('username')} ({me.get('media_count')} posts)")
        try:
            lim = graph("GET", f"{ig_user}/content_publishing_limit", {"fields": "quota_usage,config"}, base, token)
            log(f"publishing quota: {json.dumps(lim.get('data', lim))}")
        except GraphError as e:
            log(f"(could not read publishing limit: {e})")
        return

    schedule = json.loads(SCHEDULE.read_text())
    posted = json.loads(POSTED.read_text()) if POSTED.exists() else {}
    now = dt.datetime.fromisoformat(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=dt.timezone.utc)

    if args.topic is not None:
        due = [e for e in schedule if e["topic_id"] == args.topic]
        if not due:
            sys.exit(f"topic {args.topic} not in schedule")
    else:
        def when(e):
            return dt.datetime.strptime(f"{e['date']} {e['time']}", "%Y-%m-%d %H:%M:%S %z")
        due = sorted((e for e in schedule if str(e["topic_id"]) not in posted and when(e) <= now), key=when)

    if not due:
        log("Nothing due.")
        return
    if len(due) > args.max:
        log(f"{len(due)} posts due; publishing the oldest {args.max} (use --max to catch up faster).")
        due = due[: args.max]

    failures = 0
    for e in due:
        urls = image_urls(e, site_url)
        log(f"#{e['topic_id']} {e['date']}: {e['title']}")
        problems = validate(e)
        if problems:
            log("  SKIPPED: " + "; ".join(problems))
            failures += 1
            continue
        if args.dry_run:
            log(f"  would post {len(urls)} images, first {urls[0]}")
            log("  caption: " + e["caption"].splitlines()[0])
            continue
        bad = check_public(urls)
        if bad:
            log("  SKIPPED: images not publicly reachable yet (is the site live?):\n    " + "\n    ".join(bad))
            failures += 1
            continue
        try:
            media_id, link = publish(e, urls, ig_user, base, token, log)
        except GraphError as err:
            log(f"  FAILED: {err}")
            failures += 1
            continue
        posted[str(e["topic_id"])] = {
            "media_id": media_id, "permalink": link, "scheduled": e["date"],
            "published_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        }
        POSTED.write_text(json.dumps(posted, indent=1, sort_keys=True) + "\n")
        log(f"  PUBLISHED {media_id} {link}")

    if failures:
        sys.exit(f"{failures} post(s) failed or were skipped")


if __name__ == "__main__":
    main()
