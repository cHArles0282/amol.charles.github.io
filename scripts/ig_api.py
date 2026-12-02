"""Shared Instagram API helper for instagram_post.py and instagram_insights.py.

Works with whatever token Meta issued in IG_ACCESS_TOKEN (IGAA... or EAA...). The token type is found by
testing it: graph.instagram.com first (Instagram Login), then graph.facebook.com (Facebook Login), where
the Instagram account is IG_USER_ID if set, otherwise found through the linked Facebook Page.
Stray spaces, line breaks, quotes or a "Bearer " prefix pasted with the token are removed.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request

VERSION = os.environ.get("IG_API_VERSION", "v21.0")


def _clean(raw):
    t = re.sub(r"\s+", "", raw or "")
    t = t.strip("\"'")
    return t[6:] if t.lower().startswith("bearer") else t


TOKEN = _clean(os.environ.get("IG_ACCESS_TOKEN", ""))
IG_BASE = os.environ.get("IG_API_BASE") or f"https://graph.instagram.com/{VERSION}"
FB_BASE = os.environ.get("IG_API_BASE_FB") or os.environ.get("IG_API_BASE") or f"https://graph.facebook.com/{VERSION}"
KIND, BASE = "instagram", IG_BASE   # settled by account()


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
    """Find which API accepts the token and return dict(id, username, followers_count, media_count)."""
    global KIND, BASE
    fields = "username,followers_count,media_count"
    if not TOKEN:
        sys.exit("IG_ACCESS_TOKEN is empty.")
    errors = []
    KIND, BASE = "instagram", IG_BASE
    d, err = request("GET", "me", fields="user_id," + fields)
    if d and d.get("user_id"):
        return {"id": d["user_id"], **{k: d.get(k) for k in fields.split(",")}}
    errors.append(f"Instagram API: {err}")
    KIND, BASE = "facebook", FB_BASE
    if os.environ.get("IG_USER_ID"):
        d, err = request("GET", os.environ["IG_USER_ID"], fields="id," + fields)
        if d and d.get("id"):
            return {"id": d["id"], **{k: d.get(k) for k in fields.split(",")}}
        errors.append(f"Facebook API with IG_USER_ID: {err}")
    pages, err = request("GET", "me/accounts", fields=f"name,instagram_business_account{{id,{fields}}}", limit=100)
    for p in (pages or {}).get("data", []):
        ig = p.get("instagram_business_account")
        if ig:
            return {"id": ig["id"], **{k: ig.get(k) for k in fields.split(",")}}
    errors.append(f"Facebook API page lookup: {err or 'no Page with a linked Instagram account'}")
    sys.exit(f"Neither Instagram nor Facebook accepted this token ({len(TOKEN)} characters, starts {TOKEN[:3]}...).\n"
             + "\n".join(errors) + "\nGenerate a new token and update the IG_ACCESS_TOKEN Actions secret.")
