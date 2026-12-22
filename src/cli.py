import os
from skyfield.api import EarthSatellite
from models import SatellitePosition
from satellites import list_names, find_by_number, find_by_name
from output import build_path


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


def print_position(position: SatellitePosition) -> None:
    for key, value in position.model_dump().items():
        print(f"{key}: {value}")
