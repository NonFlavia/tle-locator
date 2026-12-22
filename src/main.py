from paths import TLE_PATH, CELESTRAK_URL
from satellites import ts, get_satellites, tle_age_days, compute_position
from satellites import MAX_TLE_AGE_DAYS
from cli import ask_for_satellite, choose_output_path, print_position
from output import save_position


def main() -> None:
    t = ts.now()
    satellites = get_satellites(TLE_PATH, CELESTRAK_URL, t)
    print("Loaded", len(satellites), "satellites")
    try:
        found = ask_for_satellite(satellites)
        age = abs(tle_age_days(found, t))
        if age > MAX_TLE_AGE_DAYS:
            print(f"Warning: this TLE is {age:.1f} days from its epoch")
        position = compute_position(position, t)
        print_position(position)
        output_path = choose_output_path(position)
        save_position(position, output_path)
    except ValueError as error:
        print(error)


if __name__ == "__main__":
    main()