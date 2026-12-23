"""Original, deterministic vector scenery for offline title cards."""
import csv
from functools import lru_cache
from pathlib import Path
import random
from base64 import b64encode
from html import escape
import streamlit as st

PALETTES = [
    ("#12143b","#693fa1","#fd8568","#ffda89","#21193d"),
    ("#071d40","#116886","#55caba","#ebedd7","#0d243b"),
    ("#23163e","#963f78","#f17d70","#fff2c8","#311733"),
    ("#191946","#4b58b3","#91b8ff","#ece9ff","#171932"),
    ("#242347","#9a4957","#e39c56","#ffeabb","#201c31")]


@lru_cache(maxsize=1)
def imdb_ids():
    links = Path(__file__).resolve().parents[2] / "data/raw/links.csv"
    if not links.is_file():
        return {}
    with links.open(encoding="utf-8-sig", newline="") as stream:
        return {int(row["movieId"]): row["imdbId"].zfill(7)
                for row in csv.DictReader(stream) if row["imdbId"].isdigit()}


def local_poster(imdb):
    path = Path(__file__).resolve().parents[2] / "data/posters" / f"tt{imdb}.img"
    try:
        raw = path.read_bytes()
    except OSError:
        return ""
    if raw.startswith(b"\xff\xd8\xff"):
        mime = "jpeg"
    elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        mime = "webp"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "png"
    else:
        return ""
    return f"data:image/{mime};base64," + b64encode(raw).decode("ascii")


def photo(movie_id, banner=False):
    imdb = imdb_ids().get(movie_id)
    if not imdb:
        return ""
    url = "" if banner else local_poster(imdb)
    if not url:
        if not st.session_state.get("online_art", True):
            return ""
        kind = "background/large" if banner else "poster/medium"
        url = f"https://images.metahub.space/{kind}/tt{imdb}/img"
    layout = "film-photo"
    if not banner and imdb in {"0117880", "5342766", "5950978", "1276121", "0832879"}:
        layout += " preserve-frame"
    return f'<div aria-hidden="true" class="{layout}" style="background-image:url({url})"></div>'


def scene(key,variant=0,hero=False):
    a,b,c,d,e = PALETTES[variant]
    rng = random.Random(key)
    uid = "v"+str(key)
    sun = 870 if hero else rng.randint(430,900)
    parts = [f"""<svg aria-hidden="true" viewBox="0 0 1200 440" preserveAspectRatio="xMidYMid slice">
    <defs><linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop stop-color="{a}"/><stop offset=".46" stop-color="{b}"/><stop offset=".77" stop-color="{c}"/>
    <stop offset="1" stop-color="{a}"/></linearGradient>
    <radialGradient id="{uid}g"><stop stop-color="{d}" stop-opacity=".8"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>
    <rect width="1200" height="440" fill="url(#{uid})"/>
    <circle cx="{sun}" cy="216" r="248" fill="url(#{uid}g)"/>"""]
    for _ in range(76):
        parts.append(f'<circle cx="{rng.randrange(1200)}" cy="{rng.randrange(178)}" r="{rng.choice([.65,1,1.3])}" fill="white" opacity=".7"/>')
    parts.append(f'<circle cx="{sun}" cy="218" r="110" fill="{d}"/>')
    for i in range(9):
        parts.append(f'<rect x="{sun-112}" y="{220+i*12}" width="224" height="{i+1}" fill="{c}" opacity=".66"/>')
    for _ in range(11):
        x,y = rng.randint(100,1100),rng.randint(117,252)
        parts.append(f'<path d="M{x} {y}h{rng.randrange(55,190)}l-55 4Z" fill="{d}" opacity=".22"/>')
    for level in range(3):
        points = " ".join(f"{x},{rng.randrange(198,291)+level*35}" for x in range(0,1300,65))
        parts.append(f'<polygon points="0,440 {points} 1250,440" fill="{e}" opacity="{.25+.19*level}"/>')
    if hero or key%2==0:
        for x in range(0,1200,24):
            height = rng.randrange(24,100)+int(abs(x-sun)*.09)
            if hero and x in (672,1008,1080):
                height+=88
            y = 420-height
            parts.append(f'<path d="M{x} 440V{y}h6v-8h13v8h8V440Z" fill="{e}"/>')
            if height>120:
                parts.append(f'<path d="M{x+12} {y}v-49" stroke="{e}" stroke-width="3"/>')
            for j in range(y+9,411,12):
                parts.append(f'<rect x="{x+rng.choice([5,14])}" y="{j}" width="5" height="3" fill="{d}" opacity=".52"/>')
    if hero:
        parts.append('<path d="M490 425Q930 385 1200 310V440H490Z" fill="#101226"/><path d="M993 69l98 -32" stroke="white" opacity=".6"/>')
        for x,y in [(831,164),(858,150),(886,158)]:
            parts.append(f'<path d="M{x} {y}q7 -3 13 4q4 -9 13 -9" stroke="#46314d" stroke-width="2.3" fill="none"/>')
    svg = ("".join(parts)+"</svg>").replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" ')
    data = b64encode(svg.encode()).decode()
    return '<img alt="" class="scene" src="data:image/svg+xml;base64,'+data+'">'


def chips(names,negative=False):
    return '<div class="chips">'+"".join('<span class="'+("minus" if negative else "")+'">'+escape(str(n))+'</span>' for n in names)+"</div>"


def stats(data):
    cells = [(data["movies"],"Movies"),(data["ratings"],"Ratings"),(data["users"],"MovieLens viewers"),
             (len(data["genres"]),"Genres")]
    st.html('<div class="stats">'+"".join(f'<div class="stat"><i>{mark}</i><strong>{n:,}</strong><small>{label}</small></div>'
        for (n,label),mark in zip(cells,["&#9655;","&#9734;","&#9678;","&#10022;"]))+"</div>")
