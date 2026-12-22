#!/usr/bin/env python3
"""One-time cleanup: delete 6 duplicate carousels (Days 10, 11, 12, 13, 15, 16).

Each pair maps the copy to delete -> the copy to keep. A post is deleted only if the kept copy
is found on the account, and both copies carry the same "Day N" in the caption.
"""
import json, re, sys, urllib.error, urllib.parse, urllib.request
import ig_api

PAIRS = {  # delete : keep
    "DgwdEPaDmJM": "DgwWfdlkaB_",   # Day 10
    "DgzOmyfFyrc": "DgzJh8_murJ",   # Day 11
    "Dg1zpZIkTva": "Dg1t-sbFKGt",   # Day 12
    "Dg4MVdRDA6_": "Dg4I9OcoPa1",   # Day 13
    "Dg9_4SYFGKW": "Dg952wvl_Dk",   # Day 15
    "DhAEUcFFKdM": "DhAAxpvjc54",   # Day 16
}
DAY = re.compile(r"Day (\d+) of 100")


def code(permalink):
    return permalink.rstrip("/").split("/")[-1]


def delete(mid):
    url = f"{ig_api.BASE}/{mid}?" + urllib.parse.urlencode({"access_token": ig_api.TOKEN})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="DELETE"), timeout=60) as r:
            return r.read().decode()[:200], None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code} {e.read().decode(errors='replace').replace(ig_api.TOKEN, '***')[:400]}"


me = ig_api.account()
media, page = {}, ig_api.must("GET", f"{me['id']}/media", fields="id,permalink,caption,timestamp", limit=100)
while True:
    for m in page.get("data", []):
        media[code(m.get("permalink", ""))] = m
    nxt = page.get("paging", {}).get("next")
    if not nxt:
        break
    page = ig_api.must("GET", nxt)
print(f"@{me.get('username')}: {len(media)} posts found")

failed = 0
for bad, keep in PAIRS.items():
    b, k = media.get(bad), media.get(keep)
    if not b:
        print(f"{bad}: not found (already deleted?)"); continue
    if not k:
        print(f"{bad}: SKIPPED, the copy to keep ({keep}) was not found"); failed += 1; continue
    db, dk = DAY.search(b.get("caption") or ""), DAY.search(k.get("caption") or "")
    if not db or not dk or db.group(1) != dk.group(1):
        print(f"{bad}: SKIPPED, captions don't show the same day"); failed += 1; continue
    out, err = delete(b["id"])
    if err:
        print(f"{bad} (Day {db.group(1)}, {b['timestamp']}): DELETE FAILED {err}"); failed += 1
    else:
        print(f"{bad} (Day {db.group(1)}, {b['timestamp']}): deleted {out}; kept {keep}")
sys.exit(1 if failed else 0)
