import os
import time
from skyfield.api import load, EarthSatellite, wgs84
from skyfield.iokit import parse_tle_file
from skyfield.timelib import Time
from models import SatellitePosition

ts = load.timescale()
MAX_TLE_AGE_DAYS = 14
MIN_HOURS_BETWEEN_DOWNLOADS = 1


def load_satellites(path: str) -> list[EarthSatellite]:
    try:
        with load.open(path) as f:
            satellites = list(parse_tle_file(f, ts))
            return satellites
    except FileNotFoundError as error:
        print(f"File not found: {error}")
        return []


def download_satellites(url: str, path: str) -> list[EarthSatellite]:
    satellites = load.tle_file(url, filename=path)
    return satellites


def hours_since_download(path: str) -> float:
    seconds = time.time() - os.path.getmtime(path)
    return seconds / 3600


def get_satellites(path: str, url: str, t: Time) -> list[EarthSatellite]:
    satellites = load_satellites(path)
    if not satellites:
        return download_satellites(url, path)
    age = abs(tle_age_days(satellites[0], t))
    if age <= MAX_TLE_AGE_DAYS:
        return satellites
    hours = hours_since_download(path)
    if hours < MIN_HOURS_BETWEEN_DOWNLOADS:
        print(f"TLE is {age:.1f} days old, but the file was downloaded "
              f"{hours:.1f} hours ago: keeping it")
        return satellites
    print(f"Local file is {age:.1f} days from its epoch, downloading")
    return download_satellites(url, path)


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
        latitude_deg=lat.degrees,
        longitude_deg=lon.degrees,
        height_km=height.km,
    )


def find_by_number(
    satellites: list[EarthSatellite], number: int
) -> EarthSatellite:
    by_number = {sat.model.satnum: sat for sat in satellites}
    found = by_number.get(number)
    if found is None:
        raise ValueError(f"No satellite with number {number}")
    return found


def find_by_name(
    satellites: list[EarthSatellite], name: str
) -> EarthSatellite:
    by_name = {get_name(sat).lower(): sat for sat in satellites}
    found = by_name.get(name.lower())
    if found is None:
        raise ValueError(f"No satellite with name {name}")
    return found