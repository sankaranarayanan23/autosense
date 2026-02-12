from twilio.rest import Client
import sys
import json
import config

# Twilio credentials from config
TWILIO_ACCOUNT_SID = config.TWILIO_ACCOUNT_SID
TWILIO_AUTH_TOKEN = config.TWILIO_AUTH_TOKEN
TWILIO_CALLER_ID = config.TWILIO_PHONE_NUMBER

# Initialize client only if not in mock mode (although this script seems intended for real execution)
# But since we have config, we should respect MOCK_MODE if we want to test locally without errors.
client = None
if not config.MOCK_MODE:
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    except Exception as e:
        print(f"Error initializing Twilio Client: {e}")

def run_notification(script, message, to_number):
    print(f"Initiating notification for {to_number}...")
    
    results = {}

    if config.MOCK_MODE or client is None:
        print(f"[MOCK CALL] Calling {to_number} with script: {script}")
        print(f"[MOCK SMS] Sending SMS to {to_number}: {message}")
        results['call_sid'] = "mock_call_sid"
        results['sms_sid'] = "mock_sms_sid"
        return results

    # 1. Make the Voice Call
    try:
        # Use inline TwiML to play the message
        twiml_output = f'<Response><Say voice="Polly.Aditi" language="en-IN">{script}</Say></Response>'
        
        call = client.calls.create(
            to=to_number,
            from_=TWILIO_CALLER_ID,
            twiml=twiml_output
        )
        print(f"Call initiated: {call.sid}")
        results['call_sid'] = call.sid
    except Exception as e:
        print(f"Error initiating call: {e}")
        results['call_error'] = str(e)
        # Continue to SMS even if call fails? Yes.

    # 2. Send the SMS
    try:
        msg = client.messages.create(
            to=to_number,
            from_=TWILIO_CALLER_ID,
            body=message
        )
        print(f"SMS sent: {msg.sid}")
        results['sms_sid'] = msg.sid
    except Exception as e:
        print(f"Error sending SMS: {e}")
        results['sms_error'] = str(e)

    return results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        data = json.loads(sys.argv[1])
        # Support both 'message' (new) and fallback if something is missing
        script_text = data.get("script", "")
        message_text = data.get("message", "")
        number = data.get("number", "")
        
        if number:
            res = run_notification(script_text, message_text, number)
            print("FINAL RETURN VALUE:", res)
        else:
            print("Error: No number provided")
    else:
        print("Error: No arguments provided")