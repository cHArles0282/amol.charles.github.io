#!/usr/bin/env python3
"""Build website posts, carousel slide data and the Instagram schedule from content/*.md.

Each content file holds one topic: YAML front matter (title, category, carousel slides,
Instagram caption) followed by the blog post body in Markdown.

Usage:
  python3 tools/build.py                 # write _posts/, build/slides.json, instagram/schedule.*
  node tools/render-slides.mjs           # render build/slides.json -> assets/carousels/NNN/*.jpg

Schedule settings (start date, weekdays) live in tools/schedule.yml.
"""
import csv, datetime as dt, json, pathlib, re, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT, POSTS = ROOT / "content", ROOT / "_posts"
cfg = yaml.safe_load((ROOT / "tools" / "schedule.yml").read_text())

def load():
    topics = []
    for f in sorted(CONTENT.glob("*.md")):
        text = f.read_text()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m:
            sys.exit(f"{f.name}: missing front matter")
        meta, body = yaml.safe_load(m.group(1)), m.group(2).strip() + "\n"
        for key in ("id", "title", "slug", "category", "excerpt", "carousel", "caption"):
            if key not in meta:
                sys.exit(f"{f.name}: missing '{key}'")
        n = len(meta["carousel"])
        if not 7 <= n <= 8:
            sys.exit(f"{f.name}: carousel has {n} slides, expected 7-8")
        words = len(re.sub(r"[#*>`|_-]", " ", body).split())
        meta.update(body=body, words=words, file=f.name)
        topics.append(meta)
    ids = [t["id"] for t in topics]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate topic ids")
    return topics

def schedule(topics):
    """Interleave categories round-robin so consecutive posts vary, then assign dates."""
    order = cfg["category_order"]
    buckets = {c: sorted([t for t in topics if t["category"] == c], key=lambda t: t["id"]) for c in order}
    unknown = {t["category"] for t in topics} - set(order)
    if unknown:
        sys.exit(f"categories not in schedule.yml: {unknown}")
    seq = []
    while any(buckets.values()):
        for c in order:
            if buckets[c]:
                seq.append(buckets[c].pop(0))
    day = dt.date.fromisoformat(str(cfg["start_date"]))
    weekdays = set(cfg["weekdays"])  # 0 = Monday
    for t in seq:
        while day.weekday() not in weekdays:
            day += dt.timedelta(days=1)
        t["date"] = day
        day += dt.timedelta(days=1)
    return seq

def main():
    topics = schedule(load())
    base = cfg["site_url"].rstrip("/")
    POSTS.mkdir(exist_ok=True)
    for old in POSTS.glob("*.md"):
        old.unlink()
    slides, rows = [], []
    for t in topics:
        num = f"{t['id']:03d}"
        imgs = [f"/assets/carousels/{num}/{i+1:02d}.jpg" for i in range(len(t["carousel"]))]
        url = f"{base}/blog/{t['slug']}/"
        fm = {
            "title": t["title"],
            "date": f"{t['date']} {cfg['post_time']}",
            "categories": [t["category"]],
            "tags": t.get("tags", []),
            "excerpt": t["excerpt"],
            "topic_id": t["id"],
            "permalink": f"/blog/{t['slug']}/",
            "header": {"teaser": imgs[0]},
            "carousel": imgs,
        }
        (POSTS / f"{t['date']}-{t['slug']}.md").write_text(
            "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n\n" + t["body"])
        slides.append({"id": t["id"], "num": num, "category": t["category"], "slides": t["carousel"]})
        rows.append({
            "topic_id": t["id"], "date": str(t["date"]), "time": cfg["post_time"], "title": t["title"],
            "category": t["category"], "post_url": url,
            "image_urls": [base + p for p in imgs], "caption": t["caption"].strip() + f"\n\nFull article: link in bio",
            "words": t["words"],
        })
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build" / "slides.json").write_text(json.dumps({"brand": cfg["brand"], "handle": cfg["handle"], "topics": slides}, ensure_ascii=False, indent=1))
    ig = ROOT / "instagram"
    ig.mkdir(exist_ok=True)
    (ig / "schedule.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    with open(ig / "schedule.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["topic_id", "date", "time", "title", "category", "post_url", "image_urls", "caption"])
        for r in rows:
            w.writerow([r["topic_id"], r["date"], r["time"], r["title"], r["category"], r["post_url"], " ".join(r["image_urls"]), r["caption"]])
    short = [f"#{r['topic_id']} ({r['words']} words)" for r in rows if not 650 <= r["words"] <= 900]
    print(f"{len(rows)} topics built, {rows[0]['date']} to {rows[-1]['date']}")
    if short:
        print("word count outside 650-900:", ", ".join(short))

if __name__ == "__main__":
    main()
