import os
import subprocess
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import links
import melon


def row(song_id, title, album_id, album, playable=True):
    name = (f"<a class='fc_gray' href=\"javascript:searchLog('a');melon.play.playSong('26020103',{song_id});\"><b>{title}</b></a>"
            if playable else f"<span title='{title}'>{title}</span>")
    return (f"<tr><td><input name='input_check' value='{song_id}'></td><td>{name}</td>"
            "<td><a class='fc_mgray' href=\"javascript:melon.link.goArtistDetail('1');\">가수</a>"
            "<span><a class='fc_mgray' href=\"javascript:melon.link.goArtistDetail('1');\">가수</a></span></td>"
            f"<td><a class='fc_mgray' href=\"javascript:melon.link.goAlbumDetail('{album_id}');\">{album}</a></td></tr>")


def page(rows):
    return "<table><tbody>" + "".join(rows) + "</tbody></table>"


class Reply:
    def __init__(self, text="", status=200):
        self.text, self.status_code = text, status

    def json(self):
        import json
        return json.loads(self.text)


def test_disabled_song_does_not_shift_albums():
    songs, rows = melon.parse_songs(page([
        row(1, "하나", 11, "앨범1"), row(2, "둘", 22, "앨범2", playable=False), row(3, "셋", 33, "앨범3")]))
    assert rows == 3
    assert [(s["title"], s["album"], s["album_id"], s["artist"]) for s in songs] == [
        ("하나", "앨범1", "11", "가수"), ("셋", "앨범3", "33", "가수")]


def test_paging_continues_past_a_page_of_disabled_songs(monkeypatch):
    pages = {1: page([row(i, "곡", 1, "앨범", False) for i in range(1, 51)]),
             51: page([row(51, "끝곡", 1, "앨범")])}
    monkeypatch.setattr(requests, "get", lambda url, params, **k: Reply(pages[params["startIndex"]]))
    assert [s["title"] for p in melon.artist_songs("1") for s in p] == ["끝곡"]


def test_no_artist_is_empty(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: Reply('{"STATUS":"3001","ERROR":"결과없음"}'))
    assert melon.search_artists("없는가수") == []


@pytest.mark.parametrize("reply", [Reply("", 406), Reply("<html>")])
def test_bad_answers_become_melon_errors(monkeypatch, reply):
    monkeypatch.setattr(requests, "get", lambda *a, **k: reply)
    with pytest.raises(melon.MelonError):
        melon.search_artists("아이유")


def test_links_split_only_at_repeats():
    made = links.melon_links(["1", "2", "1", "3", "3"])
    assert [u.split("cid=")[1] for u in made["android"]] == ["1,2", "1,3", "3"]
    assert [u.split("cList=")[1] for u in made["pc"]] == ["1,2", "1,3", "3"]
    assert [u.split("cid=")[1] for u in made["ios"]] == ["1,2,1,3,3"]


def test_platform_share_link_keeps_the_songs():
    assert links.share_link(["35", "36"], "pc").endswith("#pc/z.10")


def test_share_page_reads_what_the_app_writes():
    ids = ["603052339", "3053259", "603052339"]
    codes = links.share_link(ids).split("#")[1].split(".")
    out = subprocess.run(["node", "-p", f"{codes!r}.map(p=>String(parseInt(p,36))).join()"],
                         capture_output=True, text=True, check=True).stdout.strip()
    assert out == ",".join(ids)


@pytest.mark.parametrize("reply, expected", [
    (Reply("https://is.gd/abc"), "https://is.gd/abc"), (Reply("Error: rate limit"), "long"), (Reply("", 502), "long")])
def test_shortening_falls_back_to_the_long_link(monkeypatch, reply, expected):
    monkeypatch.setattr(requests, "get", lambda *a, **k: reply)
    assert links.shorten("long") == expected


def test_title_covers_use_the_small_image(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: Reply(
        '{"SONGCONTENTS":[{"ALBUMID":"9","ALBUMIMG":"https://x/9.jpg/melon/resize/40"},{"ALBUMID":"","ALBUMIMG":""}]}'))
    assert melon.title_covers("곡") == {"9": "https://x/9.jpg/melon/resize/120"}
