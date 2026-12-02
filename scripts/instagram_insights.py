#!/usr/bin/env python3
"""Weekly Instagram report for the 100 Days of Fiber series.

Reads the account behind IG_ACCESS_TOKEN (Instagram API with Instagram Login; needs the
instagram_business_basic and instagram_business_manage_insights permissions) and writes a Markdown
report: followers, account reach for the last 7 days, every series carousel posted in the last
7 days with reach/saves/shares/likes/comments, and the all-time top posts by saves.

Usage: python scripts/instagram_insights.py [--days 7] [--out report.md]
"""
import argparse, datetime as dt, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = os.environ.get("IG_API_BASE", f"https://graph.instagram.com/{os.environ.get('IG_API_VERSION', 'v21.0')}")
DAY_RE = re.compile(r"Day (\d+) of 100 Days of Fiber")
MEDIA_METRICS = ["reach", "saved", "shares", "total_interactions", "views"]


def get(path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace").replace(os.environ["IG_ACCESS_TOKEN"], "***")
        return None, f"HTTP {e.code}: {body[:300]}"


def media_insights(mid):
    """Ask for all metrics at once; if Instagram rejects one, fall back to one metric at a time."""
    data, err = get(f"{mid}/insights", metric=",".join(MEDIA_METRICS))
    out = {}
    if data:
        for m in data.get("data", []):
            out[m["name"]] = (m.get("values") or [{}])[0].get("value", m.get("total_value", {}).get("value"))
        return out, None
    for metric in MEDIA_METRICS:
        d, _ = get(f"{mid}/insights", metric=metric)
        if d and d.get("data"):
            m = d["data"][0]
            out[metric] = (m.get("values") or [{}])[0].get("value", m.get("total_value", {}).get("value"))
    return out, (None if out else err)


def topic(day):
    f = ROOT / "_carousels" / f"{day:03d}.json"
    return json.load(open(f, encoding="utf-8"))["slides"][0]["title"] if f.exists() else ""


def n(v):
    return "–" if v is None else f"{v:,}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--out", default="instagram-weekly-report.md")
    args = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=args.days)
    notes = []

    me, err = get("me", fields="user_id,username,followers_count,media_count")
    if not me:
        sys.exit(f"Could not read the account: {err}")

    # Recent media (two pages is plenty for a 100-day series)
    media, page = [], get("me/media", fields="id,caption,media_type,timestamp,permalink,like_count,comments_count", limit=50)[0]
    while page:
        media += page.get("data", [])
        nxt = page.get("paging", {}).get("next")
        if not nxt or len(media) >= 150:
            break
        with urllib.request.urlopen(nxt, timeout=60) as r:
            page = json.load(r)

    rows = []
    for m in media:
        dm = DAY_RE.search(m.get("caption") or "")
        if not dm:
            continue
        ins, ierr = media_insights(m["id"])
        if ierr and "insights" not in " ".join(notes):
            notes.append("Some post insights could not be read. Check the token has the instagram_business_manage_insights permission.")
        reach, saved = ins.get("reach"), ins.get("saved")
        rows.append({
            "day": int(dm.group(1)), "topic": topic(int(dm.group(1))), "when": m["timestamp"][:10],
            "ts": dt.datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc),
            "link": m.get("permalink", ""), "reach": reach, "saved": saved, "shares": ins.get("shares"),
            "likes": m.get("like_count"), "comments": m.get("comments_count"), "views": ins.get("views"),
            "save_rate": (saved / reach * 100) if reach and saved is not None else None,
        })

    # Account-level numbers for the period (each metric fetched on its own so one failure doesn't hide the rest)
    acct = {}
    for metric in ["reach", "accounts_engaged", "total_interactions", "follower_count"]:
        params = dict(metric=metric, period="day", since=int(since.timestamp()), until=int(now.timestamp()))
        if metric != "follower_count":
            params["metric_type"] = "total_value"
        d, _ = get("me/insights", **params)
        if d and d.get("data"):
            x = d["data"][0]
            acct[metric] = x.get("total_value", {}).get("value") if "total_value" in x else sum(v.get("value", 0) for v in x.get("values", []))
    if "follower_count" not in acct:
        notes.append("Weekly new followers are not available yet: Instagram shows them once the account passes about 100 followers and the insights permission is granted.")

    week = sorted([r for r in rows if r["ts"] >= since], key=lambda r: r["day"])
    best = lambda key, pool: max((r for r in pool if r[key] is not None), key=lambda r: r[key], default=None)

    L = [f"# Instagram weekly report: @{me.get('username')}",
         f"Week ending {now:%d %b %Y} · 100 Days of Fiber", "",
         f"**Followers:** {n(me.get('followers_count'))}" + (f" (+{acct['follower_count']} this week)" if "follower_count" in acct else ""),
         f"**Reach (7 days):** {n(acct.get('reach'))} · **Accounts engaged:** {n(acct.get('accounts_engaged'))} · **Interactions:** {n(acct.get('total_interactions'))}",
         f"**Series posts on the account:** {len(rows)}", ""]
    if week:
        L += ["## This week's carousels", "",
              "| Day | Topic | Reach | Saves | Shares | Likes | Comments | Save rate |",
              "|---|---|---|---|---|---|---|---|"]
        for r in week:
            sr = "–" if r["save_rate"] is None else f"{r['save_rate']:.1f}%"
            L.append(f"| [{r['day']}]({r['link']}) | {r['topic']} | {n(r['reach'])} | {n(r['saved'])} | {n(r['shares'])} | {n(r['likes'])} | {n(r['comments'])} | {sr} |")
        L.append("")
        for label, key in [("Most saved", "saved"), ("Widest reach", "reach"), ("Most shared", "shares")]:
            b = best(key, week)
            if b and b[key]:
                L.append(f"- **{label}:** Day {b['day']}, {b['topic']} ({n(b[key])})")
        L.append("")
    else:
        L += ["_No series carousels were posted in the last 7 days._", ""]
    top = sorted([r for r in rows if r["saved"]], key=lambda r: r["saved"], reverse=True)[:5]
    if top:
        L += ["## All-time top 5 by saves", ""] + [f"{i}. Day {r['day']}, {r['topic']}: {n(r['saved'])} saves, {n(r['reach'])} reach" for i, r in enumerate(top, 1)] + [""]
    rated = [r for r in rows if r["save_rate"] is not None and (r["reach"] or 0) >= 50]
    if len(rated) >= 3:
        hi = max(rated, key=lambda r: r["save_rate"])
        L += ["## Takeaway", "", f"Day {hi['day']} ({hi['topic']}) has the best save rate so far at {hi['save_rate']:.1f}%. "
              "Topics like it are worth a follow-up post or a reel.", ""]
    if notes:
        L += ["## Notes", ""] + [f"- {x}" for x in notes] + [""]

    report = "\n".join(L)
    Path(args.out).write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
