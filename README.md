# OneClick

Melon playlist to a single link. Search an artist, tap the songs you want, and the app hands you a `melonapp://` link that loads the whole queue into Melon.

Kivy app packaged for Android. Written in 2024 for an HCI course at Hanyang University.

| Search | Pick songs | Playlist | Links | Shortened |
| --- | --- | --- | --- | --- |
| ![](image1.png) | ![](image2.png) | ![](image3.png) | ![](image4.png) | ![](image5.png) |

## Two years later, an update (2.0, December 2026)

I made this for one course in 2024 and didn't expect anyone to still be using it. People kept coming, though. The blog it's posted on has had about 5,400 views since April 2024, with new views every month through December 2026. In April 2026 someone left a comment asking if the app could still be used, because the artist search gave them an error.

So I read through the survey answers and comments and updated the app. The 2.0 code was written with AI (Claude) and is on the [`app-2.0`](https://github.com/MinjaeChoi119/Music-Streaming-Playlist-Generator/tree/app-2.0) branch. This branch keeps the 2024 version (1.2), and the rest of this README describes 1.2.

| Search | Pick songs | Playlist | Share |
| --- | --- | --- | --- |
| ![](docs/screens/search.png) | ![](docs/screens/songs.png) | ![](docs/screens/playlist.png) | ![](docs/screens/share.png) |

- One share link and QR code, even when a song repeats
- Search by song title, and album covers
- Drag songs to reorder them, or remove them one at a time
- Songs load in the background. In 1.2 the screen froze until the whole list was in.
- Fixed a second playlist showing short links from the first one
- is.gd instead of TinyURL, which now puts a waiting page in front of links made through its old API

The 2.0 APK is in the [blog post](https://siemarbas.tistory.com/3).

## Why

One-click links weren't new. Idol fandoms had been assembling playlists for the artists they supported and passing the links around for a while, and on the receiving end it works great: one tap and the queue is loaded. Building one is a fiddly manual process, and all of that lands on the person making it.

So the user here isn't whoever clicks the link. It's whoever makes it.

## What it does

Search by artist name. The app hits Melon's search endpoint (`search/keyword/index.json`), takes the artist ID off the first result, then walks that artist's discography 50 songs at a time through `artist/songPaging.htm`, scraping the title, the album, and the song ID out of each row's `playSong('<artistId>',<songId>)` handler.

Tap songs to queue them up. The playlist screen shows the current selection and can clear it. Press OneClick and you get the links.

### Links

They're `melonapp://` deep links, and the scheme differs by platform, so the app emits three sets: Android, iOS, PC.

Duplicates are the awkward case. The Android Melon player won't take the same song twice from a single link, so the selection gets split at every repeat: each run of unique songs becomes its own link, numbered in play order, and you open them in sequence. Android and PC are segmented that way. iOS takes the whole selection in one URL.

Every link on the URL screen is a button that opens Melon directly. There's also a shortener pass that runs all of them through TinyURL and drops the result into one popup with a copy-all button, which is what you actually paste when you hand the playlist to someone.

Artist lookup and shortening run on worker threads. Song paging does not, so the screen freezes until the whole list is in. The `사용법` button in the corner opens the five screens above as an in-app walkthrough.

## Files

| File | What's in it |
| --- | --- |
| `main.py` | The Kivy app: screens, selectable track list, segmentation, link generation, shortening, clipboard |
| `melon_extract_artist_id.py` | Artist name to artist ID |
| `melon_extract_song_info_with_artist_id.py` | Pages an artist's songs, pulling titles, song IDs and album names |
| `OneClick-1.2.apk` | Release build, arm64-v8a and armeabi-v7a |
| `image1.png`–`image5.png` | The in-app walkthrough |

## User study

This was done in 2024 with the first version of the app. 23 people, recruited through two blog posts that each carried their own Google Form:

- [멜론 원클릭 스트리밍 링크 쉽게 만들기](https://siemarbas.tistory.com/2) — a written walkthrough of the existing manual method
- [멜론 원클릭 스트리밍 앱](https://siemarbas.tistory.com/3) — the app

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

Install `OneClick-1.2.apk` on an Android device, or run it on the desktop:

```bash
pip install kivy requests beautifulsoup4
python main.py
```

One thing is missing from the repo. The UI hardcodes a Korean font at `./nanayang.ttf`, which isn't committed here, so drop any Korean-capable TTF in beside `main.py` under that name. Comments in `main.py` are in Korean.
