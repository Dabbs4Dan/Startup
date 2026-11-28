#!/usr/bin/env python3
"""One-shot discovery probe (runs on GitHub; this sandbox can't reach these sites).

1. Truckstops: open Love's / Pilot / TA fuel pages, download their JS bundles, list every API-looking URL and
   any fuel-price JSON endpoints that answer. Also tries known candidate endpoints directly.
2. Wayback (for L2 history): count archived snapshots of gasprices.aaa.com/?state=XX per state since 2023, and parse
   a sample so we know if old state tables can be read.
Output: research/engine_room/probe_<utc>.json (committed by the workflow).
"""
import datetime, json, pathlib, re, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "research" / "engine_room"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
      "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9"}
STATES = "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()


def get(url, timeout=25, headers=None):
    try:
        req = urllib.request.Request(url, headers={**UA, **(headers or {})})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, (e.read() or b"").decode("utf-8", "replace")[:400], {}
    except Exception as e:  # noqa
        return None, str(e)[:300], {}


PAGES = {
    "loves": "https://www.loves.com/en/location-and-fuel-price-search",
    "pilot": "https://www.pilotflyingj.com/fuel-prices",
    "ta": "https://www.ta-petro.com/location/all-locations",
}
CANDIDATES = [
    "https://www.loves.com/api/sitecore/StoreSearch/SearchStoresWithDetail?pageNumber=0&top=5&lat=35.4676&lng=-97.5164",
    "https://www.loves.com/api/fetch_stores",
    "https://apiservices.loves.com/api/stores/search?latitude=35.4676&longitude=-97.5164&radius=100",
    "https://apiservices.loves.com/locations",
    "https://www.pilotflyingj.com/api/fuel-prices",
    "https://www.pilotflyingj.com/fuel-prices.json",
    "https://locations.pilotflyingj.com/api/getAsyncLocations",
    "https://www.ta-petro.com/api/locations",
]


def truckstops():
    res = {}
    for name, url in PAGES.items():
        st, html, hdr = get(url)
        scripts = sorted(set(re.findall(r'<script[^>]+src="([^"]+)"', html or "")))[:60]
        apis = set(re.findall(r'https?://[A-Za-z0-9.-]*(?:api|services|graphql|contentstack|algolia)[A-Za-z0-9./_?=&%-]*', html or ""))
        paths = set(re.findall(r'["\'](/api/[A-Za-z0-9/_.?=&-]+)["\']', html or ""))
        bundle_hits = {}
        for s in scripts:
            u = urllib.parse.urljoin(url, s)
            if not any(k in u for k in ("_next", "static", "chunk", "main", "app", "bundle", ".js")):
                continue
            bst, js, _ = get(u, timeout=20)
            if bst != 200 or not js:
                continue
            hits = set(re.findall(r'https?://[A-Za-z0-9.-]*(?:api|services|graphql|contentstack)[A-Za-z0-9./_?=&%{}$-]*', js))
            hits |= set(re.findall(r'["\'`](/api/[A-Za-z0-9/_.?=&{}$-]+)["\'`]', js))
            fuel = set(re.findall(r'["\'`]([^"\'`]{0,80}(?:[Ff]uel[Pp]rice|fuelprice|fuel_price|dieselPrice|DieselPrice)[^"\'`]{0,80})["\'`]', js))
            if hits or fuel:
                bundle_hits[u[-90:]] = {"api": sorted(hits)[:40], "fuel_strings": sorted(fuel)[:15]}
            time.sleep(0.3)
        res[name] = {"status": st, "len": len(html or ""), "scripts": len(scripts), "page_apis": sorted(apis)[:40],
                     "page_api_paths": sorted(paths)[:40], "bundles": bundle_hits,
                     "next_data": bool(re.search(r'__NEXT_DATA__', html or "")),
                     "diesel_in_html": re.findall(r"[Dd]iesel[^$<]{0,60}\$\s?([0-9]\.[0-9]{2,3})", html or "")[:10]}
    cand = {}
    for u in CANDIDATES:
        st, body, hdr = get(u, timeout=20, headers={"Accept": "application/json"})
        cand[u] = {"status": st, "type": hdr.get("Content-Type", ""), "len": len(body or ""), "head": (body or "")[:300]}
    res["candidates"] = cand
    return res


def wayback():
    out = {"per_state_2026": {}, "per_state_since_2023": {}}
    for s in STATES:
        q = ("https://web.archive.org/cdx/search/cdx?url=gasprices.aaa.com/%3Fstate%3D" + s +
             "&output=json&fl=timestamp,statuscode&filter=statuscode:200&from=2023&collapse=timestamp:8")
        st, body, _ = get(q, timeout=40)
        try:
            rows = json.loads(body)[1:]
        except Exception:  # noqa
            rows = []
        days = sorted({r[0][:8] for r in rows})
        out["per_state_since_2023"][s] = len(days)
        out["per_state_2026"][s] = len([d for d in days if d.startswith("2026")])
        if s == "TX":
            out["tx_days_sample"] = days[-25:]
        time.sleep(1)
    # common days: dates where >= 45 states have a snapshot
    return out


def loves_deep():
    """Find how the Love's page asks for prices: grep their JS for search_stores / fuelPrices and try it."""
    st, html, _ = get(PAGES["loves"])
    out = {"snippets": [], "tries": {}}
    for src in sorted(set(re.findall(r'<script[^>]+src="([^"]+)"', html or ""))):
        u = urllib.parse.urljoin(PAGES["loves"], src)
        bst, js, _ = get(u, timeout=20)
        if bst != 200 or not js:
            continue
        for key in ("search_stores", "fuelPrices", "fetch_stores", "FuelPrice"):
            for m in re.finditer(key, js):
                out["snippets"].append({"file": u[-40:], "key": key, "ctx": js[max(0, m.start() - 400): m.start() + 400]})
                if len([x for x in out["snippets"] if x["key"] == key]) > 4:
                    break
    for u, body in (("https://www.loves.com/api/search_stores", None),
                    ("https://www.loves.com/api/search_stores?StoreNumbers=5", None),
                    ("https://www.loves.com/api/search_stores?storeNumbers=5,10", None)):
        try:
            req = urllib.request.Request(u, headers={**UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=25) as r:
                out["tries"][u] = {"status": r.status, "head": r.read().decode("utf-8", "replace")[:600]}
        except urllib.error.HTTPError as e:
            out["tries"][u] = {"status": e.code, "head": (e.read() or b"").decode("utf-8", "replace")[:300]}
        except Exception as e:  # noqa
            out["tries"][u] = {"error": str(e)[:200]}
    return out


def deep(name, page, extra_urls=()):
    """Generic deep look: every script (incl. modules / inline), API-looking strings near 'fuel' / 'price'."""
    st, html, _ = get(page)
    out = {"status": st, "len": len(html or ""), "script_srcs": [], "inline_json_keys": [], "hits": [], "tries": {}}
    srcs = sorted(set(re.findall(r'<script[^>]*\bsrc=["\']([^"\']+)', html or "")))
    srcs += sorted(set(re.findall(r'<link[^>]+rel=["\']modulepreload["\'][^>]+href=["\']([^"\']+)', html or "")))
    out["script_srcs"] = srcs[:60]
    for m in re.finditer(r'(window\.__[A-Z_]+__|__NUXT__|__INITIAL_STATE__|"fuelPrices"|dieselPrice|fuel_price)', html or ""):
        out["inline_json_keys"].append((html or "")[max(0, m.start() - 200): m.start() + 300])
        if len(out["inline_json_keys"]) > 5:
            break
    for src in srcs:
        u = urllib.parse.urljoin(page, src)
        bst, js, _ = get(u, timeout=25)
        if bst != 200 or not js:
            continue
        for m in re.finditer(r'(?i)(fuel ?prices?|diesel|/api/[a-z0-9/_-]*(?:fuel|price|location|store)[a-z0-9/_?=&{}$-]*)', js):
            ctx = js[max(0, m.start() - 250): m.start() + 250]
            if "http" in ctx or "/api" in ctx or "fetch(" in ctx or "graphql" in ctx:
                out["hits"].append({"file": u[-60:], "ctx": ctx})
            if len(out["hits"]) > 25:
                break
    for u in extra_urls:
        sst, body, hdr = get(u, timeout=25, headers={"Accept": "application/json"})
        out["tries"][u] = {"status": sst, "type": hdr.get("Content-Type", ""), "len": len(body or ""), "head": (body or "")[:500], "prices": re.findall(r"\$\s?([0-9]\.[0-9]{2,3})", body or "")[:20],
                          "diesel_ctx": [body[max(0, m.start()-150): m.start()+150] for m in re.finditer(r"(?i)diesel", body or "")][:4]}
    return out


def pilot_chunks():
    """SvelteKit loads code via inline import('/_app/immutable/...') - no <script src>. Follow every chunk, grep for price feeds."""
    page = "https://www.pilotflyingj.com/fuel-prices"
    st, html, _ = get(page)
    todo = {"/" + m.lstrip("./") if not m.startswith("http") else m
            for m in re.findall(r'["\']((?:https?://[^"\']+)?\.?/?_app/immutable/[^"\']+\.js)["\']', html or "")}
    if not todo:
        print("no _app chunks in page; script-ish refs:", re.findall(r'(?:src|href|import\()\s*=?\s*["\']([^"\']+\.js)', html or "")[:20])
    seen, hits = set(), []
    while todo and len(seen) < 120:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        bst, js, _ = get(urllib.parse.urljoin(page, path), timeout=20)
        if bst != 200 or not js:
            continue
        todo |= {urllib.parse.urljoin(path, m) if m.startswith(".") else m
                 for m in re.findall(r'["\']((?:\.{1,2}/|/_app/immutable/)[^"\']+\.js)["\']', js)}
        for m in re.finditer(r'(?i)(https?://[a-z0-9.-]+/[a-z0-9/_.{}$?=&-]*|/api/[a-z0-9/_.{}$?=&-]+|fuelprice|fuel_price|dieselprice|graphql)', js):
            ctx = js[max(0, m.start() - 200): m.start() + 250]
            if re.search(r"(?i)fuel|price|diesel|location|store", ctx):
                hits.append({"chunk": path[-50:], "match": m.group(0)[:150], "ctx": ctx})
    uniq = {}
    for h in hits:
        uniq.setdefault(h["match"], h)
    return {"chunks_read": len(seen), "hits": list(uniq.values())[:60]}


def pages_probe():
    """2026-11-28: read site terms + robots for the truckstop chains, and look inside Pilot's public fuel-price table
    (pilotcompany.com/fuel-prices: 936 stores, "Download Fuel Prices" link) so a recorder can be written."""
    import html as H
    res = {"robots": {}, "terms": {}, "pilot": {}}
    KEY = re.compile(r"robot|scrap|automat|crawl|spider|data.min|harvest|commercial|personal use|non-commercial|bot\b", re.I)

    def text_of(page):
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", page or "")
        return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", t))).strip()

    sites = {"pilot": "https://www.pilotcompany.com", "loves": "https://www.loves.com", "ta": "https://www.ta-petro.com"}
    for name, base in sites.items():
        st, body, _ = get(base + "/robots.txt")
        res["robots"][name] = {"status": st, "text": (body or "")[:5000]}
        st, home, _ = get(base + "/")
        links = sorted({urllib.parse.urljoin(base + "/", h) for h in re.findall(r'href="([^"]+)"', home or "")
                        if re.search(r"terms|legal|conditions|website-use", h, re.I)})
        res["terms"][name] = {"home_status": st, "links": links[:12], "pages": {}}
        for u in links[:5]:
            st2, page, _ = get(u)
            t = text_of(page)
            sents = [x.strip() for x in re.split(r"(?<=[.;:])\s+", t) if KEY.search(x)]
            res["terms"][name]["pages"][u] = {"status": st2, "len": len(t), "title": (re.findall(r"<title>(.*?)</title>", page or "", re.S) or [""])[0][:120],
                                              "key_sentences": [x[:600] for x in sents[:40]], "start": t[:1500]}
            time.sleep(0.5)
    url = "https://www.pilotcompany.com/fuel-prices"
    st, page, hdr = get(url)
    P = res["pilot"]
    P["status"], P["len"], P["content_type"] = st, len(page or ""), hdr.get("Content-Type")
    P["download_links"] = [m[:400] for m in re.findall(r'<a[^>]*>(?:(?!</a>).){0,200}Download Fuel Prices(?:(?!</a>).){0,50}</a>', page or "", re.S | re.I)][:4]
    P["hrefs_with_file"] = sorted({h for h in re.findall(r'href="([^"]+)"', page or "") if re.search(r"\.(csv|xlsx?|json|pdf)(\?|$)|download|fuel", h, re.I)})[:40]
    P["count_travel_center"] = len(re.findall(r"Travel Center|Flying J|One9", page or ""))
    P["count_store_numbers"] = len(set(re.findall(r"#(\d{2,5})\b", page or "")))
    i = (page or "").find("#907")
    P["around_907"] = (page or "")[max(0, i - 1500): i + 2500] if i >= 0 else None
    j = (page or "").find("<table")
    P["table_start"] = (page or "")[j: j + 3000] if j >= 0 else None
    inl = sorted(re.findall(r"<script[^>]*>(.*?)</script>", page or "", re.S), key=len, reverse=True)
    P["inline_scripts"] = [{"len": len(x), "start": x[:2500], "has_prices": len(re.findall(r"\d\.\d{3}", x))} for x in inl[:3]]
    P["tries"] = {}
    for u in (url + "/__data.json", url + "/__data.json?x-sveltekit-invalidated=01", "https://www.pilotcompany.com/api/fuel-prices",
              "https://www.pilotcompany.com/fuel-prices?page=2", "https://www.pilotcompany.com/fuel-prices.csv"):
        st2, body, h2 = get(u)
        P["tries"][u] = {"status": st2, "type": h2.get("Content-Type"), "len": len(body or ""), "start": (body or "")[:1500],
                         "store_numbers": len(set(re.findall(r"#(\d{2,5})\b", body or ""))), "prices": len(re.findall(r"\d\.\d{3}", body or ""))}
        time.sleep(0.5)
    for h in P["hrefs_with_file"]:
        if re.search(r"download|\.(csv|xlsx?)", h, re.I):
            u = urllib.parse.urljoin(url, h)
            st2, body, h2 = get(u)
            P["tries"][u] = {"status": st2, "type": h2.get("Content-Type"), "disposition": h2.get("Content-Disposition"), "len": len(body or ""), "start": (body or "")[:2000]}
    return res


def unflatten(a, i=0, depth=0):
    """SvelteKit's __data.json packs values in one flat list; dicts and lists hold positions in that list."""
    if isinstance(i, int) and i < 0:
        return None
    v = a[i]
    if depth > 12:
        return None
    if isinstance(v, dict):
        return {k: unflatten(a, x, depth + 1) for k, x in v.items()}
    if isinstance(v, list):
        if v and isinstance(v[0], str):
            return v[1:] and unflatten(a, v[1], depth + 1)       # typed value such as ["Date", idx]
        return [unflatten(a, x, depth + 1) for x in v]
    return v


def pilot_sample():
    st, body, _ = get("https://www.pilotcompany.com/fuel-prices/__data.json?x-sveltekit-invalidated=01", timeout=60)
    out = {"status": st, "len": len(body or "")}
    try:
        d = json.loads(body)
        out["node_types"] = [n.get("type") for n in d.get("nodes", [])]
        node = next(n for n in d["nodes"] if n.get("type") == "data" and isinstance(n.get("data"), list) and isinstance(n["data"][0], dict) and "fuelPrices" in n["data"][0])
        a = node["data"]
        full = unflatten(a, 0)
        fp = full["fuelPrices"]
        out["top_keys"] = list(full.keys())
        out["stores"] = len(fp) if isinstance(fp, list) else None
        out["first_three"] = fp[:3] if isinstance(fp, list) else fp
        out["store_keys"] = sorted({k for s in fp[:50] for k in (s.keys() if isinstance(s, dict) else [])}) if isinstance(fp, list) else None
        out["uses"] = node.get("uses")
    except Exception as e:  # noqa
        out["error"] = str(e)[:300]
        out["start"] = (body or "")[:1500]
    return out


def main():
    if "--pilotsample" in sys.argv:
        t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
        res = pilot_sample()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"probe_pilotsample_{t0}.json").write_text(json.dumps(res, indent=1, default=str))
        print(json.dumps(res, indent=1, default=str)[:4000])
        return
    if "--pages" in sys.argv:
        t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
        res = pages_probe()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"probe_pages_{t0}.json").write_text(json.dumps(res, indent=1))
        print(json.dumps({k: (v if k != "terms" else {n: x["links"] for n, x in v.items()}) for k, v in res.items() if k != "pilot"}, indent=1)[:3000])
        print("pilot", res["pilot"]["status"], res["pilot"]["len"], res["pilot"]["download_links"], res["pilot"]["count_store_numbers"])
        return
    if "--pilot" in sys.argv:
        t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
        res = pilot_chunks()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"probe_pilot_{t0}.json").write_text(json.dumps(res, indent=1))
        print("chunks read:", res["chunks_read"])
        for h in res["hits"]:
            print("HIT", h["chunk"], "::", h["match"], "::", h["ctx"][:300].replace("\n", " "))
        return
    if "--deep" in sys.argv:
        t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
        res = {
            "pilot": deep("pilot", "https://www.pilotflyingj.com/fuel-prices", [
                "https://www.pilotflyingj.com/api/locations", "https://www.pilotflyingj.com/api/stores",
                "https://www.pilotflyingj.com/fuel-prices/__data.json",
                "https://www.pilotflyingj.com/fuel-prices/__data.json?x-sveltekit-invalidated=01",
                "https://locations.pilotflyingj.com/__data.json"]),
            "ta": deep("ta", "https://www.ta-petro.com/location/all-locations", [
                "https://www.ta-petro.com/api/locations/coordinates/?",
                "https://www.ta-petro.com/api/locations/coordinates/?lat=36.16&lon=-86.78",
                "https://www.ta-petro.com/api/locations/coordinates/?lat=41.5&lon=-87.9",
                "https://www.ta-petro.com/location/tn/nashville"]),
            
        }
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"probe_deep_{t0}.json").write_text(json.dumps(res, indent=1))
        for k, v in res.items():
            print("=====", k, v["status"], v["len"], "scripts", len(v["script_srcs"]))
            print(" srcs:", v["script_srcs"][:12])
            for x in v["inline_json_keys"][:3]: print(" inline:", x[:400].replace("\n", " "))
            for h in v["hits"][:10]: print(" hit", h["file"], "::", h["ctx"][:400].replace("\n", " "))
            for u, t in v["tries"].items(): print(" try", t["status"], t["type"][:25], t["len"], u, "| prices", t["prices"][:10]); [print("   diesel:", c.replace("\n", " ")[:300]) for c in t["diesel_ctx"][:3]]
        return
    if "--loves" in sys.argv:
        t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
        res = loves_deep()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"probe_loves_{t0}.json").write_text(json.dumps(res, indent=1))
        print(json.dumps(res["tries"], indent=1)[:3000])
        for sn in res["snippets"][:12]:
            print("----", sn["key"], sn["file"]); print(sn["ctx"][:800])
        return
    t0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%MZ")
    res = {"run_utc": t0, "truckstops": truckstops(), "wayback": wayback()}
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"probe_{t0}.json"
    p.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (v if k != "truckstops" else {n: {kk: vv for kk, vv in d.items() if kk in ("status", "len", "diesel_in_html")}
                                                     for n, d in v.items() if n != "candidates"}) for k, v in res.items()}, indent=1)[:4000])
    print(json.dumps(res["truckstops"]["candidates"], indent=1)[:3000])


if __name__ == "__main__":
    main()
