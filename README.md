# OneClick

Melon playlist to a single link. Search an artist, tap the songs you want, and the app hands you one link and a QR code that load the whole queue into Melon.

Kivy app packaged for Android. Written in 2024 for an HCI course at Hanyang University.

| Search | Pick songs | Playlist | Share |
| --- | --- | --- | --- |
| ![](docs/screens/search.png) | ![](docs/screens/songs.png) | ![](docs/screens/playlist.png) | ![](docs/screens/share.png) |

## Why

One-click links weren't new. Idol fandoms had been assembling playlists for the artists they supported and passing the links around for a while, and on the receiving end it works great: one tap and the queue is loaded. Building one is a fiddly manual process, and all of that lands on the person making it.

So the user here isn't whoever clicks the link. It's whoever makes it.

## What it does

Search by artist name or song title. An artist's songs come from Melon's `artist/songPaging.htm`, 50 at a time, and each table row gives the title, artist, album and song ID. Album covers come from `artist/albumPaging.htm`. Songs Melon has disabled are left out.

Tap a song to add it, tap again to repeat it, and use `-` to take one back. On the playlist screen, drag the handle to reorder songs, slide a long title sideways to read the rest, or delete single songs.

### Links

Melon opens playlists through `melonapp://` links, and the scheme differs between mobile and PC. The Android and PC players also drop a song that repeats within one link, so the list is split at every repeat and opened in order. iOS takes everything at once.

The app shares one web link instead. It opens `docs/index.html`, which detects the device and shows the right button, or numbered buttons when the list had to be split. The song IDs sit after the `#`, so they are not sent to the page's server. GoatCounter counts page opens and button taps. The link is shortened with is.gd, and the long link is used if that fails. Separate Android, iOS and PC links can be copied together, and every Melon link can also be opened from the app.

## Changes in 2.0

- TinyURL now puts a waiting page in front of links made through its old API. Replaced with is.gd.
- Making a second playlist could show a short link from the first one. Fixed.
- Songs load in the background. The app used to freeze while a long discography was loading.
- Album names no longer shift when Melon has disabled a song in the list.
- From survey answers and blog comments: song title search, album covers, removing a single song, one QR code for lists with repeats.

## Files

| File | What's in it |
| --- | --- |
| `main.py`, `ui.kv` | The Kivy app and its layout |
| `melon.py` | Artist, song and cover lookup |
| `links.py` | Splitting, Melon links, share link, shortening |
| `docs/index.html` | The page the share link opens |
| `tests/` | Tests for parsing, splitting and shortening |

## User study

23 people, recruited through two blog posts that each carried their own Google Form:

- [멜론 원클릭 스트리밍 링크 쉽게 만들기](https://siemarbas.tistory.com/2) — a written walkthrough of the existing manual method
- [멜론 원클릭 스트리밍 앱](https://siemarbas.tistory.com/3) — the APK

87% had used a Melon one-click link before. Everyone answered both surveys with the order counterbalanced: 56.5% did the manual method first, 43.5% started with the app.

Ratings were on a 1–5 scale. The numbers below are means over the 23 responses; the deck itself reported the distributions.

| | Manual method | OneClick |
| --- | --- | --- |
| Easy to understand how to use it | 2.13 | 4.17 |
| Interface felt intuitive | 2.22 | 4.17 |
| Had every function that was needed | 3.65 | 4.26 |
| Met expectations | 3.70 | 4.35 |
| Would use it again | 3.30 | 4.26 |
| Would recommend it to someone else | 2.57 | 4.00 |

And the yes/no items:

| | Manual method | OneClick |
| --- | --- | --- |
| Hit an error while creating the link | 8.7% yes | 0% yes |
| The generated link worked correctly | 91.3% yes | 100% yes |

Two conclusions came out of it: usability improved, and there was demand for extensibility.

## Running it

```bash
pip install kivy requests beautifulsoup4 segno
python main.py
```

`buildozer android debug` builds the APK. Comments in `main.py` are in Korean. The font is [Pretendard](https://github.com/orioncactus/pretendard) (OFL).
