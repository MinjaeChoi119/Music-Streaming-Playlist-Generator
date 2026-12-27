"""Reads artists, songs and album covers from melon.com."""
import re

import requests
from bs4 import BeautifulSoup

BASE = "https://www.melon.com"
# A mobile browser User-Agent gets redirected to Melon's mobile site, which has none of this data.
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = 15
PAGE_SIZE = 50


class MelonError(Exception):
    """Melon could not be reached or answered with something unexpected."""


def _get(path, **params):
    try:
        response = requests.get(BASE + path, params=params, headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException as e:
        raise MelonError("멜론에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.") from e
    if response.status_code != 200:
        raise MelonError(f"멜론이 요청을 받지 않았어요. (오류 {response.status_code})")
    return response


def _clean(text):
    return " ".join(text.split())


def search_artists(name):
    """Return [{'id', 'name', 'image'}] for a name, best match first."""
    response = _get("/search/keyword/index.json", query=name)
    try:
        found = response.json().get("ARTISTCONTENTS") or []
    except ValueError as e:
        raise MelonError("멜론의 답을 읽지 못했어요. 잠시 뒤 다시 시도해 주세요.") from e
    return [{"id": str(a["ARTISTID"]), "name": a.get("ARTISTNAME", ""), "image": a.get("ARITSTIMG", "")}
            for a in found if a.get("ARTISTID")]


def parse_songs(html):
    """Return (songs, row_count) for one page of a Melon song table.

    Each row is read on its own so a song never picks up its neighbour's album.
    Songs Melon has disabled have no play link and are skipped.
    """
    songs = []
    rows = BeautifulSoup(html, "html.parser").select("tbody tr")
    rows = [r for r in rows if r.select_one("input[name=input_check]")]
    for row in rows:
        link = row.select_one("a.fc_gray")
        match = re.search(r"playSong\('\d+',\s*(\d+)\)", link.get("href", "")) if link else None
        if not match:
            continue
        song = {"id": match.group(1), "title": _clean(link.text), "artist": "", "album": "", "album_id": ""}
        artists = []
        for a in row.select("a.fc_mgray"):
            href = a.get("href", "")
            album = re.search(r"goAlbumDetail\('(\d+)'\)", href)
            if album:
                song["album"], song["album_id"] = _clean(a.text), album.group(1)
            elif "goArtistDetail" in href and _clean(a.text) not in artists:
                artists.append(_clean(a.text))
        song["artist"] = ", ".join(artists)
        songs.append(song)
    return songs, len(rows)


def artist_songs(artist_id):
    """Yield an artist's songs one page at a time, newest first."""
    start = 1
    while True:
        response = _get("/artist/songPaging.htm", startIndex=start, pageSize=PAGE_SIZE,
                        listType="A", orderBy="ISSUE_DATE", artistId=artist_id)
        songs, rows = parse_songs(response.text)
        if songs:
            yield songs
        if rows < PAGE_SIZE:
            return
        start += PAGE_SIZE


def search_songs(title):
    """Return the first page of songs matching a title."""
    return parse_songs(_get("/search/song/index.htm", q=title, section="song").text)[0]


def parse_covers(html):
    covers = {}
    for thumb in BeautifulSoup(html, "html.parser").select("a.thumb"):
        album = re.search(r"goAlbumDetail\('(\d+)'\)", thumb.get("href", ""))
        image = thumb.find("img")
        if album and image and image.get("src"):
            covers[album.group(1)] = re.sub(r"/resize/\d+.*$", "/resize/120", image["src"])
    return covers


def title_covers(title):
    """Return {album_id: image_url} for the top matches of a title search."""
    try:
        found = _get("/search/keyword/index.json", query=title).json()
    except ValueError as e:
        raise MelonError("멜론의 답을 읽지 못했어요. 잠시 뒤 다시 시도해 주세요.") from e
    return {str(s["ALBUMID"]): re.sub(r"/resize/\d+.*$", "/resize/120", s["ALBUMIMG"])
            for s in found.get("SONGCONTENTS") or [] if s.get("ALBUMID") and s.get("ALBUMIMG")}


def album_covers(artist_id):
    """Yield {album_id: image_url} one page at a time."""
    start = 1
    while True:
        response = _get("/artist/albumPaging.htm", startIndex=start, pageSize=PAGE_SIZE,
                        orderBy="ISSUE_DATE", artistId=artist_id)
        covers = parse_covers(response.text)
        if covers:
            yield covers
        if len(covers) < PAGE_SIZE:
            return
        start += PAGE_SIZE
