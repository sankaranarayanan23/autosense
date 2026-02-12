import pandas as pd
import os
import predict
import SchedularAgent
import CustomerEngagement
from datetime import datetime
import config

# =========================================================
# CONFIGURATION
# =========================================================
TELEMETRY_FILE = config.TELEMETRY_FILE
VEHICLE_DB_FILE = config.VEHICLE_DB_FILE

def update_dashboard_status(vehicle_id, status, risk_level):
    """Updates the dashboard's vehicle status CSV."""
    if not os.path.exists(VEHICLE_DB_FILE):
        return

    try:
        df = pd.read_csv(VEHICLE_DB_FILE)
        # Update or add vehicle
        if vehicle_id in df['Vehicle ID'].values:
            idx = df[df['Vehicle ID'] == vehicle_id].index[0]
            df.at[idx, 'Status'] = status
            df.at[idx, 'Risk Level'] = risk_level
        else:
            new_row = pd.DataFrame([{
                'Vehicle ID': vehicle_id,
                'Status': status,
                'Risk Level': risk_level
            }])
            df = pd.concat([df, new_row], ignore_index=True)
        
        df.to_csv(VEHICLE_DB_FILE, index=False)
        print(f"Dashboard Sync: {vehicle_id} status updated to {risk_level}")
        
        # Also export to JS for the frontend
        export_vehicle_data_to_js(vehicle_id, status, risk_level)
    except Exception as e:
        print(f"Dashboard Sync Error: {e}")

def export_vehicle_data_to_js(vehicle_id, status, risk_level):
    """Exports vehicle status to a JS file for the dashboard."""
    js_content = f"""
    window.vehicleStatus = {{
        id: "{vehicle_id}",
        status: "{status}",
        risk: "{risk_level}",
        lastUpdated: "{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    }};
    """
    
    # Path to the JS file in the dashboard directory
    # We assume 'dashboard' is in the same directory as this script.
    # Better to use config, but for now we follow the existing pattern or use config if available.
    dashboard_dir = os.path.join(config.BASE_DIR, "dashboard")
    js_path = os.path.join(dashboard_dir, "vehicle_data.js")
    
    try:
        os.makedirs(dashboard_dir, exist_ok=True)
        with open(js_path, "w") as f:
            f.write(js_content)
        print(f"Dashboard JS Sync: Updated {js_path}")
    except Exception as e:
        print(f"Dashboard JS Sync Error: {e}")

def run_diagnostics():
    print("\nMaster Agent Started...")
    
    if not os.path.exists(TELEMETRY_FILE):
        print(f"Error: {TELEMETRY_FILE} not found.")
        return

    # Load telemetry data
    try:
        telemetry_df = pd.read_csv(TELEMETRY_FILE)
    except Exception as e:
        print(f"Error reading telemetry: {e}")
        return

    print(f"Processing {len(telemetry_df)} vehicle records...")

    for idx, row in telemetry_df.iterrows():
        name = row['Name']
        phone = str(row['Phone Number'])
        vehicle_id = row.get('VehicleID', 'VN1234') # Use VN1234 as default for dashboard test
        
        print(f"\n--- Checking {name}'s vehicle ({vehicle_id}) ---")
        
        # 1. Predict engine condition
        prediction = predict.predict_engine_condition(
            rpm=row['Engine rpm'],
            lub_oil_pressure=row['Lub oil pressure'],
            fuel_pressure=row['Fuel pressure'],
            coolant_pressure=row['Coolant pressure'],
            lub_oil_temp=row['lub oil temp'],
            coolant_temp=row['Coolant temp']
        )
        
        if prediction is None:
            print(f"Warning: Prediction failed for {name}. Skipping...")
            continue

        if prediction == 1:
            print(f"Engine status: GOOD. No action required for {name}.")
            update_dashboard_status(vehicle_id, "Engine Normal", "Low")
        else:
            print(f"Engine status: BAD! Failure predicted for {name}.")
            
            # 2. Update Dashboard to show "High" risk (triggers MCQ on login)
            update_dashboard_status(vehicle_id, "Critical Engine Failure Predicted", "High")
            
            # 3. Get free slots (to show in SMS)
            available_slots = SchedularAgent.get_free_slots(days_ahead=7, max_slots=5)
            
            # 4. Notify user via Twilio
            print(f"Triggering urgent alerts for {name}...")
            # Ensure CustomerEngagement uses the updated config based agent
            CustomerEngagement.notify_via_call(name, phone)
            CustomerEngagement.send_slot_options(name, phone, available_slots)
            
            print(f"ALERT: {name} has been notified. They can now book via the Dashboard using ID: {vehicle_id}")

    print("\nMaster Agent diagnostic run completed.")

if __name__ == "__main__":
    run_diagnostics()
