from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import SchedularAgent

class AutoSenseAPI(BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*') # Allow local dashboard access
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers()

    def do_POST(self):
        if self.path == '/book':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            vehicle_id = data.get('vehicleId', 'UNKNOWN')
            slot_choice = data.get('slot', '')
            risk_level = data.get('risk', 'HIGH')
            
            print(f"API: Received booking request for {vehicle_id} on {slot_choice}")

            # Book the slot via SchedularAgent
            booked = SchedularAgent.book_slot_from_response(
                slot_choice,
                vehicle_id=vehicle_id,
                risk_level=risk_level,
                service_type="Predictive Repair (via Web)",
                vehicle_type="Car"
            )

            if booked:
                self._set_headers(200)
                self.wfile.write(json.dumps({"status": "success", "booked_slot": booked}).encode())
            else:
                self._set_headers(400)
                self.wfile.write(json.dumps({"status": "error", "message": "Slot full or invalid"}).encode())
        else:
            self._set_headers(404)

def run(server_class=HTTPServer, handler_class=AutoSenseAPI, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"AutoSense API Server running on port {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    run()
