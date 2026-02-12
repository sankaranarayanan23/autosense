import os
from twilio.rest import Client
import config

# =========================================================
# CONFIGURATION
# =========================================================
TWILIO_ACCOUNT_SID = config.TWILIO_ACCOUNT_SID
TWILIO_AUTH_TOKEN = config.TWILIO_AUTH_TOKEN
TWILIO_PHONE_NUMBER = config.TWILIO_PHONE_NUMBER
MOCK_MODE = config.MOCK_MODE

class TwilioAgent:
    def __init__(self):
        self.mock_mode = MOCK_MODE
        self.client = None
        if not self.mock_mode:
            try:
                self.client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            except Exception as e:
                print(f"Error initializing Twilio Client: {e}")
                self.mock_mode = True # Fallback

    def _format_number(self, number):
        """Ensures the phone number is in E.164 format and handles float issues."""
        num_str = str(number).strip()
        
        # Remove trailing .0 if stored as float in pandas
        if num_str.endswith(".0"):
            num_str = num_str[:-2]
            
        # Ensure it starts with +
        if not num_str.startswith("+"):
            num_str = "+" + num_str
            
        return num_str

    def send_sms(self, to_number, message):
        """Sends an SMS using Twilio."""
        to_number = self._format_number(to_number)
        
        if self.mock_mode:
            print(f"\n[MOCK SMS] To: {to_number}")
            print(f"[MOCK SMS] Message: {message}")
            return True
        
        try:
            msg = self.client.messages.create(
                body=message,
                from_=TWILIO_PHONE_NUMBER,
                to=to_number
            )
            print(f"SMS sent successfully to {to_number}")
            return True
        except Exception as e:
            print(f"Failed to send SMS to {to_number}: {e}")
            # Consider falling back to mock here if it's a critical failure? 
            # For now, just log and return false as per original design.
            return False

    def make_call(self, to_number, twiml_message):
        """Makes a one-way call using Twilio."""
        to_number = self._format_number(to_number)
        
        if self.mock_mode:
            print(f"\n[MOCK CALL] To: {to_number}")
            print(f"[MOCK CALL] Saying: {twiml_message}")
            return True

        try:
            call = self.client.calls.create(
                twiml=f'<Response><Say>{twiml_message}</Say></Response>',
                from_=TWILIO_PHONE_NUMBER,
                to=to_number
            )
            print(f"Call initiated successfully to {to_number}")
            return True
        except Exception as e:
            print(f"Failed to initiate call to {to_number}: {e}")
            return False

    def get_last_message_from(self, from_number):
        """
        Fetches the last message sent FROM a specific number TO our Twilio number.
        Returns: (body, date_sent) or (None, None)
        """
        from_number = self._format_number(from_number)
        
        if self.mock_mode:
            # In mock mode, we can't really "receive" unless we simulate it via input
            # For now, return None to avoid infinite loops in listeners
            return None, None

        try:
            print(f"DEBUG: Checking messages from {from_number} to {TWILIO_PHONE_NUMBER}")
            messages = self.client.messages.list(
                from_=from_number,
                to=TWILIO_PHONE_NUMBER,
                limit=1
            )
            
            if messages:
                last_msg = messages[0]
                print(f"DEBUG: Found message: '{last_msg.body}' at {last_msg.date_sent}")
                return last_msg.body, last_msg.date_sent
            else:
                print("DEBUG: No messages found.")
                return None, None
                
        except Exception as e:
            print(f"Error fetching messages: {e}")
            return None, None


def send_slot_options(name, phone_number, slots):
    """Formats and sends slot options to the user."""
    agent = TwilioAgent()
    
    slot_text = "\n".join([f"- {s}" for s in slots])
    message = (
        f"Hi {name}, our diagnostic system detected a potential issue with your engine. "
        f"Please choose a service slot:\n{slot_text}\n"
        "Reply with the slot you prefer."
    )
    
    return agent.send_sms(phone_number, message)

def notify_via_call(name, phone_number):
    """Notifies the user via a phone call."""
    # Limit message length for calls to avoid lengthy reads
    twiml_message = (
        f"Hello {name}, this is an automated alert from AutoSense. "
        "Your vehicle telemetry indicates the engine needs urgent attention. "
        "We have sent an SMS with available service slots. Please check your messages."
    )
    
    agent = TwilioAgent()
    return agent.make_call(phone_number, twiml_message)

def get_latest_reply(phone_number):
    """Wrapper to get the latest reply from a user."""
    agent = TwilioAgent()
    return agent.get_last_message_from(phone_number)

if __name__ == "__main__":
    # Test block
    test_slots = ["Feb 10 10 AM", "Feb 11 02 PM"]
    print("Testing CustomerEngagement Agent...")
    print(f"Mock Mode: {MOCK_MODE}")
    send_slot_options("Sankar", "+919445735797", test_slots)
    notify_via_call("Sankar", "+919445735797")
