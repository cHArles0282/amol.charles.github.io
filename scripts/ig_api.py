"""Shared Instagram API helper for instagram_post.py and instagram_insights.py.

Accepts either kind of token in IG_ACCESS_TOKEN:
  IGAA...  Instagram API with Instagram Login  -> graph.instagram.com
  EAA...   Instagram API with Facebook Login   -> graph.facebook.com (finds the Instagram account
           through the linked Facebook Page, or uses IG_USER_ID if set)
Stray spaces, line breaks, quotes or a "Bearer " prefix pasted with the token are removed.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request

VERSION = os.environ.get("IG_API_VERSION", "v21.0")


def _clean(raw):
    t = re.sub(r"\s+", "", raw or "")
    t = t.strip("\"'")
    return t[6:] if t.lower().startswith("bearer") else t


TOKEN = _clean(os.environ.get("IG_ACCESS_TOKEN", ""))
KIND = "facebook" if TOKEN.startswith("EAA") else "instagram"
BASE = os.environ.get("IG_API_BASE") or (
    f"https://graph.facebook.com/{VERSION}" if KIND == "facebook" else f"https://graph.instagram.com/{VERSION}")


def request(method, path, **params):
    """Returns (json, None) or (None, error text). The token never appears in error text."""
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params)
    url = path if path.startswith("http") else f"{BASE}/{path}"
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(f"{url}{sep}{data}") if method == "GET" else urllib.request.Request(url, data=data.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace").replace(TOKEN, "***") if TOKEN else e.read().decode(errors="replace")
        return None, f"HTTP {e.code} {body[:500]}"


def must(method, path, **params):
    data, err = request(method, path, **params)
    if err:
        hint = ""
        if '"code":190' in err:
            hint = (f"\nThe token was rejected (it looks like an {'EAA… Facebook' if KIND == 'facebook' else 'Instagram'} token, "
                    f"{len(TOKEN)} characters). Generate a new one and save it as the IG_ACCESS_TOKEN Actions secret.")
        sys.exit(f"Instagram API error on {method} {path}: {err}{hint}")
    return data


def account():
    """Returns dict(id, username, followers_count, media_count) for the Instagram account behind the token."""
    fields = "username,followers_count,media_count"
    if not TOKEN:
        sys.exit("IG_ACCESS_TOKEN is empty.")
    if KIND == "instagram":
        d = must("GET", "me", fields="user_id," + fields)
        return {"id": d["user_id"], **{k: d.get(k) for k in fields.split(",")}}
    if os.environ.get("IG_USER_ID"):
        d = must("GET", os.environ["IG_USER_ID"], fields="id," + fields)
        return {"id": d["id"], **{k: d.get(k) for k in fields.split(",")}}
    pages = must("GET", "me/accounts", fields=f"name,instagram_business_account{{id,{fields}}}", limit=100)
    for p in pages.get("data", []):
        ig = p.get("instagram_business_account")
        if ig:
            return {"id": ig["id"], **{k: ig.get(k) for k in fields.split(",")}}
    sys.exit("This Facebook token can't see a Page with a linked Instagram account. Add the pages_show_list and "
             "pages_read_engagement permissions, or add an IG_USER_ID secret with the Instagram account's ID.")
