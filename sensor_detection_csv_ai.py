import RPi.GPIO as GPIO
import time
import csv
import threading
import os
from datetime import datetime

myhost = os.uname()[1]
# Define Pins
SENSORS_PINS = {
    "Sensor_1": 23, "Sensor_2": 24, "Sensor_3": 25,
    "Sensor_4": 17, "Sensor_5": 27, "Sensor_6": 22
}
LED_PIN = 21

# --- Global Control ---
# Flag to signal activity to the main loop
sensor_activity = {} 

# --- Utility Functions ---

def write_time_to_csv(sensor_name):
    """Writes the detection event to the CSV file."""
    try:
        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        # NOTE: The file path should probably be generated *once* in sensors_check, not here.
        with open('_data.csv', 'a') as file:
            writer = csv.writer(file)
            writer.writerow([timestamp, myhost, sensor_name, "Detected"])
    except Exception as e:
        print(f"Error writing to CSV: {e}")

def led_flash():
    """Handles the physical LED flash sequence."""
    GPIO.setup(LED_PIN, GPIO.OUT)
    GPIO.output(LED_PIN, GPIO.HIGH)
    time.sleep(0.1) # Reduced flash time for faster confirmation
    GPIO.output(LED_PIN, GPIO.LOW)
    print("LED light flashed.")

# --- Sensor Monitoring Class (Thread) ---

class InductiveMonitor(threading.Thread):
    """Monitors a single GPIO pin for state changes."""
    def __init__(self, channel_pin, sensor_name):
        threading.Thread.__init__(self)
        self.channel = channel_pin
        self.sensor_name = sensor_name
        self._is_active = False
        self.daemon = True
        self.running = True
        
        GPIO.setup(self.channel, GPIO.IN)
        # Setting up the flag dictionary entry
        sensor_activity[sensor_name] = False 
        
    def run(self):
        # Polling loop remains here if interrupts aren't used
        while self.running:
            try:
                current = GPIO.input(self.channel)
                # Polling sleep ensures minimal CPU usage while waiting for change
                time.sleep(0.01) 
                
                if current == GPIO.LOW: # Assuming LOW is the 'pressed' state
                    # Detect transition from HIGH to LOW (Inductive press)
                    # (Requires careful tracking of previous state if you want to prevent chatter)
                    if not sensor_activity[self.sensor_name]:
                        sensor_activity[self.sensor_name] = True
                        # Once detected, wait for the main loop to consume the event flag
                        while sensor_activity[self.sensor_name]:
                            time.sleep(0.05) 
                
            except Exception:
                # Handle potential GPIO errors during runtime
                pass

    def stop(self):
        self.running = False
        
# --- Main Execution ---

def sensors_check():
    # 1. Initialize Monitors
    monitors = {}
    for name, pin in SENSORS_PINS.items():
        monitor = InductiveMonitor(pin, name)
        monitor.start()
        monitors[name] = monitor
        
    print("All sensors initialized and monitoring...")

    # 2. Main Event Loop (This runs fastest and waits for flags)
    while True:
        detected_sensor = None
        
        # Check which sensor thread has flagged activity
        for name, is_active in sensor_activity.items():
            if is_active:
                detected_sensor = name
                break
        
        if detected_sensor:
            # Action sequence when sensor is triggered
            print(f"\n--- Event Detected: {detected_sensor} ---")
            
            # Crucial: Reset the flag immediately AFTER reading it to wait for next trigger
            sensor_activity[detected_sensor] = False 
            
            # Perform actions
            write_time_to_csv(detected_sensor)
            led_flash()
            print(f"Confirmed detection for {detected_sensor}.")
            
        # Sleep the main thread. This is the biggest CPU saver!
        time.sleep(0.2) # Sleep for 200ms unless a sensor wakes it up/flag is set

try:
    sensors_check()

except KeyboardInterrupt:
    print("\nExiting program gracefully...")

finally:
    # Ensure all threads and GPIO are cleaned up
    for monitor in monitors.values():
        monitor.stop()
    # Give threads a moment to finish their current sleep cycle
    time.sleep(0.5) 
    GPIO.cleanup()
    print("GPIO cleanup complete.")

if __name__ == "__main__":
    # Start the process
    sensors_check()

