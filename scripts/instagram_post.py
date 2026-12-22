#!/usr/bin/env python3
"""Publish the day's carousel to Instagram (Instagram Login IGAA… or Facebook Login EAA… tokens, see ig_api.py).

Steps, run by .github/workflows/instagram-carousel.yml:
  pick   -> print the post number whose carousel should go out: the latest blog post if it is not on Instagram yet,
            otherwise the oldest earlier blog post that never made it to Instagram (one catch-up per run)
  post   -> create the carousel from slide URLs and publish it (or stop before publishing with --dry-run)

"On Instagram" is checked against the account itself (captions say "Day N of 100 Days of Fiber"), not only
posted.txt. Instagram sometimes answers a publish with an error although the post went live; the account check
stops the backup run from posting that day a second time.

Environment:
  IG_ACCESS_TOKEN  long-lived Instagram user access token (GitHub secret)
  IG_API_VERSION   optional, defaults to v21.0
"""
import argparse, glob, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

import ig_api

ROOT = Path(__file__).resolve().parent.parent


DAY_RE = re.compile(r"Day (\d+) of 100 Days of Fiber")


def published_posts():
    """Queue numbers of the blog posts that are live, in publishing order."""
    out = []
    for f in sorted((ROOT / "_posts").glob("*.md")):
        m = re.search(r"(?m)^queue_number: (\d+)$", f.read_text(encoding="utf-8"))
        if m:
            out.append(int(m.group(1)))
    return out


def latest_published_post():
    posts = published_posts()
    return posts[-1] if posts else None


def days_on_account(uid=None, pages=4):
    """Day numbers found in the captions of the account's posts. Returns None if Instagram can't be read."""
    try:
        uid = uid or ig_api.account()["id"]
    except SystemExit:
        return None
    days, page, err = set(), None, None
    page, err = ig_api.request("GET", f"{uid}/media", fields="caption", limit=100)
    for _ in range(pages):
        if err or not page:
            return days or None
        for m in page.get("data", []):
            d = DAY_RE.search(m.get("caption") or "")
            if d:
                days.add(int(d.group(1)))
        nxt = page.get("paging", {}).get("next")
        if not nxt:
            break
        page, err = ig_api.request("GET", nxt)
    return days


def read_posted(path):
    if path and os.path.exists(path):
        return {int(x) for x in open(path).read().split()}
    return set()


def record(path, n):
    if path and n not in read_posted(path):
        with open(path, "a") as f:
            f.write(f"{n}\n")


def create(uid, label, **params):
    """POST /media with up to 3 tries: Instagram returns HTTP 500 'unknown error' now and then."""
    for attempt in range(1, 4):
        data, err = ig_api.request("POST", f"{uid}/media", **params)
        if data:
            return data["id"]
        if "HTTP 5" not in err or attempt == 3:
            sys.exit(f"{label}: Instagram API error on POST media: {err}")
        print(f"{label}: temporary Instagram error, trying again in {20 * attempt} s", file=sys.stderr)
        time.sleep(20 * attempt)


def call(method, path, **params):
    return ig_api.must(method, path, **params)


def wait_finished(container_id, label):
    for _ in range(30):
        status = call("GET", container_id, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"{label}: container {container_id} status {status}")
        time.sleep(5)
    sys.exit(f"{label}: container {container_id} not ready after 150 s")


def wait_reachable(url):
    for _ in range(24):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                if r.status == 200:
                    return
        except urllib.error.URLError:
            pass
        time.sleep(10)
    sys.exit(f"Slide not reachable yet: {url}")


def cmd_pick(args):
    posted = read_posted(args.posted_file)
    live = days_on_account()
    if live is None:
        print("Could not read the account's posts; using posted.txt only.", file=sys.stderr)
    else:
        for d in sorted(live - posted):   # keep posted.txt in step with the account
            record(args.posted_file, d)
        posted |= live
    has_copy = lambda d: (ROOT / "_carousels" / f"{d:03d}.json").exists()
    if args.day:
        candidates = [args.day]
    else:
        latest = latest_published_post()
        older = [d for d in published_posts() if d != latest]
        candidates = ([latest] if latest else []) + older   # today's first, then the oldest missed day
    for n in candidates:
        if n in posted:
            if n == candidates[0]:
                print(f"Day {n} is already on Instagram.", file=sys.stderr)
            continue
        if not has_copy(n):
            print(f"No carousel copy for day {n} yet.", file=sys.stderr)
            continue
        if n != candidates[0]:
            print(f"Catching up: day {n} never made it to Instagram.", file=sys.stderr)
        print(n); return
    print("none")


def cmd_post(args):
    n = args.day
    data = json.load(open(ROOT / "_carousels" / f"{n:03d}.json", encoding="utf-8"))
    slides = sorted(Path(args.slides_dir).glob(f"{n:03d}-*.jpg"))
    if not 2 <= len(slides) <= 10:
        sys.exit(f"Instagram carousels need 2 to 10 images; found {len(slides)}")
    urls = [f"{args.base_url.rstrip('/')}/{p.name}" for p in slides]

    me = ig_api.account()
    uid = me["id"]
    live = days_on_account(uid)
    if live and n in live:
        print(f"Day {n} is already on the account; not posting it again.")
        record(args.posted_file, n)
        return
    print(f"Posting day {n} as @{me['username']} ({len(urls)} slides)")
    for u in urls:
        wait_reachable(u)

    children = []
    for i, u in enumerate(urls, 1):
        cid = create(uid, f"slide {i}", image_url=u, is_carousel_item="true")
        wait_finished(cid, f"slide {i}")
        children.append(cid)
    parent = create(uid, "carousel", media_type="CAROUSEL", children=",".join(children), caption=data["caption"])
    wait_finished(parent, "carousel")

    if args.dry_run:
        print(f"Dry run: carousel container {parent} is ready but was NOT published.")
        return
    res, err = ig_api.request("POST", f"{uid}/media_publish", creation_id=parent)
    if err:
        # Instagram has answered "action is blocked" here although the post went live. Look before failing.
        print(f"Publish answered with an error, checking the account: {err}", file=sys.stderr)
        for wait in (20, 40, 60):
            time.sleep(wait)
            live = days_on_account(uid)
            if live and n in live:
                print(f"Day {n} is live on the account despite the error.")
                record(args.posted_file, n)
                return
        sys.exit(f"Day {n} was not published: {err}")
    link = call("GET", res["id"], fields="permalink").get("permalink", "")
    print(f"Published day {n}: {link}")
    record(args.posted_file, n)


def cmd_refresh(args):
    """Extend the long-lived token by 60 days; prints the new token for the workflow to store."""
    ig_api.account()   # find out which API the token belongs to
    if ig_api.KIND == "facebook":
        print("EAA… Facebook tokens can't be renewed this way; generate a new long-lived token before it expires.", file=sys.stderr)
        sys.exit(3)
    q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": ig_api.TOKEN})
    with urllib.request.urlopen(f"https://graph.instagram.com/refresh_access_token?{q}", timeout=60) as r:
        tok = json.load(r)
    print(tok["access_token"])
    print(f"Token valid for {int(tok.get('expires_in', 0)) // 86400} more days", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick"); p.add_argument("--day", type=int); p.add_argument("--posted-file")
    p = sub.add_parser("post"); p.add_argument("--day", type=int, required=True); p.add_argument("--slides-dir", required=True)
    p.add_argument("--base-url", required=True); p.add_argument("--posted-file"); p.add_argument("--dry-run", action="store_true")
    sub.add_parser("refresh")
    args = ap.parse_args()
    {"pick": cmd_pick, "post": cmd_post, "refresh": cmd_refresh}[args.cmd](args)


if __name__ == "__main__":
    main()
