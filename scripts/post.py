"""Publish due reels from schedule.json to Instagram (Instagram API with Instagram Login).

Only posts with status "scheduled" whose time has passed are published. After a
successful publish the entry gets status "posted", the permalink and the media id,
and the video file is removed from the repo (it is no longer needed for hosting).
Anything else ("check", "paused", "failed") is left alone.
"""
import datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://graph.instagram.com/v27.0"
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER = os.environ.get("IG_USER_ID", "")
BASE = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
DRY = os.environ.get("DRY_RUN") == "1"
MAX_LATE = dt.timedelta(hours=int(os.environ.get("MAX_LATE_HOURS", "6")))


def call(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""),
                                 data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}")


def publish(post):
    video_url = f"{BASE}/{post['file']}"
    extra = {"cover_url": f"{BASE}/{post['cover']}"} if post.get("cover") else {}
    c = call("POST", f"{USER}/media", media_type="REELS", video_url=video_url,
             caption=post["caption"], share_to_feed="true", **extra)
    cid = c["id"]
    for _ in range(60):  # wait up to ~10 minutes for Instagram to process the video
        s = call("GET", cid, fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"processing failed: {s}")
        time.sleep(10)
    else:
        raise RuntimeError("processing timed out")
    m = call("POST", f"{USER}/media_publish", creation_id=cid)
    info = call("GET", m["id"], fields="permalink")
    return m["id"], info.get("permalink", "")


def main():
    if not (TOKEN and USER and BASE):
        print("Secrets IG_ACCESS_TOKEN / IG_USER_ID or PUBLIC_BASE_URL missing: nothing to do.")
        return 0
    sched = json.load(open("schedule.json"))
    now = dt.datetime.now(dt.timezone.utc)
    changed = False; failures = 0
    for p in sched["posts"]:
        if p.get("status") != "scheduled":
            continue
        at = dt.datetime.fromisoformat(p["at"])
        if at > now:
            continue
        if now - at > MAX_LATE:
            p["status"] = "missed"; p["note"] = f"not posted: more than {MAX_LATE} late"; changed = True
            print("missed", p["id"]); continue
        print("publishing", p["id"], p["file"])
        if DRY:
            continue
        try:
            mid, link = publish(p)
            p.update(status="posted", media_id=mid, permalink=link,
                     posted_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
            if os.path.exists(p["file"]):
                os.remove(p["file"])
            print("posted", p["id"], link)
        except Exception as e:  # keep going with the other posts
            failures += 1
            p["attempts"] = p.get("attempts", 0) + 1
            p["last_error"] = str(e)[:500]
            if p["attempts"] >= 3:
                p["status"] = "failed"
            print("error", p["id"], e, file=sys.stderr)
        changed = True
    if changed:
        json.dump(sched, open("schedule.json", "w"), indent=2, ensure_ascii=False)
        open("schedule.json", "a").write("\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
