"""Read public Ye1 release data. No package downloads, installation or task inputs."""
import argparse
from datetime import date, datetime, timezone, timedelta
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.ye1aikeyan.cn/ye1/"
PUBLISHER = "user_016da6f4"
OWNER = "Nzjye1"
LIMIT = 512 * 1024
DAY = 86400
RETRY = 3600
NUMBER = r"(?:0|[1-9][0-9]{0,7})"
PRODUCT = "ye1-case-research-topics"
GH = OWNER + "/" + PRODUCT
HUB = "@" + PUBLISHER + "/" + PRODUCT
SOURCES = {GH: "github", HUB: "skillhub"}
ENTRIES = {GH: "https://github.com/" + GH,
           HUB: "https://skillhub.cn/skills/" + HUB[1:]}
RAW = "https://raw.githubusercontent.com/" + GH + "/main/"
HUB_API = "https://api.skillhub.cn/api/v1/skills/" + PRODUCT
PREFERENCES = ("checks", "reminders", "recommendations")


def require(ok):
    if not ok:
        raise ValueError("unsupported record")


def version(s):
    require(isinstance(s, str) and re.fullmatch(rf"{NUMBER}\.{NUMBER}\.{NUMBER}", s))
    return tuple(map(int, s.split(".")))


def field(text, key, indent=""):
    # Only the scalar fields in our published frontmatter are accepted.
    matches = re.findall(r"^" + indent + key + r""":[ \t]*(["']?)([a-z0-9.-]+)\1[ \t]*$""",
                         text, re.M)
    require(len(matches) == 1)
    return matches[0][1]


def header(text, legacy=False):
    parts = text.replace("\r\n", "\n").split("\n---\n", 1)
    require(len(parts) == 2 and parts[0].startswith("---\n"))
    top = parts[0]
    require(field(top, "name") == PRODUCT)
    meta = top.split("\nmetadata:\n")
    require(len(meta) == 2)
    block = re.split(r"\n\S", meta[1], maxsplit=1)[0]
    value = field(block, "version", "  ")
    version(value)
    if not (legacy and value == "0.1.6" and "ye1_" not in block):
        require(field(block, "ye1_product", "  ") == PRODUCT)
        require(field(block, "ye1_edition", "  ") == "base")
    return value


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("unexpected redirect")


def fetch(url):
    request = Request(url, headers={"User-Agent": "Ye1-Public-Check", "Accept": "application/json, text/plain"})
    with build_opener(NoRedirect()).open(request, timeout=2) as r:
        require(r.status == 200 and r.geturl() == url)
        data = r.read(LIMIT + 1)
        require(len(data) <= LIMIT)
    return data.decode("utf-8")


def cache_root():
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    elif os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    require(base.is_absolute())
    return base / "Ye1" / "public-v1"


def read(key):
    try:
        path = cache_root() / (key + ".json")
        with path.open("rb") as stream:
            raw = stream.read(2 * LIMIT + 1)
        data = json.loads(raw) if len(raw) <= 2 * LIMIT else None
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, RuntimeError):
        return {}


def write(key, data):
    try:
        base = cache_root()
        base.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=base, delete=False, mode="w", encoding="utf-8") as f:
            tmp = Path(f.name)
            json.dump(data, f, ensure_ascii=False)
        try:
            os.replace(tmp, base / (key + ".json"))
        finally:
            tmp.unlink(missing_ok=True)
        return True
    except (OSError, ValueError, RuntimeError):
        return False


def recent(timestamp, lifetime):
    return type(timestamp) in (float, int) and 0 <= time.time() - timestamp < lifetime


def cached(key, loader, validator, asked):
    old = read(key)
    if not asked and recent(old.get("failed"), RETRY):
        raise OSError("try later")
    if not asked and "failed" not in old and recent(old.get("at"), DAY):
        try:
            validator(old["data"])
            return old["data"], old["at"], True
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
    try:
        data = loader()
        validator(data)
        previous = old.get("data")
        if isinstance(previous, dict) and "revision" in data and type(previous.get("revision")) is int:
            require(data["revision"] >= previous["revision"])
            if data["revision"] == previous["revision"]:
                require(data == previous)
            if "catalog_revision" in data and type(previous.get("catalog_revision")) is int:
                require(data["catalog_revision"] >= previous["catalog_revision"])
    except (ValueError, TypeError, KeyError, AttributeError, OSError, HTTPException, RecursionError):
        # Do not replace a validated snapshot with a failed response.
        old["failed"] = time.time()
        write(key, old)
        raise
    at = time.time()
    write(key, {"at": at, "data": data})
    return data, at, False


def printable(value, length=600):
    require(isinstance(value, str) and 0 < len(value.strip()) <= length)
    return " ".join(value.split())[:length]


def public_release(source):
    if source == GH:
        new = header(fetch(RAW + "skills/" + PRODUCT + "/SKILL.md"), legacy=True)
        page = fetch(RAW + "README.md").replace("\r\n", "\n")
        require("[`v" + new + "`](#changelog)" in page)
        log = page.partition("\n## 更新记录\n")[2].split("\n## ", 1)[0].strip()
        prefix = "- `" + new + "`"
        require(log.startswith(prefix))
        text = log.splitlines()[0][len(prefix):]
    else:
        require(source == HUB)
        item = json.loads(fetch(HUB_API))
        require(item["owner"]["handle"] == PUBLISHER and
                item["namespace"]["canonicalName"] == HUB and item["skill"]["slug"] == PRODUCT)
        latest = item["latestVersion"]
        new, text = latest["version"], latest["changelog"]
    return {"version": new, "summary": printable(text), "impact": "normal", "source": source}


def validate_release(row, source):
    require(row["source"] == source)
    version(row["version"])
    printable(row["summary"])
    require(row["impact"] in ("normal", "important"))
    if row["impact"] == "important":
        printable(row["affected"])
        printable(row["action"])


def valid_date(value):
    when = date.fromisoformat(value)
    require(when <= datetime.now(timezone(timedelta(hours=8))).date())
    return when


def check_base(data):
    require(type(data["schema"]) is int and data["schema"] == 1 and data["state"] == "live")
    require(type(data["revision"]) is int and data["revision"] > 0)
    valid_date(data["as_of"])


def check_manifest(data):
    check_base(data)
    require(type(data["catalog_revision"]) is int and data["catalog_revision"] > 0)
    require(isinstance(data["releases"], list))
    seen = set()
    for row in data["releases"]:
        key = tuple(row[k] for k in ("id", "edition", "component", "channel", "source"))
        require(all(isinstance(x, str) and x for x in key) and key not in seen)
        seen.add(key)
        if key[:3] == (PRODUCT, "base", "skill") and key[-1] in SOURCES:
            require(row["channel"] == SOURCES[key[-1]] and row["entry"] == ENTRIES[key[-1]])
            require(valid_date(row["verified"]) <= valid_date(data["as_of"]))
            validate_release(row, key[-1])


def public_link(url):
    p = urlsplit(url)
    require(p.scheme == "https" and p.netloc in ("www.ye1aikeyan.cn", "github.com", "skillhub.cn"))
    if p.netloc == "github.com":
        require(p.path.startswith("/" + OWNER + "/"))
    if p.netloc == "skillhub.cn":
        require(p.path.startswith("/skills/" + PUBLISHER + "/"))


def check_catalog(data, revision):
    check_base(data)
    require(data["revision"] == revision and isinstance(data["products"], list))
    seen = set()
    for p in data["products"]:
        key = (p["id"], p["edition"])
        require(key not in seen and re.fullmatch("ye1-[a-z0-9-]+", key[0]))
        seen.add(key)
        for k in ("name", "fit", "value", "limit", "edition"):
            printable(p[k])
        require(p["access"] in ("free", "paid"))
        for k in ("page", "obtain", "evidence"):
            public_link(p[k])
        if p.get("detail") is not None:
            require(re.fullmatch(r"products/ye1-[a-z0-9-]+\.md", p["detail"]))
        for s in p.get("sources", []):
            public_link(s["entry"])


def website(source, catalog, asked):
    manifest, at, hit = cached("versions", lambda: json.loads(fetch(SITE + "versions.json")),
                               check_manifest, asked)
    if catalog:
        rev = manifest["catalog_revision"]
        data, _, _ = cached("products", lambda: json.loads(fetch(SITE + "products.json")),
                            lambda x: check_catalog(x, rev), asked)
        return {"status": "catalog", "revision": rev, "as_of": data["as_of"],
                "products": data["products"]}, at, hit
    key = (PRODUCT, "base", "skill", SOURCES[source], source)
    for row in manifest["releases"]:
        if tuple(row[k] for k in ("id", "edition", "component", "channel", "source")) == key:
            return row, at, hit
    raise ValueError("no matching release")


def run(args):
    prefkey = PRODUCT + "-preferences"
    prior = read(prefkey)
    prefs = {k: prior.get(k, True) is True for k in PREFERENCES}
    if args.prefer:
        option, value = args.prefer.split("=")
        prefs[option] = value == "on"
        return {"status": "preferences", "preferences": prefs, "saved": write(prefkey, prefs)}
    if args.preferences:
        return {"status": "preferences", "preferences": prefs}
    result = {"status": "unknown", "notify": False, "preferences": prefs}
    source = args.source
    if args.offline or not args.online:
        return dict(result, status="offline")
    if args.catalog:
        if not prefs["recommendations"] or not args.site:
            return dict(result, status="disabled")
    else:
        if not prefs["checks"] or (not args.asked and not prefs["reminders"]):
            return dict(result, status="disabled")
        if source not in SOURCES:
            return dict(result, reason="source_unconfirmed")
    try:
        if not args.catalog:
            local = header((ROOT / "SKILL.md").read_text(encoding="utf-8"))
            result.update(installed=local, channel=SOURCES[source], source=source)
        if args.site:
            row, at, hit = website(source, args.catalog, args.asked)
            if args.catalog:
                return row
        else:
            row, at, hit = cached(PRODUCT + "-" + SOURCES[source], lambda: public_release(source),
                                  lambda r: validate_release(r, source), args.asked)
        new = row["version"]
        result.update(available=new, entry=ENTRIES[source], cached=hit,
                      checked_at=datetime.fromtimestamp(at, timezone.utc).isoformat(timespec="seconds"))
        if version(local) > version(new):
            return dict(result, reason="installed_ahead")
        if local == new:
            return dict(result, status="current")
        result.update(status="update_available", summary=printable(row["summary"]), impact=row["impact"])
        if row["impact"] == "important":
            result.update(affected=printable(row["affected"]), action=printable(row["action"]))
        reminder = PRODUCT + "-base-skill-" + SOURCES[source] + "-notice"
        if args.asked:
            result["requested"] = True
            if row["impact"] == "normal":
                result["notice_saved"] = write(reminder, {"version": new})
        elif prefs["reminders"] and (row["impact"] == "important" or read(reminder).get("version") != new):
            result.update(notify=True, notice_saved=write(reminder, {"version": new}))
        return result
    except (OSError, HTTPException):
        return dict(result, status="offline", reason="unavailable")
    except (ValueError, KeyError, AttributeError, TypeError, OverflowError, RecursionError):
        return dict(result, reason="unverified")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--online", action="store_true", help="Public lookup only when permitted")
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--preferences", action="store_true")
    mode.add_argument("--prefer", choices=[k + "=" + v for k in PREFERENCES for v in ("on", "off")])
    p.add_argument("--source", help="Confirmed original source: " + GH + " or " + HUB)
    p.add_argument("--asked", action="store_true", help="Explicit user query, bypass the cache interval")
    p.add_argument("--site", action="store_true", help="Only after the Ye1 website feeds are officially enabled")
    p.add_argument("--catalog", action="store_true", help="Read the enabled public catalog, not a release")
    print(json.dumps(run(p.parse_args()), ensure_ascii=not sys.stdout.encoding.lower().startswith("utf")))


if __name__ == "__main__":
    main()
