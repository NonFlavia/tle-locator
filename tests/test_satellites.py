"""Tests for satellites.py. They never use the real internet.

The sample file contains three fictional satellites:
    99002  FITTIZIO-2
    99003  (no name)
    99004  FITTIZIO-3
"""
import os
import shutil
import time

import pytest
from skyfield import iokit

import satellites

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)
SAMPLE_PATH = os.path.join(PROJECT_DIR, "data", "tle_multi_fittizio.tle")

FAKE_URL = "https://example.invalid/tle"
SECONDS_IN_A_DAY = 24 * 60 * 60

# What the fake CelesTrak sends back: only one satellite, so it is easy
# to tell the new data (1 satellite) from the old data (3 satellites).
NEW_TLE = """FITTIZIO-3
1 99004U 26004A   26355.10000000 -.00001234  00000-0 -10000-4 0    17
2 99004  42.0000  10.0000 0009999 200.0000 160.0000 13.80000000    19
"""


# ---------- Fake downloads: used in place of Skyfield's real one ----------

def download_that_works(url, path, *args, **kwargs):
    with open(path, "w") as file:
        file.write(NEW_TLE)


def download_without_internet(url, path, *args, **kwargs):
    raise OSError("no internet")


def download_with_bad_reply(url, path, *args, **kwargs):
    with open(path, "w") as file:
        file.write("server error")


# ---------- Helpers ----------

def load_sample():
    return satellites.load_satellites(SAMPLE_PATH)


def create_old_file(folder):
    """Copy the sample into folder, as if downloaded 40 days ago."""
    path = os.path.join(folder, "stations.tle")
    shutil.copyfile(SAMPLE_PATH, path)
    forty_days_ago = time.time() - 40 * SECONDS_IN_A_DAY
    os.utime(path, (forty_days_ago, forty_days_ago))
    return path


def get_time_after_epoch(days):
    """The moment that comes `days` days after the first TLE's epoch."""
    first_satellite = load_sample()[0]
    return satellites.ts.tt_jd(first_satellite.epoch.tt + days)


# ---------- Searching by number ----------

def test_find_by_number():
    found = satellites.find_by_number(load_sample(), 99004)
    assert found.name == "FITTIZIO-3"


def test_unknown_number_gives_an_error():
    with pytest.raises(ValueError):
        satellites.find_by_number(load_sample(), 1)


# ---------- Searching by name ----------

def test_find_by_full_name_ignoring_capital_letters():
    found = satellites.find_by_name(load_sample(), "fittizio-2")
    assert found.model.satnum == 99002


def test_find_by_part_of_the_name():
    found = satellites.find_by_name(load_sample(), "zio-3")
    assert found.model.satnum == 99004


def test_name_matching_two_satellites_gives_an_error():
    with pytest.raises(ValueError):
        satellites.find_by_name(load_sample(), "fittizio")


def test_unknown_name_gives_an_error():
    with pytest.raises(ValueError):
        satellites.find_by_name(load_sample(), "unknown")


def test_empty_name_gives_an_error():
    with pytest.raises(ValueError):
        satellites.find_by_name(load_sample(), "")


# ---------- Position ----------

def test_position_at_a_fixed_time():
    # The expected numbers came from this program: the test tells us if
    # the result changes, it does not prove that the result is correct.
    first_satellite = load_sample()[0]
    moment = satellites.ts.utc(2026, 12, 20, 15)

    position = satellites.compute_position(first_satellite, moment)

    # approx: decimal numbers are compared with a small tolerance
    assert position.latitude_deg == pytest.approx(30.612, abs=0.01)
    assert position.longitude_deg == pytest.approx(17.868, abs=0.01)
    assert position.height_km == pytest.approx(418.5, abs=0.5)
    assert position.time_utc == "2026-12-20T15:00:00Z"


# ---------- Refreshing the file ----------
# tmp_path:    an empty temporary folder, given to the test by pytest
# monkeypatch: replaces a piece of code, only until the test ends

def test_fresh_file_is_not_downloaded(tmp_path, monkeypatch):
    monkeypatch.setattr(iokit, "download", download_that_works)
    path = create_old_file(tmp_path)
    now = get_time_after_epoch(days=0)

    result = satellites.get_satellites(path, FAKE_URL, now)

    # still the 3 old satellites: a download would have left only 1
    assert len(result) == 3


def test_old_file_is_replaced(tmp_path, monkeypatch):
    monkeypatch.setattr(iokit, "download", download_that_works)
    path = create_old_file(tmp_path)
    now = get_time_after_epoch(days=40)

    result = satellites.get_satellites(path, FAKE_URL, now)

    assert len(result) == 1
    assert result[0].model.satnum == 99004
    # the file on disk must be the new one too
    assert len(satellites.load_satellites(path)) == 1


def test_old_file_is_kept_without_internet(tmp_path, monkeypatch):
    monkeypatch.setattr(iokit, "download", download_without_internet)
    path = create_old_file(tmp_path)
    now = get_time_after_epoch(days=40)

    result = satellites.get_satellites(path, FAKE_URL, now)

    assert len(result) == 3
    assert len(satellites.load_satellites(path)) == 3


def test_old_file_is_kept_after_a_bad_reply(tmp_path, monkeypatch):
    monkeypatch.setattr(iokit, "download", download_with_bad_reply)
    path = create_old_file(tmp_path)
    now = get_time_after_epoch(days=40)

    result = satellites.get_satellites(path, FAKE_URL, now)

    assert len(result) == 3
    assert len(satellites.load_satellites(path)) == 3
    # the bad reply must not be left behind
    assert not os.path.exists(path + ".new")
