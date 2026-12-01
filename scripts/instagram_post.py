#!/usr/bin/env python3
"""Publish the day's carousel to Instagram through the Instagram API (Instagram Login).

Steps, run by .github/workflows/instagram-carousel.yml:
  pick   -> print the post number whose carousel should go out today (latest blog post not yet on Instagram)
  post   -> create the carousel from slide URLs and publish it (or stop before publishing with --dry-run)

Environment:
  IG_ACCESS_TOKEN  long-lived Instagram user access token (GitHub secret)
  IG_API_VERSION   optional, defaults to v21.0
"""
import argparse, glob, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = f"https://graph.instagram.com/{os.environ.get('IG_API_VERSION', 'v21.0')}"


def latest_published_post():
    posts = sorted((ROOT / "_posts").glob("*.md"))
    if not posts:
        return None
    m = re.search(r"(?m)^queue_number: (\d+)$", posts[-1].read_text(encoding="utf-8"))
    return int(m.group(1)) if m else None


def call(method, path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        body = body.replace(os.environ["IG_ACCESS_TOKEN"], "***")
        sys.exit(f"Instagram API error on {method} {path}: HTTP {e.code} {body}")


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
    n = args.day or latest_published_post()
    posted = set()
    if args.posted_file and os.path.exists(args.posted_file):
        posted = {int(x) for x in open(args.posted_file).read().split()}
    if not n:
        print("none"); return
    if n in posted:
        print(f"Day {n} is already on Instagram.", file=sys.stderr); print("none"); return
    if not (ROOT / "_carousels" / f"{n:03d}.json").exists():
        print(f"No carousel copy for day {n} yet.", file=sys.stderr); print("none"); return
    print(n)


def cmd_post(args):
    n = args.day
    data = json.load(open(ROOT / "_carousels" / f"{n:03d}.json", encoding="utf-8"))
    slides = sorted(Path(args.slides_dir).glob(f"{n:03d}-*.jpg"))
    if not 2 <= len(slides) <= 10:
        sys.exit(f"Instagram carousels need 2 to 10 images; found {len(slides)}")
    urls = [f"{args.base_url.rstrip('/')}/{p.name}" for p in slides]

    me = call("GET", "me", fields="user_id,username")
    uid = me["user_id"]
    print(f"Posting day {n} as @{me['username']} ({len(urls)} slides)")
    for u in urls:
        wait_reachable(u)

    children = []
    for i, u in enumerate(urls, 1):
        cid = call("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"]
        wait_finished(cid, f"slide {i}")
        children.append(cid)
    parent = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(children), caption=data["caption"])["id"]
    wait_finished(parent, "carousel")

    if args.dry_run:
        print(f"Dry run: carousel container {parent} is ready but was NOT published.")
        return
    media = call("POST", f"{uid}/media_publish", creation_id=parent)["id"]
    link = call("GET", media, fields="permalink").get("permalink", "")
    print(f"Published day {n}: {link}")
    if args.posted_file:
        with open(args.posted_file, "a") as f:
            f.write(f"{n}\n")


def cmd_refresh(args):
    """Extend the long-lived token by 60 days; prints the new token for the workflow to store."""
    q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": os.environ["IG_ACCESS_TOKEN"]})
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
