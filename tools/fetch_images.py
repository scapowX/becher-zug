"""Downloads lead images of Wikipedia train articles from Wikimedia Commons
and writes license/attribution info to images/credits.json.

Usage: python tools/fetch_images.py
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, html

UA = {"User-Agent": "becher-zug/0.1 (private kids hobby project; contact via github scapowX)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "images")
WIDTH = 800

# id -> (wiki language, article title)   [optional explicit Commons file overrides the lead image]
TRAINS = {
    "ice4": ("en", "ICE 4", None),
    "schwebebahn": ("de", "Wuppertaler Schwebebahn", None),
    "big_boy": ("en", "Union Pacific Big Boy", None),
    "ice3": ("en", "ICE 3", None),
    "sbahn423": ("en", "DB Class 423", None),
    "flying_scotsman": ("en", "LNER Class A3 4472 Flying Scotsman", None),
    "vectron": ("en", "Siemens Vectron", None),
    "shinkansen_e5": ("en", "E5 Series Shinkansen", None),
    "brocken": ("de", "Brockenbahn", "HSB Schmalspurdampflok 99 7238 Brocken.jpg"),
    "tgv": ("en", "TGV Duplex", None),
    "class218": ("en", "DB Class 218", None),
    "mallard": ("en", "LNER Class A4 4468 Mallard", None),
    "ice1": ("en", "ICE 1", None),
    "flirt": ("en", "Stadler FLIRT", None),
    "fliegender_hamburger": ("en", "DRG Class SVT 877", None),
    "eurostar": ("en", "Eurostar e320", None),
    "railjet": ("en", "Railjet", None),
    "fuxing": ("en", "CR400AF", None),
    "n700": ("en", "N700 Series Shinkansen", None),
    "shanghai_maglev": ("en", "Shanghai maglev train", None),
    "doctor_yellow": ("en", "Doctor Yellow", None),
    "zugspitzbahn": ("de", "Bayerische Zugspitzbahn", "Bayerische Zugspitzbahn Beh 4-4 309.jpg"),
    "frecciarossa": ("en", "Frecciarossa 1000", None),
    "br01": ("de", "DR-Baureihe 01", None),
    "glacier_express": ("de", "Glacier-Express", "RhB Ge 4-4 II 614 Glacier Express on Landwasser Viaduct.jpg"),
    "nightjet": ("de", "ÖBB Nightjet", "Westbahnhof, ÖBB Nightjet (2024).jpg"),
    "adler": ("de", "Adler (Lokomotive)", "Adler May 2008 Fuerth 3.jpg"),
    "ave_pato": ("en", "RENFE Class 102", None),
    "krokodil": ("de", "SBB Ce 6/8 II", None),
    "ubahn_berlin": ("de", "U-Bahn Berlin", None),
    "shinkansen_0": ("en", "0 Series Shinkansen", None),
    "br103": ("de", "DB-Baureihe 103", None),
    "the_ghan": ("en", "The Ghan", None),
    "taurus": ("de", "Siemens ES64U2", "ÖBB Taurus.JPG"),
    "jacobite": ("en", "The Jacobite (steam train)", None),
    "ice3neo": ("de", "ICE 3neo", None),
    "pilatusbahn": ("de", "Pilatusbahn", None),
    "acela": ("en", "Acela", None),
    "molli": ("de", "Bäderbahn Molli", "99 2323-6 street running through Bad Doberan. - panoramio.jpg"),
    "ktx_sancheon": ("en", "KTX-Sancheon", None),
    "iore": ("de", "MTAB IORE", None),
    "rocket": ("en", "Stephenson's Rocket", "York - National Railway Museum - 1934 replica of Rocket - 1.jpg"),
    "dosto": ("de", "Bombardier-Doppelstockwagen", "Gießen Regionalexpress Bahnhof01 2010-02-27.jpg"),
    "bernina_express": ("de", "Bernina-Express", None),
    "orient_express": ("de", "Orient-Express", "VSOE at Nendeln.jpg"),
    "schienenbus": ("de", "Uerdinger Schienenbus", None),
    "al_boraq": ("en", "Al Boraq", None),
    "emd_f7": ("en", "EMD F7", None),
    "darjeeling": ("en", "Darjeeling Himalayan Railway", "DarjeelingTrainFruitshopCrop.JPG"),
    "coradia_ilint": ("de", "Alstom Coradia iLint", "InnoTrans 2016 – Alstom iLint with Fuel Cell Batteries (29782914176).jpg"),
}


def fetch(url, timeout=60):
    """GET with polite retry/backoff on HTTP 429 (Wikimedia rate limit)."""
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 10 * (attempt + 1)
            print(f"   rate limited, waiting {wait}s")
            time.sleep(wait)


def get_json(url):
    return json.loads(fetch(url, 30))


def strip_html(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def lead_file(lang, title):
    q = urllib.parse.urlencode({"action": "query", "titles": title, "prop": "pageimages",
                                "piprop": "name", "format": "json", "redirects": 1})
    d = get_json(f"https://{lang}.wikipedia.org/w/api.php?{q}")
    for p in d["query"]["pages"].values():
        return p.get("pageimage")


def file_info(name):
    q = urllib.parse.urlencode({"action": "query", "titles": "File:" + name, "prop": "imageinfo",
                                "iiprop": "url|extmetadata", "iiurlwidth": WIDTH, "format": "json"})
    d = get_json(f"https://commons.wikimedia.org/w/api.php?{q}")
    for p in d["query"]["pages"].values():
        return p["imageinfo"][0]


def main():
    os.makedirs(OUT, exist_ok=True)
    credits_path = os.path.join(OUT, "credits.json")
    credits = json.load(open(credits_path, encoding="utf-8-sig")) if os.path.exists(credits_path) else {}
    only = set(sys.argv[1:])
    for tid, (lang, title, override) in TRAINS.items():
        if only and tid not in only:
            continue
        if not only and tid in credits:
            continue  # already downloaded
        try:
            name = override or lead_file(lang, title)
            if not name:
                print(f"!! {tid}: no lead image"); continue
            if name.lower().endswith(".svg"):
                print(f"!! {tid}: lead image is a drawing ({name}), set an override"); continue
            info = file_info(name)
            meta = info.get("extmetadata", {})
            url = info.get("thumburl") or info["url"]
            ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".jpg"
            if ext not in (".jpg", ".jpeg", ".png", ".webp"):
                ext = ".jpg"
            fn = f"{tid}{ext}"
            data = fetch(url)
            with open(os.path.join(OUT, fn), "wb") as f:
                f.write(data)
            credits[tid] = {
                "file": fn,
                "source": info.get("descriptionurl"),
                "artist": strip_html(meta.get("Artist", {}).get("value")),
                "license": strip_html(meta.get("LicenseShortName", {}).get("value")),
                "licenseUrl": strip_html(meta.get("LicenseUrl", {}).get("value")),
            }
            print(f"ok {tid}: {name} [{credits[tid]['license']}]")
            time.sleep(4)
        except Exception as e:  # noqa
            print(f"!! {tid}: {e}")
    json.dump(credits, open(credits_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
