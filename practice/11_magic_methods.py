"""
Python Core — магічні методи, ітератори, генератори, контекстні менеджери
Міні-проєкт «Плейлист» (7 задач, кожна наступна спирається на попередні)

Головні уроки теми:
  1. __str__ — для користувача, __repr__ — для розробника. Усередині списку
     завжди працює __repr__. Немає __str__ -> береться __repr__, не навпаки.
  2. Сетер: self.seconds = ... викликає сетер (так треба в __init__),
     self._seconds = ... просто записує (так треба в самому сетері, інакше
     RecursionError). Поза гетером і сетером — тільки self.seconds.
  3. Оператор не вміє працювати з other -> return NotImplemented (значення,
     БЕЗ дужок). Тоді Python сам спробує інший бік або кине TypeError.
  4. Свій __eq__ без __hash__ вимикає хеш: об'єкт не покласти в set і не
     зробити ключем dict. Для змінюваного об'єкта це правильно.
  5. Ітерований об'єкт (Playlist) щоразу видає НОВИЙ ітератор, а сам
     ітератор чи генератор одноразовий. Обидва дають по одному елементу,
     усе одразу тримає в пам'яті лише список.
  6. Функтор — об'єкт із __call__: налаштування в __init__, стан в атрибутах.
     nonlocal, як у замиканні, не потрібен.
  7. x = yield result: віддати result, зупинитися, прийняти значення з send().
     Перед першим send() потрібен next(), щоб дійти до yield.
  8. Контекстний менеджер: безпеку дає __exit__ / finally, а не try.
     __exit__ -> False: помилка летить далі. True — її проковтнуто.
  9. b = a — друге ім'я того самого об'єкта, b = a[:] — копія. Резервна
     копія без зрізу не резервна.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from functools import total_ordering, update_wrapper

SECONDS_IN_MIN = 60


# =============================================================================
# ЗАДАЧА 1. Тривалість треку
# -----------------------------------------------------------------------------
# Теми: @property, сетер з перевіркою, __str__, __repr__
#   Duration(185) -> str "3:05", repr "Duration(185)"
#   Від'ємні секунди -> ValueError, і в __init__, і при зміні
#   (методи після __repr__ належать до задачі 2)
# =============================================================================


@total_ordering
class Duration:
    def __init__(self, seconds: int) -> None:
        self.seconds = seconds

    @property
    def seconds(self) -> int:
        return self._seconds

    @seconds.setter
    def seconds(self, value: int) -> None:
        if value < 0:
            raise ValueError("Duration cannot be negative")
        self._seconds = value

    def __str__(self) -> str:
        minutes, seconds = divmod(self.seconds, SECONDS_IN_MIN)
        return f"{minutes}:{seconds:02d}"

    def __repr__(self) -> str:
        return f"Duration({self.seconds})"

    @staticmethod
    def is_valid_format(text: str) -> bool:
        match = re.fullmatch(r"(\d+):([0-5]\d)", text)
        return bool(match)

    @classmethod
    def from_string(cls, text: str) -> Duration:
        is_valid = cls.is_valid_format(text)
        if not is_valid:
            raise ValueError(f"Invalid duration format: {text}")
        minutes, seconds = text.split(":")
        time = (int(minutes) * SECONDS_IN_MIN) + int(seconds)
        return cls(time)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Duration):
            return NotImplemented
        return self.seconds == other.seconds

    def __lt__(self, other: Duration) -> bool:
        if not isinstance(other, Duration):
            return NotImplemented
        return self.seconds < other.seconds

    def __add__(self, other: Duration) -> Duration:
        if not isinstance(other, Duration):
            return NotImplemented
        return Duration(self.seconds + other.seconds)

    def __radd__(self, other):
        if other == 0:
            return self
        return NotImplemented


def run_task_1():
    track = Duration(185)

    assert track.seconds == 185
    assert str(track) == "3:05"
    assert repr(track) == "Duration(185)"
    assert str([track]) == "[Duration(185)]"
    assert eval(repr(track)).seconds == 185

    assert str(Duration(0)) == "0:00"
    assert str(Duration(59)) == "0:59"
    assert str(Duration(60)) == "1:00"
    assert str(Duration(3725)) == "62:05"

    track.seconds = 200
    assert str(track) == "3:20"

    try:
        Duration(-1)
    except ValueError as error:
        assert str(error) == "Duration cannot be negative"
    else:
        raise AssertionError("Duration(-1) must raise ValueError")

    try:
        track.seconds = -5
    except ValueError:
        assert track.seconds == 200
    else:
        raise AssertionError("Negative seconds must raise ValueError")

    print("Task 1: OK")


# Що виправляли по ходу:
# - self._seconds у __str__ і __repr__ -> self.seconds, через гетер


# =============================================================================
# ЗАДАЧА 2. Створення з рядка, порівняння, додавання
# -----------------------------------------------------------------------------
# Теми: @staticmethod, @classmethod, @total_ordering, __add__, __radd__
#   Duration.from_string("3:05") -> Duration(185)
#   ==, <, <=, >, >=, +, sum()
#   Код — у класі Duration вище
# =============================================================================


def run_task_2():
    assert Duration.is_valid_format("3:05") is True
    assert Duration.is_valid_format("62:05") is True
    assert Duration.is_valid_format("3:5") is False
    assert Duration.is_valid_format("3:60") is False
    assert Duration.is_valid_format("-3:05") is False
    assert Duration.is_valid_format("3:05 min") is False
    assert Duration.is_valid_format("") is False

    assert Duration.from_string("3:05").seconds == 185
    assert Duration.from_string("0:00").seconds == 0

    try:
        Duration.from_string("abc")
    except ValueError as error:
        assert str(error) == "Invalid duration format: abc"
    else:
        raise AssertionError("Invalid format must raise ValueError")

    class LongDuration(Duration):
        pass

    assert type(LongDuration.from_string("3:05")) is LongDuration

    short = Duration(60)
    long = Duration(200)

    assert short == Duration(60)
    assert short != long
    assert short != 60
    assert short < long
    assert short <= Duration(60)
    assert long > short
    assert long >= short
    assert sorted([long, short]) == [short, long]

    total = short + long
    assert total == Duration(260)
    assert short.seconds == 60
    assert long.seconds == 200
    assert sum([short, long, Duration(5)]) == Duration(265)

    try:
        short < 100
    except TypeError:
        pass
    else:
        raise AssertionError("Duration < int must raise TypeError")

    try:
        short + 5
    except TypeError:
        pass
    else:
        raise AssertionError("Duration + int must raise TypeError")

    assert Duration.is_valid_format("100:00") is True
    assert Duration.from_string(str(Duration(6000))) == Duration(6000)

    try:
        5 + short
    except TypeError:
        pass
    else:
        raise AssertionError("int + Duration must raise TypeError")

    print("Task 2: OK")


# from_string повертає cls(...), а не Duration(...), тож працює і для нащадків.
# sum() починає з 0, тобто першим рахує 0 + Duration -> потрібен __radd__.
#
# Що виправляли по ходу:
# - `if isinstance(...)` замість `if not isinstance(...)`: умова навпаки
# - NotImplemented() -> NotImplemented: це значення, його не викликають
# - self.seconds == other -> other.seconds: число порівнювали з об'єктом
# - __add__ через from_string(str(260)) -> ValueError; є число -> Duration(260)
# - __radd__ без return NotImplemented мовчки повертав None
# - \d{1,2} не приймав "100:00" -> \d+


# =============================================================================
# ЗАДАЧА 3. Плейлист як контейнер
# -----------------------------------------------------------------------------
# Теми: __len__, __getitem__, __setitem__, __contains__, sum(..., start)
#   Playlist без UserList: len(p), p[0], p[:2], p[1] = track, "storm" in p
#   total_duration, str -> "Road trip (3 tracks, 8:25)"
#   (__iter__ додано в задачі 4, restore — у задачі 7)
# =============================================================================


@dataclass
class Track:
    title: str
    duration: Duration


class Playlist:
    def __init__(self, name: str) -> None:
        self.name = name
        self._tracks = []

    def _validate_track(self, track: Track) -> None:
        if not isinstance(track, Track):
            raise TypeError("Playlist accepts only Track objects")

    def add(self, track: Track) -> None:
        self._validate_track(track)
        self._tracks.append(track)

    def __len__(self) -> int:
        return len(self._tracks)

    def __getitem__(self, index: int) -> Track:
        return self._tracks[index]

    def __setitem__(self, index: int, track: Track) -> None:
        self._validate_track(track)
        self._tracks[index] = track

    def __contains__(self, item) -> bool:
        if isinstance(item, str):
            return any(track.title.lower() == item.lower() for track in self._tracks)
        return item in self._tracks

    @property
    def total_duration(self) -> Duration:
        return sum((track.duration for track in self._tracks), Duration(0))

    def __str__(self) -> str:
        return f"{self.name} ({len(self)} tracks, {self.total_duration})"

    def __iter__(self):
        yield from self._tracks

    def restore(self, tracks: list[Track]):
        self._tracks = tracks[:]


def make_playlist() -> Playlist:
    playlist = Playlist("Road trip")
    playlist.add(Track("Intro", Duration(65)))
    playlist.add(Track("Calm", Duration(120)))
    playlist.add(Track("Outro", Duration(200)))
    return playlist


def run_task_3():
    intro = Track("Intro", Duration(65))
    storm = Track("Storm", Duration(240))
    outro = Track("Outro", Duration(200))

    playlist = Playlist("Road trip")
    assert len(playlist) == 0
    assert playlist.total_duration == Duration(0)

    for item in (intro, storm, outro):
        playlist.add(item)

    assert len(playlist) == 3
    assert playlist[0] == intro
    assert playlist[-1] == outro
    assert playlist[:2] == [intro, storm]

    assert "storm" in playlist
    assert "STORM" in playlist
    assert "Unknown" not in playlist
    assert intro in playlist
    assert 42 not in playlist

    assert playlist.total_duration == Duration(505)
    assert str(playlist) == "Road trip (3 tracks, 8:25)"
    assert [item.title for item in playlist] == ["Intro", "Storm", "Outro"]

    playlist[1] = Track("Calm", Duration(120))
    assert playlist[1].title == "Calm"
    assert "storm" not in playlist
    assert len(playlist) == 3
    assert playlist.total_duration == Duration(385)

    try:
        playlist.add("Storm")
    except TypeError as error:
        assert str(error) == "Playlist accepts only Track objects"
    else:
        raise AssertionError("add() must raise TypeError")

    try:
        playlist[0] = "Storm"
    except TypeError:
        assert playlist[0] == intro
    else:
        raise AssertionError("__setitem__ must raise TypeError")

    try:
        playlist[10]
    except IndexError:
        pass
    else:
        raise AssertionError("playlist[10] must raise IndexError")

    print("Task 3: OK")


# for працює і без __iter__: Python викликає __getitem__(0), (1), (2)...,
# доки не отримає IndexError. Для 3 треків це 4 виклики.
#
# Що виправляли по ходу:
# - __setitem__ викликав __getitem__: читав старий трек, новий не зберігав
# - self.__len__() -> len(self): магічні методи напряму не викликають


# =============================================================================
# ЗАДАЧА 4. Ітератор і генератор
# -----------------------------------------------------------------------------
# Теми: __iter__, __next__, StopIteration, yield, yield from
#   TimeLimitIterator(tracks, limit) — треки, поки вміщаються в ліміт
#   tracks_within(tracks, limit) — те саме генератором
#   Playlist.__iter__ — генератор
# =============================================================================


class TimeLimitIterator:
    def __init__(self, tracks: Playlist, limit: Duration):
        self._tracks = tracks
        self._limit = limit
        self._index = 0
        self._elapsed = Duration(0)

    def __iter__(self) -> TimeLimitIterator:
        return self

    def __next__(self) -> Track:
        if self._index >= len(self._tracks):
            raise StopIteration()
        track = self._tracks[self._index]
        time = self._elapsed + track.duration
        if time > self._limit:
            raise StopIteration()
        self._elapsed = time
        self._index = self._index + 1
        return track

    @property
    def elapsed(self) -> Duration:
        return self._elapsed


def tracks_within(tracks: Playlist, limit: Duration):
    duration = Duration(0)
    for track in tracks:
        duration += track.duration
        if duration > limit:
            return
        yield track


def run_task_4():
    playlist = make_playlist()

    iterator = TimeLimitIterator(playlist, Duration(300))
    assert iter(iterator) is iterator
    assert iterator.elapsed == Duration(0)
    assert next(iterator).title == "Intro"
    assert iterator.elapsed == Duration(65)
    assert next(iterator).title == "Calm"
    assert iterator.elapsed == Duration(185)

    try:
        next(iterator)
    except StopIteration:
        assert iterator.elapsed == Duration(185)
    else:
        raise AssertionError("Iterator must raise StopIteration")

    assert list(iterator) == []

    cases = [
        (10, []),
        (184, ["Intro"]),
        (185, ["Intro", "Calm"]),
        (1000, ["Intro", "Calm", "Outro"]),
    ]
    for seconds, expected in cases:
        limit = Duration(seconds)
        by_class = [item.title for item in TimeLimitIterator(playlist, limit)]
        by_generator = [item.title for item in tracks_within(playlist, limit)]
        assert by_class == expected
        assert by_generator == expected

    assert list(TimeLimitIterator([], Duration(100))) == []
    assert list(tracks_within([], Duration(100))) == []

    long_first = [Track("Long", Duration(500)), Track("Short", Duration(10))]
    assert list(TimeLimitIterator(long_first, Duration(100))) == []
    assert list(tracks_within(long_first, Duration(100))) == []

    generator = tracks_within(playlist, Duration(1000))
    assert len(list(generator)) == 3
    assert list(generator) == []

    assert iter(playlist) is not playlist
    assert len(list(playlist)) == 3
    assert len(list(playlist)) == 3

    print("Task 4: OK")


# Генератор утричі коротший. Клас потрібен, коли треба запитати стан: elapsed.
# Зупинка в генераторі — return; raise StopIteration дасть RuntimeError.
#
# Що виправляли по ходу:
# - час записувався до перевірки ліміту -> спершу локальна змінна
# - self._elapsed += time додавав час двічі -> self._elapsed = time
# - index > len(...) пропускав зайвий індекс -> >=
# - у генераторі перевірка стояла до додавання й запізнювалась на трек
#   -> додати, перевірити, віддати


# =============================================================================
# ЗАДАЧА 5. Функтори
# -----------------------------------------------------------------------------
# Теми: __call__, стан між викликами, клас-декоратор, update_wrapper
#   TrackFilter(min_duration, max_duration)(track) -> bool, checked / passed
#   @CountCalls рахує виклики функції
# =============================================================================


class TrackFilter:
    def __init__(
        self, min_duration: Duration | None = None, max_duration: Duration | None = None
    ):
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.checked = 0
        self.passed = 0

    def __call__(self, track: Track) -> bool:
        self.checked += 1
        if self.min_duration is not None and track.duration < self.min_duration:
            return False
        if self.max_duration is not None and track.duration > self.max_duration:
            return False
        self.passed += 1
        return True


class CountCalls:
    def __init__(self, func: Callable):
        self._func = func
        self.calls = 0
        update_wrapper(self, func)

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self._func(*args, **kwargs)


def run_task_5():
    playlist = make_playlist()
    intro, _, outro = playlist

    short_only = TrackFilter(max_duration=Duration(120))
    assert callable(short_only)
    assert not callable(playlist)
    assert short_only(intro) is True
    assert short_only(outro) is False
    assert short_only.checked == 2
    assert short_only.passed == 1

    long_only = TrackFilter(min_duration=Duration(120))
    assert long_only.checked == 0
    assert [item.title for item in filter(long_only, playlist)] == ["Calm", "Outro"]
    assert long_only.checked == 3
    assert long_only.passed == 2
    assert short_only.checked == 2

    medium = TrackFilter(Duration(100), Duration(150))
    assert [item.title for item in filter(medium, playlist)] == ["Calm"]

    everything = TrackFilter()
    assert len(list(filter(everything, playlist))) == 3

    @CountCalls
    def format_track(track, separator=" - "):
        """Format track for output."""
        return f"{track.title}{separator}{track.duration}"

    assert isinstance(format_track, CountCalls)
    assert format_track.calls == 0
    assert format_track(intro) == "Intro - 1:05"
    assert format_track(intro, separator=": ") == "Intro: 1:05"
    assert format_track.calls == 2
    assert format_track.__name__ == "format_track"
    assert format_track.__doc__ == "Format track for output."

    print("Task 5: OK")


# =============================================================================
# ЗАДАЧА 6. Генератор із send()
# -----------------------------------------------------------------------------
# Теми: send(), close(), try/finally у генераторі
#   average_duration() приймає треки, віддає середню тривалість
#   listening_session(log) пише прослухане в список
# =============================================================================


def average_duration():
    total = Duration(0)
    count = 0
    average = None

    while True:
        track = yield average
        if track is None:
            continue
        total += track.duration
        count += 1
        average = Duration(total.seconds // count)


def listening_session(log: list[str]):
    log.append("Session started")
    count = 0
    try:
        while True:
            track = yield count
            log.append(track.title)
            count += 1
    finally:
        log.append(f"Session closed: {count} tracks")


def run_task_6():
    playlist = make_playlist()
    intro, calm, outro = playlist

    average = average_duration()
    assert next(average) is None
    assert average.send(intro) == Duration(65)
    assert average.send(calm) == Duration(92)
    assert next(average) == Duration(92)
    assert average.send(outro) == Duration(128)
    average.close()

    not_started = average_duration()
    try:
        not_started.send(intro)
    except TypeError:
        pass
    else:
        raise AssertionError("send() before next() must raise TypeError")

    log = []
    session = listening_session(log)
    assert log == []
    assert next(session) == 0
    assert log == ["Session started"]
    assert session.send(intro) == 1
    assert session.send(calm) == 2
    session.close()
    assert log == ["Session started", "Intro", "Calm", "Session closed: 2 tracks"]

    try:
        next(session)
    except StopIteration:
        pass
    else:
        raise AssertionError("Closed generator must raise StopIteration")

    empty_log = []
    listening_session(empty_log).close()
    assert empty_log == []

    print("Task 6: OK")


# Один `track = yield average` замість двох yield, як у лекції: тоді після
# кожного send() не потрібен зайвий next().
# close() кидає GeneratorExit на місці yield, тому finally спрацьовує.
#
# Що виправляли по ходу:
# - total.seconds / count давав float -> Duration(total.seconds // count)


# =============================================================================
# ЗАДАЧА 7. Контекстні менеджери
# -----------------------------------------------------------------------------
# Теми: __enter__, __exit__, @contextmanager, копія vs посилання
#   PlaylistEditor(playlist, log) і edit_playlist(playlist, log):
#   помилка в блоці with -> плейлист повертається до початкового стану
# =============================================================================


class PlaylistEditor:
    def __init__(self, playlist: Playlist, log: list[str]):
        self.playlist = playlist
        self.log = log
        self._backup = []

    def __enter__(self):
        self._backup = self.playlist[:]
        self.log.append("Edit started")
        return self.playlist

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            self.playlist.restore(self._backup)
            self.log.append("Rolled back")
        self.log.append("Edit finished")
        return False


@contextmanager
def edit_playlist(playlist: Playlist, log: list[str]):
    tracks = playlist[:]
    log.append("Edit started")
    try:
        yield playlist
    except Exception:
        playlist.restore(tracks)
        log.append("Rolled back")
        raise
    finally:
        log.append("Edit finished")


def run_task_7():
    intro, calm, outro = make_playlist()

    for editor in (PlaylistEditor, edit_playlist):
        party = Playlist("Party")
        party.add(intro)

        log = []
        with editor(party, log) as edited:
            assert edited is party
            assert log == ["Edit started"]
            edited.add(calm)

        assert [item.title for item in party] == ["Intro", "Calm"]
        assert log == ["Edit started", "Edit finished"]

        log = []
        try:
            with editor(party, log) as edited:
                edited.add(outro)
                edited[0] = outro
                edited.add("not a track")
        except TypeError as error:
            assert str(error) == "Playlist accepts only Track objects"
        else:
            raise AssertionError("Error must not be suppressed")

        assert [item.title for item in party] == ["Intro", "Calm"]
        assert log == ["Edit started", "Rolled back", "Edit finished"]

        backup = party[:]
        party.restore(backup)
        party.add(outro)
        assert len(party) == 3
        assert len(backup) == 2

    print("Task 7: OK")


# Якби __exit__ повертав True, код після with працював би далі, ніби помилки
# не було, і про невдале редагування ніхто б не дізнався.
#
# Що виправляли по ходу:
# - _backup = self.playlist — той самий об'єкт, а не копія -> RecursionError
# - edit_playlist відновлював із уже зміненого списку, а не з копії
# - restore зберігав посилання на чужий список -> tracks[:]


# =============================================================================
# Запуск усіх задач
# =============================================================================


if __name__ == "__main__":
    for task in (
        run_task_1,
        run_task_2,
        run_task_3,
        run_task_4,
        run_task_5,
        run_task_6,
        run_task_7,
    ):
        task()
