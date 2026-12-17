"""Central configuration: file paths, column names, colours and labels.

Change values here rather than in the rest of the code.
"""
import os
from pathlib import Path

# --- Paths -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
# Override with the ACCOR_DATA_FILE environment variable to use another file.
DATA_FILE = Path(os.environ.get("ACCOR_DATA_FILE", BASE_DIR / "Data_Accor.xlsx"))
CACHE_DIR = BASE_DIR / ".cache"          # parsed data is cached here (Excel is slow to read)

# --- Source column names -> internal names ----------------------------------
COLUMN_RENAMES = {
    "Date": "date",
    "IdReservation": "reservation_id",
    "booking channel": "channel",
    "City": "city",
    "Country": "country",
    "Continent": "continent",
    "Amount": "amount",
    "MemberDiscount": "member_discount",
    "RoomServices": "room_services",
    "NbRooms": "nb_rooms",
    "Hotel": "brand",
    "TypeOfRoom": "room_type",
    "ReasonForStay": "reason",
}

# Fixes for inconsistent spellings found in the source file.
VALUE_FIXES = {
    "channel": {"On-Line": "On-line"},
    "continent": {"ND": "Unknown"},
}

# --- Dimensions offered as filters / breakdowns (internal name -> label) -----
FILTER_DIMENSIONS = {
    "continent": "Continent",
    "country": "Country",
    "channel": "Booking channel",
    "reason": "Reason for stay",
    "room_type": "Room type",
}
BREAKDOWN_DIMENSIONS = {
    "channel": "Booking channel",
    "reason": "Reason for stay",
    "room_type": "Room type",
    "continent": "Continent",
}

# --- Metrics -----------------------------------------------------------------
METRICS = {
    "revenue": "Revenue",
    "reservations": "Reservations",
}

# --- Colours (validated reference palette, light mode) -----------------------
# Categorical slots are assigned to entities in a fixed order so that a brand
# keeps its colour whatever the filters are. The first three slots pass the
# colour-blind safety checks for every pair.
CATEGORICAL = ["#257de0", "#f47230", "#00b894"]
BRAND_ORDER = ["Ibis", "Sofitel", "Mercure"]
BRAND_COLORS = dict(zip(BRAND_ORDER, CATEGORICAL))

# Single-hue sequential ramp (light -> dark) for magnitude (map, heatmap).
SEQUENTIAL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
SINGLE_SERIES = "#257de0"

INK = {
    "primary": "#191919",
    "secondary": "#666666",
    "grid": "#e7e7e7",
    "axis": "#c2c2c2",
    "surface": "#ffffff",
}
FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", sans-serif'

# --- Trend time step ---------------------------------------------------------
# (max span in days, pandas period code, unit label, hover date format).
# The first grain whose max span covers the selected period is used.
TIME_GRAINS = [
    (62, "D", "day", "%a %d %b %Y"),
    (366, "W", "week", "Week of %d %b %Y"),
    (None, "M", "month", "%B %Y"),
]
SHOW_MARKERS_UP_TO = 31      # draw point markers when a line has this many points or fewer

# --- Misc --------------------------------------------------------------------
TOP_N_CITIES = 10
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
