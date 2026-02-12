import pandas as pd
from datetime import datetime, timedelta
import calendar
import os
import json
import config

# =========================================================
# CONFIGURATION
# =========================================================
CSV_FILE = config.SERVICE_CALENDAR_FILE

EXPECTED_COLUMNS = [
    "SlotDateTime",
    "Status",
    "VehicleID",
    "RiskLevel",
    "ServiceType",
    "Capacity",
    "Used",
    "VehicleType"
]

SLOT_CAPACITY = 10  # Increased capacity for better testing

# =========================================================
# GENERATE SERVICE SLOTS FOR THE ENTIRE CURRENT MONTH
# =========================================================
def generate_slots():
    rows = []
    now = datetime.now()
    year = now.year
    month = now.month

    # Get number of days in the current month
    _, num_days = calendar.monthrange(year, month)

    for day_num in range(1, num_days + 1):
        day = datetime(year, month, day_num)

        for hour in range(9, 18):  # 9 AM to 5 PM
            slot_dt = day.replace(
                hour=hour, minute=0, second=0, microsecond=0
            )

            # Skip past slots in the current month
            # if slot_dt < now:
            #     continue

            rows.append([
                slot_dt.strftime("%Y-%m-%d %H:%M"),
                "FREE",
                "",
                "",
                "",
                SLOT_CAPACITY,
                0,
                ""
            ])

    df = pd.DataFrame(rows, columns=EXPECTED_COLUMNS)
    df.to_csv(CSV_FILE, index=False)

    print(f"Generated {len(rows)} slots for {calendar.month_name[month]} {year} and saved to {CSV_FILE}")



# =========================================================
# LOAD CALENDAR
# =========================================================
def load_calendar():
    # 1. Check if file exists or is empty
    if not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        print("Calendar missing or empty. Initializing...")
        generate_slots()

    df = pd.read_csv(CSV_FILE)

    if df.empty:
        print("Calendar is empty. Initializing...")
        generate_slots()
        df = pd.read_csv(CSV_FILE)


    df["SlotDateTime"] = pd.to_datetime(df["SlotDateTime"])

    # 2. Check if the calendar is for the current month
    now = datetime.now()
    if not df.empty:
        first_slot_dt = df["SlotDateTime"].iloc[0]

        if first_slot_dt.month != now.month or first_slot_dt.year != now.year:
            print(f"New month detected ({calendar.month_name[now.month]}). Refreshing calendar...")
            generate_slots()
            df = pd.read_csv(CSV_FILE)

            df["SlotDateTime"] = pd.to_datetime(df["SlotDateTime"])

    df["Capacity"] = df["Capacity"].astype(int)
    df["Used"] = df["Used"].astype(int)

    text_cols = [
        "Status",
        "VehicleID",
        "RiskLevel",
        "ServiceType",
        "VehicleType"
    ]
    df[text_cols] = df[text_cols].fillna("")

    return df


# =========================================================
# EXPORT TO DASHBOARD (JAVASCRIPT)
# =========================================================
def export_to_javascript():
    """
    Exports the current calendar state to dashboard/scheduler_data.js
    for frontend synchronization.
    """
    df = load_calendar()
    
    # 1. Available Slots (for the list)
    free_slots = df[df["Status"] == "FREE"].copy()
    all_service_slots = []
    for _, row in free_slots.iterrows():
        dt = row["SlotDateTime"]
        all_service_slots.append({
            "id": int(dt.timestamp()), # unique ID based on time
            "day": dt.strftime("%A"),
            "time": dt.strftime("%H:%M")
        })

    # 2. Stats and Active Bookings
    booked_slots = df[df["Used"] > 0].copy()
    active_bookings = []
    for _, row in booked_slots.iterrows():
        active_bookings.append({
            "vehicleId": row["VehicleID"] if row["VehicleID"] else "UNKNOWN",
            "service": row["ServiceType"] if row["ServiceType"] else "Service",
            "risk": row["RiskLevel"] if row["RiskLevel"] else "Medium"
        })

    stats = {
        "freeCount": int(len(df[df["Status"] == "FREE"])),
        "bookedCount": int(len(df[df["Status"] != "FREE"])),
        "activeBookings": active_bookings
    }

    # 3. Write to JS file
    js_content = f"""
        window.allServiceSlots = {json.dumps(all_service_slots)};
        window.calendarStats = {json.dumps(stats)};
    """
    
    js_path = config.SCHEDULER_DATA_JS
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(js_path), exist_ok=True)
        with open(js_path, "w") as f:
            f.write(js_content)
        print(f"Sync: Dashboard data updated in {js_path}")
    except Exception as e:
        print(f"Sync Warning: Could not update dashboard data: {e}")



# =========================================================
# FUNCTION 1: GET RANDOM FREE SLOTS
# =========================================================
def get_free_slots(days_ahead=5, max_slots=5):
    """
    Returns RANDOM human-readable free slots
    Example: ["Tuesday 11 AM", "Wednesday 10 AM"]
    """

    df = load_calendar()
    now = datetime.now()
    end_date = now + timedelta(days=days_ahead)

    valid_slots = df[
        (df["Status"] == "FREE") &
        (df["Used"] < df["Capacity"]) &
        (df["SlotDateTime"] >= now) &
        (df["SlotDateTime"] <= end_date)
    ]

    if valid_slots.empty:
        return []

    sampled = valid_slots.sample(
        n=min(max_slots, len(valid_slots))
    )

    return sampled["SlotDateTime"].dt.strftime("%b %d %I %p").tolist()


# =========================================================
# FUNCTION 2: BOOK SLOT FROM CUSTOMER RESPONSE
# =========================================================
def book_slot_from_response(customer_response, vehicle_id="", risk_level="", service_type="", vehicle_type=""):
    """
    Books slot based on customer speech or text and updates extra fields.
    Example input: "Feb 05 09 AM"
    """

    response = customer_response.lower().strip()
    df = load_calendar()

    for idx, row in df.iterrows():
        # Check if slot has capacity
        if row["Used"] >= row["Capacity"]:
            continue

        slot_name = row["SlotDateTime"].strftime("%b %d %I %p").lower()

        if slot_name in response:
            df.at[idx, "Used"] += 1

            # Update extra fields
            df.at[idx, "VehicleID"] = vehicle_id
            df.at[idx, "RiskLevel"] = risk_level
            df.at[idx, "ServiceType"] = service_type
            df.at[idx, "VehicleType"] = vehicle_type

            # Update status to FULL only if capacity is reached
            if df.at[idx, "Used"] >= df.at[idx, "Capacity"]:
                df.at[idx, "Status"] = "FULL"
            else:
                df.at[idx, "Status"] = "BOOKED"

            df.to_csv(CSV_FILE, index=False)
            
            # Sync with dashboard
            export_to_javascript()
            
            return row["SlotDateTime"].strftime("%b %d %I %p")



    return None

# =========================================================
# MAIN TEST
# =========================================================
if __name__ == "__main__":
    # Calendar is now loaded/refreshed automatically in load_calendar()

    print("\nAvailable Slots for Customer:")
    slots = get_free_slots()

    if not slots:
        print("No free slots available")

    else:
        for s in slots:
            print("-", s)

    user_input = input("\nCustomer says (e.g. Feb 05 09 AM): ")

    # Example of passing parameters
    booked = book_slot_from_response(
        user_input,
        vehicle_id="TN-01-AB-1234",
        risk_level="MEDIUM",
        service_type="Periodic Maintenance",
        vehicle_type="SUV"
    )

    if booked:
        print(f"\nSlot successfully booked: {booked}")
    else:
        print("\nNo matching slot found")
