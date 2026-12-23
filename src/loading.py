"""Read original GroupLens records without altering source files."""
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
import shutil
import ssl
import certifi

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
COLUMNS = {
    "movies": "movieId title genres",
    "ratings": "userId movieId rating timestamp",
    "tags": "userId movieId tag timestamp",
    "links": "movieId imdbId tmdbId",
}


def fetch(folder=RAW):
    folder.mkdir(parents=True, exist_ok=True)
    missing = [name for name in COLUMNS if not (folder / f"{name}.csv").exists()]
    if not missing:
        return
    archive = folder / "ml-latest-small.zip"
    if not archive.exists():
        temp = archive.with_suffix(".part")
        with urlopen(URL, timeout=90, context=ssl.create_default_context(cafile=certifi.where())) as response, temp.open("wb") as out:
            shutil.copyfileobj(response, out)
        with ZipFile(temp) as z:
            if z.testzip():
                raise ValueError("Corrupt MovieLens download")
        temp.rename(archive)
    with ZipFile(archive) as z:
        for name in missing:
            data = z.read(f"ml-latest-small/{name}.csv")
            with (folder / f"{name}.csv").open("xb") as out:
                out.write(data)


def load_tables(folder=RAW):
    tables = {}
    for name, columns in COLUMNS.items():
        frame = pd.read_csv(folder / f"{name}.csv", dtype={"imdbId": "string",
                            "tmdbId": "Int64", "tag": "string"},
                            keep_default_na=False, na_values=[""])
        if list(frame) != columns.split():
            raise ValueError(f"Unexpected {name} columns: {list(frame)}")
        tables[name] = frame
    return tables
