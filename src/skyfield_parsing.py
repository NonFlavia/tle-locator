from skyfield.api import load, EarthSatellite, wgs84
from skyfield.iokit import parse_tle_file
from skyfield.timelib import Time
# from datetime import datetime
from models import SatellitePosition
from paths import OUTPUT_DIR, TLE_PATH, CELESTRAK_URL
import os
import time

os.makedirs(OUTPUT_DIR, exist_ok=True)

ts = load.timescale()
MAX_TLE_AGE_DAYS = 14

MIN_HOURS_BETWEEN_DOWNLOADS = 1
def hours_since_download(path: str) -> float:
    seconds = time.time() - os.path.getmtime(path)
    return seconds / 3600

def load_satellites(path: str) -> list[EarthSatellite]:
    try:
        with load.open(path) as f:
            satellites  = list(parse_tle_file(f,ts))
            return satellites
    except FileNotFoundError as error:
        print(f"File not found: {error}")
        return []


def download_satellites(url: str, path: str) -> list[EarthSatellite]:
    satellites = load.tle_file(url, filename=path)
    return satellites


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
    return download_satellites(url)


def get_name(satellite: EarthSatellite) -> str:
    if satellite.name is None:
        return f"SAT {satellite.model.satnum}"
    return satellite.name

def list_names(satellites: list[EarthSatellite]) -> list[str]:
    names = [get_name(sat) for sat in satellites]
    return names


def ask_for_satellite(satellites: list[EarthSatellite]) -> EarthSatellite:
    print("Type a satellite name or catalog number, or 'list' to see them all")
    while True:
        answer = input("> ").strip()
        if answer in ("?", "list"):
            for name in list_names(satellites):
                print(" -", name)
            continue
        if answer in ("q", "quit"):
            raise ValueError("No satellite chosen")
        try:
            if answer.isdigit():
                return find_by_number(satellites, int(answer))
            return find_by_name(satellites, answer)
        except ValueError as error:
            print(error)
            print("Choose a valid satellite, or type 'list' to see them all")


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



def tle_age_days(satellite: EarthSatellite, t: Time) -> float:
    days = t - satellite.epoch
    return days



def find_by_number(satellites: list[EarthSatellite], number: int) -> EarthSatellite:
    by_number = {sat.model.satnum: sat for sat in satellites}
    found = by_number.get(number)
    if found is None:
        raise ValueError(f"No satellite with number {number}")
    return found


def find_by_name(satellites: list[EarthSatellite], name: str) -> EarthSatellite:
    by_name = {get_name(sat).lower(): sat for sat in satellites}
    found = by_name.get(name.lower())
    if found is None:
        raise ValueError(f"No satellite with name {name}")
    return found


def build_path(position: SatellitePosition, version: int) -> str:
    file_name = f"{position.catalog_number}_v{version}.txt"
    return os.path.join(OUTPUT_DIR, file_name)


def choose_output_path(position: SatellitePosition) -> str:
    output_path = build_path(position, 0)
    if not os.path.exists(output_path):
        return output_path
    answer = input("File exists. Overwrite? (y/n): ")
    if answer.lower() == "y":
        return output_path
    version = 1
    while os.path.exists(build_path(position, version)):
        version += 1
    return build_path(position, version)


def save_position(position: SatellitePosition, output_path: str) -> None:
    with open(output_path, "w") as f:
        for key, value in position.model_dump().items():
            f.write(f"{key}: {value}\n")


def print_position(position: SatellitePosition) -> None:
    for key, value in position.model_dump().items():
        print(f"{key}: {value}")


def main() -> None:
    t = ts.now()
    satellites = get_satellites(TLE_PATH, CELESTRAK_URL, t)
    print("Loaded", len(satellites), "satellites")
    try:
        found = ask_for_satellite(satellites)
        age = abs(tle_age_days(found, t))
        if age > MAX_TLE_AGE_DAYS:
            print(f"Warning: this TLE is {age:.1f} days from its epoch")
        position = compute_position(found, t)
        print_position(position)
        output_path = choose_output_path(position)
        save_position(position, output_path)
    except ValueError as error:
        print(error)

if __name__ == "__main__":
    main()