import json
import os
import threading
import webbrowser

import segno
from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics.texture import Texture
from kivy.lang import Builder
from kivy.properties import (BooleanProperty, DictProperty, ListProperty, NumericProperty,
                             ObjectProperty, StringProperty)
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager

import links
import melon

# 기본 폰트를 한글 폰트로 바꿉니다.
LabelBase.register("Roboto", "assets/Pretendard-Regular.ttf", fn_bold="assets/Pretendard-Bold.ttf")


PLATFORMS = {"android": "안드로이드", "ios": "아이폰", "pc": "PC"}


class TapBox(ButtonBehavior, BoxLayout):
    pass


class FlatButton(ButtonBehavior, Label):
    fill = ListProperty([0.122, 0.541, 0.298, 1])


class OpenButton(FlatButton):
    pass


class ArtistRow(TapBox):
    artist_id = StringProperty()
    name = StringProperty()
    image = StringProperty()


class SongRow(BoxLayout):
    song = ObjectProperty({})
    title = StringProperty()
    detail = StringProperty()
    cover = StringProperty()
    count = NumericProperty(0)


class PickedRow(BoxLayout):
    index = NumericProperty(0)
    title = StringProperty()
    detail = StringProperty()


class ConfirmView(ModalView):
    message = StringProperty()
    on_yes = ObjectProperty()


class GuideView(ModalView):
    pass


class LinksView(ModalView):
    text = StringProperty("링크를 만드는 중이에요")
    ready = BooleanProperty(False)
    copied = BooleanProperty(False)

    def copy(self):
        Clipboard.copy(self.text)
        self.copied = True


class SearchScreen(Screen):
    by_title = BooleanProperty(False)
    busy = BooleanProperty(False)
    message = StringProperty()

    def search(self):
        query = self.ids.query.text.strip()
        if self.busy or not query:
            return
        self.busy, self.message = True, "찾는 중이에요"
        self.ids.artists.data = []
        target = self._find_songs if self.by_title else self._find_artists
        threading.Thread(target=target, args=(query,), daemon=True).start()

    def _find_songs(self, query):
        try:
            songs = melon.search_songs(query)
        except melon.MelonError as e:
            return self._done(str(e))
        if not songs:
            return self._done(f"'{query}' 곡을 찾지 못했어요.")
        self._done("")
        self._show_songs(query, songs)

    def _find_artists(self, query):
        try:
            artists = melon.search_artists(query)
        except melon.MelonError as e:
            return self._done(str(e))
        if not artists:
            return self._done(f"'{query}' 가수를 찾지 못했어요. 철자를 확인해 주세요.")
        self._done("" if len(artists) == 1 else "가수를 골라 주세요")
        self._show_artists(artists)

    @mainthread
    def _done(self, message):
        self.busy, self.message = False, message

    @mainthread
    def _show_songs(self, query, songs):
        self.manager.get_screen("songs").load_title(query, songs)
        App.get_running_app().open_screen("songs")

    @mainthread
    def _show_artists(self, artists):
        if len(artists) == 1:
            self.open_artist(artists[0]["id"], artists[0]["name"])
        else:
            self.ids.artists.data = [{"artist_id": a["id"], "name": a["name"], "image": a["image"]}
                                     for a in artists]

    def open_artist(self, artist_id, name):
        self.manager.get_screen("songs").load_artist(artist_id, name)
        App.get_running_app().open_screen("songs")


class SongsScreen(Screen):
    heading = StringProperty()
    status = StringProperty()
    songs = ListProperty()
    covers = DictProperty()
    job = 0  # 새로 검색하면 이전 가수의 결과는 버립니다.

    def show(self, heading, songs):
        self.job += 1
        self.heading, self.songs, self.covers = heading, songs, {}
        self.status = f"{len(songs)}곡"
        self.ids.filter.text = ""
        self.ids.rv.scroll_y = 1
        self.refresh()

    def load_title(self, title, songs):
        self.show(title, songs)
        threading.Thread(target=self._load_covers, args=(self.job, lambda: [melon.title_covers(title)]),
                         daemon=True).start()

    def load_artist(self, artist_id, name):
        self.show(name, [])
        self.status = "곡을 불러오는 중이에요"
        job = self.job
        threading.Thread(target=self._load_songs, args=(job, artist_id), daemon=True).start()
        threading.Thread(target=self._load_covers, args=(job, lambda: melon.album_covers(artist_id)), daemon=True).start()

    def _load_songs(self, job, artist_id):
        try:
            for page in melon.artist_songs(artist_id):
                if job != self.job:
                    return
                self._add_songs(job, page)
        except melon.MelonError as e:
            return self._finish(job, str(e))
        self._finish(job, "")

    def _load_covers(self, job, find):
        # 표지는 없어도 곡을 고를 수 있으므로 실패해도 넘어갑니다.
        try:
            for page in find():
                if job != self.job:
                    return
                self._add_covers(job, page)
        except melon.MelonError:
            pass

    @mainthread
    def _add_songs(self, job, page):
        if job == self.job:
            self.songs.extend(page)
            self.status = f"{len(self.songs)}곡째 불러오는 중이에요"
            self.refresh()

    @mainthread
    def _add_covers(self, job, page):
        if job == self.job:
            self.covers.update(page)
            self.refresh()

    @mainthread
    def _finish(self, job, error):
        if job == self.job:
            self.status = error or (f"{len(self.songs)}곡" if self.songs else "멜론에서 들을 수 있는 곡이 없어요.")

    def refresh(self, *_):
        word = self.ids.filter.text.strip().lower()
        counts = App.get_running_app().counts()
        self.ids.rv.data = [
            {"song": s, "title": s["title"], "detail": f"{s['artist']} · {s['album']}", "cover": self.covers.get(s["album_id"], ""), "count": counts.get(s["id"], 0)}
            for s in self.songs if word in f"{s['title']} {s['album']}".lower()]


class PlaylistScreen(Screen):
    def refresh(self, *_):
        self.ids.rv.data = [{"index": i, "title": s["title"], "detail": f"{s['artist']} · {s['album']}"}
                            for i, s in enumerate(App.get_running_app().picked)]


class ShareScreen(Screen):
    url = StringProperty()
    notice = StringProperty()
    total = NumericProperty(0)
    qr_texture = ObjectProperty(None, allownone=True)
    platforms = DictProperty({"android": [], "ios": [], "pc": []})

    def on_pre_enter(self):
        ids = [s["id"] for s in App.get_running_app().picked]
        self.total = len(ids)
        self.platforms = links.melon_links(ids)
        self.show_link(links.share_link(ids))
        self.show_open_buttons()
        threading.Thread(target=self._shorten, args=(self.url,), daemon=True).start()

    def _shorten(self, long_url):
        short = links.shorten(long_url)
        self._shortened(long_url, short)

    @mainthread
    def _shortened(self, long_url, short):
        # 그 사이 곡이 바뀌었으면 이전 링크는 쓰지 않습니다.
        if self.url == long_url and short != long_url:
            self.show_link(short)

    def show_link(self, url):
        self.url, self.notice = url, ""
        self.qr_texture = self.make_qr(url)

    def show_open_buttons(self):
        box = self.ids.open_buttons
        box.clear_widgets()
        for platform, name in PLATFORMS.items():
            urls = self.platforms[platform]
            for i, url in enumerate(urls, start=1):
                button = OpenButton(text=f"{name} {i}번 열기" if len(urls) > 1 else f"{name} 링크 열기")
                button.bind(on_release=lambda _, url=url: webbrowser.open(url))
                box.add_widget(button)

    def show_platform_links(self):
        ids = [s["id"] for s in App.get_running_app().picked]
        view = LinksView()
        view.open()
        threading.Thread(target=self._platform_links, args=(view, ids), daemon=True).start()

    def _platform_links(self, view, ids):
        lines = [f"{name}: {links.shorten(links.share_link(ids, platform))}" for platform, name in PLATFORMS.items()]
        self._fill_links(view, "\n\n".join(lines))

    @mainthread
    def _fill_links(self, view, text):
        view.text, view.ready = text, True

    def make_qr(self, text):
        try:
            rows = list(segno.make(text, error="l", micro=False).matrix_iter(border=2))
        except segno.DataOverflowError:
            self.notice = "곡이 너무 많아서 QR은 만들 수 없어요. 링크는 쓸 수 있어요."
            return None
        size = len(rows)
        texture = Texture.create(size=(size, size), colorfmt="luminance")
        texture.mag_filter = texture.min_filter = "nearest"
        texture.blit_buffer(bytes(0 if cell else 255 for row in rows for cell in row),
                            colorfmt="luminance", bufferfmt="ubyte")
        texture.flip_vertical()
        return texture

    def copy(self):
        Clipboard.copy(self.url)
        self.notice = "링크를 복사했어요."


class OneClickApp(App):
    title = "OneClick"
    picked = ListProperty()
    last_back = -10

    def build(self):
        self.history = []
        Window.clearcolor = (0.957, 0.965, 0.957, 1)
        Window.softinput_mode = "below_target"
        Window.bind(on_keyboard=self.on_key)
        Builder.load_file("ui.kv")
        sm = ScreenManager(transition=NoTransition())
        for screen in (SearchScreen(name="search"), SongsScreen(name="songs"),
                       PlaylistScreen(name="playlist"), ShareScreen(name="share")):
            sm.add_widget(screen)
        self.load_picked()
        self.bind(picked=lambda *_: Clock.schedule_once(self.refresh, 0))
        self.bind(picked=self.save_picked)
        Clock.schedule_once(self.refresh, 0)
        return sm

    def refresh(self, *_):
        self.root.get_screen("songs").refresh()
        self.root.get_screen("playlist").refresh()

    def counts(self):
        counts = {}
        for song in self.picked:
            counts[song["id"]] = counts.get(song["id"], 0) + 1
        return counts

    def add(self, song):
        self.picked.append(song)

    def remove_last(self, song_id):
        for i in range(len(self.picked) - 1, -1, -1):
            if self.picked[i]["id"] == song_id:
                del self.picked[i]
                return

    def remove_at(self, index):
        del self.picked[index]

    def move_up(self, index):
        if index > 0:
            songs = list(self.picked)
            songs[index - 1], songs[index] = songs[index], songs[index - 1]
            self.picked = songs

    def ask_clear(self):
        if self.picked:
            ConfirmView(message="담은 곡을 모두 지울까요?", on_yes=lambda: setattr(self, "picked", [])).open()

    def open_screen(self, name):
        """화면을 열고, 뒤로 가기로 돌아올 수 있게 지나온 화면을 기억합니다."""
        if name != self.root.current:
            self.history.append(self.root.current)
            self.root.current = name

    def back(self):
        if not self.history:
            return False
        self.root.current = self.history.pop()
        return True

    def on_key(self, _window, key, *_):
        # 안드로이드 뒤로 가기 버튼. 첫 화면에서는 두 번 눌러야 꺼집니다.
        if key != 27:
            return False
        if self.back():
            return True
        now = Clock.get_time()
        if now - self.last_back < 2:
            return False
        self.last_back = now
        self.root.get_screen("search").message = "한 번 더 누르면 앱이 꺼져요"
        return True

    def saved_path(self):
        return os.path.join(self.user_data_dir, "picked.json")

    def load_picked(self):
        try:
            with open(self.saved_path(), encoding="utf-8") as f:
                self.picked = json.load(f)
        except (OSError, ValueError):
            self.picked = []

    def save_picked(self, *_):
        with open(self.saved_path(), "w", encoding="utf-8") as f:
            json.dump(list(self.picked), f, ensure_ascii=False)


if __name__ == "__main__":
    OneClickApp().run()
