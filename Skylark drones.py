import os
import pandas as pd

# Show where Python is running from
print("Current Working Directory:")
print(os.getcwd())


# -------------------------------
# LOAD CSV FILES FROM DOWNLOADS
# -------------------------------

pilots = pd.read_csv(
    "C:/Users/bhasv/Downloads/pilot_roster.csv"
)

drones = pd.read_csv(
    "C:/Users/bhasv/Downloads/drone_fleet.csv"
)

missions = pd.read_csv(
    "C:/Users/bhasv/Downloads/missions.csv"
)


# -------------------------------
# PREVIEW DATA
# -------------------------------

print("\n--- Pilots Preview ---")
print(pilots.head())

print("\n--- Drones Preview ---")
print(drones.head())

print("\n--- Missions Preview ---")
print(missions.head())


# -------------------------------
# COLUMN NAMES
# -------------------------------

print("\n--- Column Names ---")
print("Pilot Columns:", pilots.columns)
print("Drone Columns:", drones.columns)
print("Mission Columns:", missions.columns)


# -------------------------------
# MISSING VALUES
# -------------------------------

print("\n--- Missing Values ---")
print("\nPilots:")
print(pilots.isnull().sum())

print("\nDrones:")
print(drones.isnull().sum())

print("\nMissions:")
print(missions.isnull().sum())


# -----------------------------------------
# GOOGLE SHEETS CONNECTION 
# -----------------------------------------

import gspread
from oauth2client.service_account import ServiceAccountCredentials

print("\nConnecting to Google Sheets...")

# API scope
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

# Full path to credentials.json (Downloads folder)
creds = ServiceAccountCredentials.from_json_keyfile_name(
    "C:/Users/bhasv/Downloads/credentials.json",
    scope
)

client = gspread.authorize(creds)

# Open spreadsheet
sheet = client.open("Skylark Drone Operations DB")

# Access worksheets
pilot_sheet = sheet.worksheet("pilot_roster")
drone_sheet = sheet.worksheet("drone_fleet")
mission_sheet = sheet.worksheet("missions")

# Read pilot data
pilot_data = pilot_sheet.get_all_records()

print("\n--- Pilot Data From Google Sheets ---")
print(pilot_data)

import pandas as pd

# Convert sheet data → DataFrames

pilot_df = pd.DataFrame(
    pilot_sheet.get_all_records()
)

drone_df = pd.DataFrame(
    drone_sheet.get_all_records()
)

mission_df = pd.DataFrame(
    mission_sheet.get_all_records()
)

print("\nPilot DataFrame Loaded")
print(pilot_df.head())

def get_available_pilots(skill):

    available = pilot_df[
        (pilot_df["status"] == "Available") &
        (pilot_df["skills"].str.contains(skill))
    ]

    return available

def calculate_pilot_cost(pilot_id, days):

    pilot = pilot_df[
        pilot_df["pilot_id"] == pilot_id
    ]

    rate = pilot["daily_rate_inr"].values[0]

    return rate * days

def get_weather_compatible_drones(weather):

    if weather == "Rainy":
        return drone_df[
            drone_df["weather_resistance"]
            .str.contains("IP43")
        ]

    return drone_df[
        drone_df["status"] == "Available"
    ]
def assign_pilot_to_mission(project_id):

    mission = mission_df[
        mission_df["project_id"] == project_id
    ]

    skill = mission["required_skills"].values[0]

    pilots = get_available_pilots(skill)

    return pilots

def check_certification(pilot_id, project_id):

    pilot = pilot_df[
        pilot_df["pilot_id"] == pilot_id
    ]

    mission = mission_df[
        mission_df["project_id"] == project_id
    ]

    pilot_certs = pilot["certifications"].values[0]
    required = mission["required_certs"].values[0]

    if required in pilot_certs:
        return "Certification OK"
    else:
        return "Certification Mismatch"

def check_budget(pilot_id, project_id, days):

    mission = mission_df[
        mission_df["project_id"] == project_id
    ]

    budget = mission[
        "mission_budget_inr"
    ].values[0]

    cost = calculate_pilot_cost(
        pilot_id,
        days
    )

    if cost <= budget:
        return "Within Budget"
    else:
        return "Budget Exceeded"

def check_drone_maintenance(drone_id):

    drone = drone_df[
        drone_df["drone_id"] == drone_id
    ]

    status = drone["status"].values[0]

    if status == "Maintenance":
        return "Drone Under Maintenance"
    else:
        return "Drone Available"

def check_weather_risk(drone_id, project_id):

    drone = drone_df[
        drone_df["drone_id"] == drone_id
    ]

    mission = mission_df[
        mission_df["project_id"] == project_id
    ]

    weather = mission["weather_forecast"].values[0]
    resistance = drone[
        "weather_resistance"
    ].values[0]

    if weather == "Rainy" and "IP43" not in resistance:
        return "Weather Risk"
    else:
        return "Weather Compatible"

def check_location_conflict(pilot_id, drone_id, project_id):

    pilot_loc = pilot_df[
        pilot_df["pilot_id"] == pilot_id
    ]["location"].values[0]

    drone_loc = drone_df[
        drone_df["drone_id"] == drone_id
    ]["location"].values[0]

    mission_loc = mission_df[
        mission_df["project_id"] == project_id
    ]["location"].values[0]

    if pilot_loc == drone_loc == mission_loc:
        return "No Location Conflict"
    else:
        return "Location Mismatch"

def urgent_reassignment(project_id):

    mission = mission_df[
        mission_df["project_id"] == project_id
    ]

    skill = mission[
        "required_skills"
    ].values[0]

    weather = mission[
        "weather_forecast"
    ].values[0]

    print("\n--- Urgent Reassignment Triggered ---")

    # Replacement pilots
    pilots = get_available_pilots(skill)

    print("\nAvailable Replacement Pilots:")
    print(pilots)

    # Replacement drones
    drones = get_weather_compatible_drones(weather)

    print("\nWeather Compatible Drones:")
    print(drones)

print("\n--- Skylark Drone Coordinator Agent ---")

while True:

    query = input(
        "\nEnter request (or type exit): "
    )

    if query.lower() == "exit":
        break

    elif "available pilots" in query:
        skill = input("Enter skill: ")
        print(get_available_pilots(skill))

    elif "pilot cost" in query:
        pid = input("Pilot ID: ")
        days = int(input("Mission days: "))
        print(calculate_pilot_cost(pid, days))

    elif "urgent reassignment" in query:
        pid = input("Project ID: ")
        urgent_reassignment(pid)

    else:
        print("Request not recognized.")