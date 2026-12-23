"""Download and verify MovieLens posters. Rerun to resume."""
import csv
import re
import io
from pathlib import Path
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data/posters"
LOCAL = threading.local()
WIDE = {"0117880", "5342766", "5950978"}
DIRECT = {
    "1061123": "https://image.tmdb.org/t/p/w500/kYezMPWGBrlNGEok6mEizkl4HUU.jpg",
    "1337072": "https://image.tmdb.org/t/p/w500/9qKoF7XjkcbWYwekBCKt7W7rDHc.jpg",
    "1413314": "https://image.tmdb.org/t/p/w500/ikb6cZI8RXUqcxApMJmIdimAJ1X.jpg",
    "0827573": "https://images.justwatch.com/poster/302024632/s718/doctor-who-the-runaway-bride.jpg",
    "1276121": "https://1.bp.blogspot.com/-A823fPmcumA/TaP0khhSHtI/AAAAAAAAUrA/Pz9Yfnmi7Zg/s1600/Who%2BKilled%2BChea%2BVichea%2BLB%2B16April.jpg",
    "1665071": "https://i.pinimg.com/originals/84/6f/80/846f80f41f1b385551f7bf4bc7592536.jpg",
    "3845232": "https://resizing.flixster.com/-XZAfHZM39UwaGJIFWKAE8fS0ak%3D/v3/t/assets/p14943175_p_v12_ac.jpg",
    "4475970": "https://m.media-amazon.com/images/M/MV5BMDRlMTdjYmEtNzc5Ni00OTRiLWI5ZDQtNGVkMDk4ODJlZWY4XkEyXkFqcGc%40._V1_.jpg",
    "5342766": "https://i.ytimg.com/vi/1D2PAGaKioM/hqdefault.jpg",
    "5950978": "https://i.cdn.turner.com/adultswim/big/video/rick-and-morty-state-of-georgia-vs-denver-fenton-allen/rickandmorty_COURT.jpg",
    "0888817": "https://image.tmdb.org/t/p/original/dWkum5NHv2Tr7O8QsR0A2fnXG0U.jpg",
    "0832879": "https://fsn1.your-objectstorage.com/wir-sind-mueritzer/2024/09/2024-09-16-Kino-Die-Frauen-von-Ravensbrueck.jpg",
    "0117880": "https://theorlandomot.wordpress.com/wp-content/uploads/2017/06/img_3165.jpg"
}
EXTRA = {"0081454": "m/saturn_3", "0056600": "m/horrors_of_spider_island",
         "0377059": "m/eros_2005", "0874957": "tv/the_no_1_ladies_detective_agency",
         "0114182": "m/prime_suspect_the_lost_child"}
TVDB = {"2033193": "5cbc813741762", "2040264": "5cbc816148329"}


def alternate(session, row):
    """Use the movie page for the matching TMDB ID or a verified title slug."""
    cover = TVDB.get(row["imdbId"])
    if cover:
        return session.get(f"https://artworks.thetvdb.com/banners/seasons/{cover}.jpg", timeout=15)
    slug = EXTRA.get(row["imdbId"])
    if slug:
        page = session.get(f"https://www.rottentomatoes.com/{slug}", timeout=15)
        match = re.search(r'og:image" content="(https://resizing\.flixster\.com/[^"]+)"', page.text)
        return session.get(match[1], timeout=15) if match else None
    tmdb = row["tmdbId"]
    if not tmdb.isdigit():
        return None
    page = session.get(f"https://www.themoviedb.org/movie/{tmdb}", timeout=15)
    if page.status_code != 200:
        return None
    match = re.search(r'property="og:image" content="(https://media\.themoviedb\.org/t/p/w500/[a-zA-Z0-9]+\.jpg)"', page.text)
    return session.get(match[1], timeout=15) if match else None


def fetch(row):
    key = "tt" + row["imdbId"].zfill(7)
    path = OUT / (key + ".img")
    if path.exists():
        return "cached"
    if not hasattr(LOCAL, "session"):
        LOCAL.session = requests.Session()
    try:
        url = f"https://images.metahub.space/poster/medium/{key}/img"
        url = DIRECT.get(row["imdbId"], url)
        for attempt in range(3):
            try:
                response = LOCAL.session.get(url, timeout=(6, 15))
                if response.status_code < 500:
                    break
            except requests.RequestException:
                if attempt == 2:
                    raise
            time.sleep(2**attempt)
        source = url.split("/")[2]
        missing = response.status_code == 404
        if response.status_code == 200:
            with Image.open(io.BytesIO(response.content)) as preview:
                missing = (preview.height <= preview.width and row["imdbId"] not in WIDE) or preview.width < 90
        if missing:
            response = alternate(LOCAL.session, row)
            if response is None:
                return "no poster"
            source = "Flixster" if row["imdbId"] in EXTRA else "TMDB"
            if row["imdbId"] in TVDB:
                source = "TVDB"
        if response.status_code == 429:
            time.sleep(30)
        if response.status_code != 200:
            return str(response.status_code)
        with Image.open(io.BytesIO(response.content)) as im:
            if im.format not in {"JPEG","WEBP","PNG"} or im.width < 90 or (im.height <= im.width and row["imdbId"] not in WIDE) or im.height > 4000:
                return "invalid dimensions"
            im.load()
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(response.content)
            tmp.replace(path)
            return source + " " + im.format
    except (requests.RequestException, OSError, ValueError) as exc:
        return type(exc).__name__


if __name__ == "__main__":
    from collections import Counter
    OUT.mkdir(exist_ok=True)
    with (ROOT/"data/raw/links.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    counts = Counter()
    with ThreadPoolExecutor(8) as pool, (OUT/"results.csv").open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["movieId","imdbId","result"])
        for i,(r,result) in enumerate(zip(rows,pool.map(fetch, rows)),1):
            writer.writerow([r["movieId"],r["imdbId"],result])
            counts[result] += 1
            if i in (10,50) or i % 500 == 0:
                f.flush()
                print(i,counts,flush=True)
    print(counts)

