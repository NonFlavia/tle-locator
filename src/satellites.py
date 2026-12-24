import os
import time
from skyfield.api import load, EarthSatellite, wgs84
from skyfield.iokit import parse_tle_file
from skyfield.timelib import Time
from models import SatellitePosition

ts = load.timescale()
REFRESH_AFTER_DAYS = 1  # older than this: download a fresh file
MAX_TLE_AGE_DAYS = 3    # older than this: warn the user
MIN_HOURS_BETWEEN_DOWNLOADS = 2


def load_satellites(path: str) -> list[EarthSatellite]:
    try:
        with load.open(path) as f:
            satellites = list(parse_tle_file(f, ts))
            return satellites
    except FileNotFoundError as error:
        print(f"File not found: {error}")
        return []


def download_satellites(url: str, path: str) -> list[EarthSatellite]:
    # Without reload=True Skyfield reuses the existing file. The download
    # goes to a separate file, so a bad reply cannot destroy the good copy.
    new_path = path + ".new"
    try:
        satellites = load.tle_file(url, reload=True, filename=new_path)
        if not satellites:
            raise OSError(f"no satellites found in the reply from {url}")
        os.replace(new_path, path)
        return satellites
    finally:
        if os.path.exists(new_path):
            os.remove(new_path)


def hours_since_download(path: str) -> float:
    seconds = time.time() - os.path.getmtime(path)
    return seconds / 3600


def get_satellites(path: str, url: str, t: Time) -> list[EarthSatellite]:
    satellites = load_satellites(path)
    if not satellites:
        return download_satellites(url, path)
    age = abs(tle_age_days(satellites[0], t))
    if age <= REFRESH_AFTER_DAYS:
        return satellites
    hours = hours_since_download(path)
    if hours < MIN_HOURS_BETWEEN_DOWNLOADS:
        print(f"TLE is {age:.1f} days old, but the file was downloaded "
              f"{hours:.1f} hours ago: keeping it")
        return satellites
    print(f"Local file is {age:.1f} days from its epoch, downloading")
    try:
        return download_satellites(url, path)
    except OSError as error:
        print(f"Download failed, keeping the local file: {error}")
        return satellites


def get_name(satellite: EarthSatellite) -> str:
    if satellite.name is None:
        return f"SAT {satellite.model.satnum}"
    return satellite.name


def list_names(satellites: list[EarthSatellite]) -> list[str]:
    names = [get_name(sat) for sat in satellites]
    return names


def tle_age_days(satellite: EarthSatellite, t: Time) -> float:
    days = t - satellite.epoch
    return days


def compute_position(satellite: EarthSatellite, t: Time) -> SatellitePosition:
    geocentric = satellite.at(t)
    lat, lon = wgs84.latlon_of(geocentric)
    height = wgs84.height_of(geocentric)
    return SatellitePosition(
        name=get_name(satellite),
        catalog_number=satellite.model.satnum,
        # rounded: a TLE is only accurate to about a kilometre at best
        latitude_deg=round(float(lat.degrees), 3),
        longitude_deg=round(float(lon.degrees), 3),
        height_km=round(float(height.km), 1),
        time_utc=t.utc_iso(),
        tle_epoch_utc=satellite.epoch.utc_iso(),
    )


def find_by_number(
    satellites: list[EarthSatellite], number: int
) -> EarthSatellite:
    for satellite in satellites:
        if satellite.model.satnum == number:
            return satellite
    raise ValueError(f"No satellite with number {number}")


def find_by_name(
    satellites: list[EarthSatellite], name: str
) -> EarthSatellite:
    wanted = name.strip().lower()
    if not wanted:
        raise ValueError("Empty name")

    matches = []
    for satellite in satellites:
        satellite_name = get_name(satellite).lower()
        if satellite_name == wanted:
            return satellite  # an exact name wins over partial matches
        if wanted in satellite_name:
            matches.append(satellite)

    if len(matches) == 0:
        raise ValueError(f"No satellite with name {name}")
    if len(matches) > 1:
        names = ", ".join(list_names(matches))
        raise ValueError(f"'{name}' matches more than one: {names}")
    return matches[0]
