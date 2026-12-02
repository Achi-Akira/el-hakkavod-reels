"""Extend the long-lived Instagram token (valid 60 days) and store the new one as a repo secret.

Needs the GH_PAT secret (a fine-grained token with "Secrets: read and write" on this repo).
Without it, this only prints how many days the token has left.
"""
import json, os, subprocess, sys, urllib.request
tok = os.environ.get("IG_ACCESS_TOKEN", "")
if not tok:
    print("IG_ACCESS_TOKEN not set"); sys.exit(0)
with urllib.request.urlopen("https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=" + tok, timeout=60) as r:
    d = json.load(r)
days = int(d.get("expires_in", 0)) // 86400
print(f"token refreshed, valid for about {days} days")
if os.environ.get("GH_TOKEN"):
    subprocess.run(["gh", "secret", "set", "IG_ACCESS_TOKEN", "--body", d["access_token"]], check=True)
    print("IG_ACCESS_TOKEN secret updated")
else:
    print("GH_PAT not set: the secret was not updated. Paste a new token before it expires.")
