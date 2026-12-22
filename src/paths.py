import os

# la cartella del progetto: src/paths.py -> src -> cartella principale
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TLE_PATH = os.path.join(BASE_DIR, "data", "stations.tle")
OUTPUT_DIR = os.path.join(BASE_DIR, "HERE_SEARCHING_RES")
CELESTRAK_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle"