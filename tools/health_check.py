#!/usr/bin/env python3
"""Standalone zero-dependency live health check for https://thewartimereport.com.

Used by both GitHub Actions (CI post-deploy + scheduled 30-min runner) and KVM8 monitoring.
Exits 0 when all checks pass, 1 if any check fails.
"""
import datetime as dt
import json
import pathlib
import socket
import ssl
import sys
import urllib.error
import urllib.request

SITE = "https://thewartimereport.com"
WWW = "https://www.thewartimereport.com/"
WORKER = "https://wartime-subscribe.thewartimereport.workers.dev"
ROOT = pathlib.Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "content" / "reports"
CONFLICTS_DIR = ROOT / "content" / "conflicts"
UA = "TheWartimeReport-HealthCheck/1.0"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_req(url: str, method: str = "GET", headers: dict | None = None, body: bytes | None = None, follow: bool = True) -> tuple[int, dict, str]:
    req_headers = {"User-Agent": UA}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=20) as resp:
            text = resp.read(32768).decode("utf-8", errors="replace") if method != "HEAD" else ""
            return resp.status, dict(resp.headers), text
    except urllib.error.HTTPError as exc:
        text = exc.read(4096).decode("utf-8", errors="replace") if hasattr(exc, "read") else ""
        return exc.code, dict(exc.headers or {}), text
    except Exception as exc:
        return 0, {}, str(exc)


def tls_days_remaining(host: str) -> tuple[int | None, str | None]:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=15) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
        not_after = cert.get("notAfter")
        exp = dt.datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=dt.timezone.utc)
        return (exp - dt.datetime.now(dt.timezone.utc)).days, None
    except Exception as exc:
        return None, str(exc)


def latest_day_num() -> int | None:
    nums = []
    if REPORTS_DIR.is_dir():
        for p in REPORTS_DIR.glob("day-*.md"):
            try:
                nums.append(int(p.stem.split("-")[1]))
            except Exception:
                pass
    return max(nums) if nums else None


def conflict_slugs() -> list[str]:
    if not CONFLICTS_DIR.is_dir():
        return []
    return sorted(p.stem for p in CONFLICTS_DIR.glob("*.json"))


def main() -> None:
    failures: list[str] = []
    checks: dict = {}

    latest = latest_day_num()
    slugs = conflict_slugs()
    routes = [
        "/",
        "/conflicts/",
        "/conflicts/archive.html",
        "/reports/",
        "/pages/timeline.html",
        "/feed.xml",
        "/sitemap.xml",
        "/robots.txt",
        "/assets/css/style.css",
        "/assets/js/site.js",
        "/assets/js/search-index.json",
        "/images/og-image.png",
    ]
    routes += [f"/conflicts/{slug}.html" for slug in slugs]
    if latest:
        routes.append(f"/reports/day-{latest}.html")

    for path in routes:
        need_body = path in ("/", "/conflicts/", "/feed.xml", "/sitemap.xml", f"/reports/day-{latest}.html")
        code, _, text = http_req(SITE + path, method="GET" if need_body else "HEAD")
        checks[path] = code
        if code != 200:
            failures.append(f"{path} returned HTTP {code}")
        elif path == f"/reports/day-{latest}.html" and f"Day {latest}" not in text:
            failures.append(f"{path} missing 'Day {latest}' in HTML")
        elif path == "/conflicts/" and "Active conflicts" not in text:
            failures.append("/conflicts/ missing 'Active conflicts' heading")
        elif path == "/feed.xml" and "<rss" not in text:
            failures.append("/feed.xml missing <rss root element")
        elif path == "/sitemap.xml":
            if "/conflicts/" not in text:
                failures.append("/sitemap.xml missing /conflicts/ URL")
            if latest and f"/reports/day-{latest}.html" not in text:
                failures.append(f"/sitemap.xml missing /reports/day-{latest}.html")

    www_code, www_hdrs, _ = http_req(WWW, method="HEAD", follow=False)
    loc = www_hdrs.get("Location") or www_hdrs.get("location") or ""
    checks["www_redirect"] = f"{www_code} -> {loc}"
    if www_code not in (301, 302, 308) or not loc.startswith(SITE):
        failures.append(f"www redirect broken ({www_code} -> {loc})")

    days, tls_err = tls_days_remaining("thewartimereport.com")
    checks["tls_days_remaining"] = days
    if tls_err or days is None:
        failures.append(f"TLS check failed: {tls_err}")
    elif days < 14:
        failures.append(f"TLS certificate expires in {days} days")

    opt_code, opt_hdrs, _ = http_req(
        WORKER,
        method="OPTIONS",
        headers={"Origin": SITE, "Access-Control-Request-Method": "POST"},
    )
    acao = opt_hdrs.get("Access-Control-Allow-Origin") or opt_hdrs.get("access-control-allow-origin") or ""
    checks["worker_options"] = opt_code
    if opt_code not in (200, 204) or acao != SITE:
        failures.append(f"subscribe worker OPTIONS/CORS failed ({opt_code}, ACAO={acao!r})")

    post_code, _, post_body = http_req(
        WORKER,
        method="POST",
        headers={"Origin": SITE, "Content-Type": "application/json"},
        body=b'{"email":"invalid"}',
    )
    checks["worker_post_invalid"] = post_code
    if post_code != 400:
        failures.append(f"subscribe worker validation probe returned HTTP {post_code}: {post_body[:120]}")

    result = {
        "status": "fail" if failures else "ok",
        "checked_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "latest_day": latest,
        "tls_days_remaining": days,
        "checks": checks,
        "failures": failures,
    }
    print(json.dumps(result, indent=2))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
