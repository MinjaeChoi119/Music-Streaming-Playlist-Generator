"""Builds the Melon links and the single share link."""
import requests

SHARE_PAGE = "https://minjaechoi119.github.io/Music-Streaming-Playlist-Generator/"
MOBILE = "melonapp://play?menuid=0&ctype=1&cid="
PC = "melonapp://play/?cType=1&menuId=1000002721&cList="
_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def split_at_repeats(song_ids):
    """Android and PC Melon drop a song repeated within one link, so start a new link there."""
    parts = []
    for song_id in song_ids:
        if not parts or song_id in parts[-1]:
            parts.append([])
        parts[-1].append(song_id)
    return parts


def melon_links(song_ids):
    parts = split_at_repeats(song_ids)
    return {
        "android": [MOBILE + ",".join(p) for p in parts],
        "ios": [MOBILE + ",".join(song_ids)] if song_ids else [],
        "pc": [PC + ",".join(p) for p in parts],
    }


def _base36(number):
    out = ""
    while number:
        number, digit = divmod(number, 36)
        out = _DIGITS[digit] + out
    return out or "0"


def share_link(song_ids, platform=None):
    """One web link for the whole playlist. The songs travel after '#', so no server sees them.

    With a platform the page opens on that platform's buttons instead of detecting the device.
    """
    prefix = platform + "/" if platform else ""
    return SHARE_PAGE + "#" + prefix + ".".join(_base36(int(s)) for s in song_ids)


def shorten(url):
    """Return an is.gd link, or the long one when is.gd is unavailable."""
    try:
        response = requests.get("https://is.gd/create.php", params={"format": "simple", "url": url}, timeout=10)
    except requests.RequestException:
        return url
    short = response.text.strip()
    return short if response.status_code == 200 and short.startswith("https://is.gd/") else url
