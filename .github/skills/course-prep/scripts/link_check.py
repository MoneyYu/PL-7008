"""Course-prep link & video checker.

Verifies every URL destined for a course README/docs:
  * regular URLs  -> HTTP status, final URL after redirects, and <title>
  * YouTube URLs  -> YouTube oEmbed (title + author_name + author_url), which
                     doubles as a liveness check (oEmbed 404 == unavailable)

This supports the two Phase-2 quality gates:
  1. Links are verified *semantically* (status + final URL + title), not just 200.
  2. Videos are confirmed LIVE and on an OFFICIAL Microsoft channel.

Usage:
    python link_check.py urls.txt

Input file: one entry per line, either "label | url" or just "url".
Blank lines and lines starting with '#' are ignored.

Notes:
  * Prints UTF-8 (so localized zh-tw/zh-cn titles render on any console).
  * A 200 that redirects to a generic hub/browse page (e.g. .../training/browse/)
    means the specific page no longer exists -- treat as NOT FOUND and drop it.
  * Known-good redirects: aka.ms short links, GitHub archive -> codeload,
    and the learn.microsoft.com "/copilot/microsoft-365/" -> "/microsoft-365/copilot/"
    move. Keep the *final* URL in the README.
  * oEmbed returns 403 (not 404) when a video exists but has embedding disabled;
    you then cannot confirm the channel automatically -- verify by hand or drop.
"""
import sys
import re
import json
import urllib.request
import urllib.error
import urllib.parse

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)

# Stable channel IDs for official Microsoft channels referenced by this repository.
# Resolve each oEmbed author_url to its canonical /channel/<id> URL at runtime and
# never authorize solely from the mutable display name.
OFFICIAL_CHANNEL_IDS = {
    "UCFs5990vNpA2C2ijzgiJ59Q": "Microsoft Learn",
    "UCgc3NEslE8oISOEawhcpMCA": "Microsoft Power Platform",
    "UCsMica-v34Irf9KVTh6xx-g": "Microsoft Developer",
    "UCJ9905MRHxwLZ2jeNQGIWxA": "Microsoft Mechanics",
}
CANONICAL_CHANNEL_RE = re.compile(
    r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']'
    r'https://(?:www\.)?youtube\.com/channel/(UC[0-9A-Za-z_-]{22})["\']'
)


def fetch(url, timeout=25, max_bytes=200000):
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), r.read(max_bytes).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:  # noqa: BLE001
        return f"ERR:{type(e).__name__}", url, ""


def yt_id(url):
    parts = urllib.parse.urlsplit(url)
    host = (parts.hostname or "").casefold().rstrip(".")
    if host == "youtu.be":
        candidate = parts.path.lstrip("/").split("/", 1)[0]
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        if parts.path == "/watch":
            candidate = urllib.parse.parse_qs(parts.query).get("v", [""])[0]
        else:
            match = re.fullmatch(r"/(?:embed|shorts|live)/([A-Za-z0-9_-]{11})/?", parts.path)
            candidate = match[1] if match else ""
    else:
        candidate = ""
    return candidate if re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate or "") else None


def video_redirect_matches(final_url, expected_video_id):
    return yt_id(final_url) == expected_video_id


def canonical_channel_id(author_url):
    if not author_url:
        return "", "missing author_url"
    status, _, body = fetch(author_url, max_bytes=2_000_000)
    if status != 200:
        return "", f"author status={status}"
    match = CANONICAL_CHANNEL_RE.search(body)
    if not match:
        return "", "canonical channel ID missing"
    return match[1], ""


def clean_output(value):
    return re.sub(r"\s+", " ", str(value)).replace(" | ", " / ").strip()


def oembed(original_url, vid):
    page_status, final_url, _ = fetch(original_url)
    if page_status != 200:
        return f"DEAD/UNAVAILABLE (original URL status={page_status})"
    if not video_redirect_matches(final_url, vid):
        return f"DEAD/UNAVAILABLE (original URL did not resolve to video {vid}: {final_url})"
    status, _, body = fetch(
        f"https://www.youtube.com/oembed?url=https://youtu.be/{vid}&format=json")
    if status == 200 and body:
        try:
            d = json.loads(body)
            author = clean_output(d.get("author_name", ""))
            title = clean_output(d.get("title", ""))
            channel_id, channel_error = canonical_channel_id(d.get("author_url", ""))
            if not author or not title:
                return "LIVE | (parse error: missing author or title)"
            if channel_error:
                return f"LIVE | (channel parse error: {channel_error})"
            official = "OFFICIAL" if channel_id in OFFICIAL_CHANNEL_IDS else "!!CHECK-CHANNEL!!"
            return (
                f"LIVE | {official} | {author} | {channel_id} | "
                f"{clean_output(original_url)} | HTTP 200 | {title}"
            )
        except Exception:  # noqa: BLE001
            return "LIVE | (parse error)"
    return f"DEAD/UNAVAILABLE (oEmbed status={status})"


def title_of(body):
    m = TITLE_RE.search(body)
    return re.sub(r"\s+", " ", m.group(1)).strip()[:110] if m else ""


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    with open(sys.argv[1], encoding="utf-8") as f:
        lines = [ln.strip() for ln in f
                 if ln.strip() and not ln.strip().startswith("#")]
    for ln in lines:
        label, url = ([x.strip() for x in ln.split("|", 1)]
                      if "|" in ln else ("", ln))
        vid = yt_id(url)
        if vid:
            print(f"[VIDEO] {label or vid}: {oembed(url, vid)}")
            continue
        status, final, body = fetch(url)
        redir = "" if final == url else f"  ->FINAL: {final}"
        print(f"[{status}] {label or url}")
        print(f"    url: {url}{redir}")
        print(f"    title: {title_of(body)}")


if __name__ == "__main__":
    main()
