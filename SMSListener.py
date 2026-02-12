import time
import CustomerEngagement
import SchedularAgent
import config
from datetime import datetime
import sys

def listen_for_sms(phone_number):
    """
    Polls Twilio for new messages from the given phone number.
    If a message is found that matches a slot datetime, it books the slot.
    """
    print(f"\n--- SMS Listener Started ---")
    print(f"Listening for replies from {phone_number}...")
    print("Press Ctrl+C to stop.\n")

    last_checked_time = datetime.now()
    # Normalize phone numbers for comparison
    target_number = phone_number.replace(" ", "")

    try:
        while True:
            # 1. Check for new message
            body, date_sent = CustomerEngagement.get_latest_reply(target_number)
            
            if body and date_sent:
                # Naive check: ensure message is recent (sent after we started listening)
                # Note: date_sent from Twilio is timezone aware (UTC), so we need care.
                # For simplicity in this demo, we just check if the body is a valid slot.
                # In a real app, track message SIDs to avoid re-processing.
                
                print(f"\n[Received SMS] From: {target_number}")
                print(f"Body: {body}")

                # 2. Try to book the slot
                print("Attempting to book slot...")
                booked_slot = SchedularAgent.book_slot_from_response(
                    body,
                    vehicle_id="VN1234", # Hardcoded for demo
                    risk_level="High",
                    service_type="Emergency Repair",
                    vehicle_type="Car"
                )

                if booked_slot:
                    print(f"SUCCESS: Slot {booked_slot} booked!")
                    
                    # 3. Send confirmation SMS
                    CustomerEngagement.TwilioAgent().send_sms(
                        target_number, 
                        f"Confirmed! Your service is booked for {booked_slot}. See you then!"
                    )
                    print("Confirmation SMS sent. Exiting listener.")
                    break
                else:
                    print("Message did not match any free slot or slot is full.")
            
            # Wait before next poll
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(5)

    except KeyboardInterrupt:
        print("\nListener stopped by user.")
    except Exception as e:
        print(f"\nError in listener: {e}")

if __name__ == "__main__":
    # Ensure not in mock mode for polling to work (or handle gracefully)
    if config.MOCK_MODE:
        print("Warning: MOCK_MODE is enabled. Polling will not receive real SMS.")
        print("To test, disable MOCK_MODE in config.py")
    
    # Use Sankar's number from telemetry
    listen_for_sms("+919445735797")
