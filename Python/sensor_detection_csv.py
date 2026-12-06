#!/usr/bin/python3
# Author: Phillips Hsieh (Optimized by AI Agent)
# ver 2.1 - Interrupt Driven Mode
# Monitors sensor inputs using GPIO interrupts for high responsiveness.

import RPi.GPIO as GPIO
import time
import csv
import os
from datetime import datetime

# Sensor Pins (BCM numbering)
s1_input_pin = 23
s2_input_pin = 24
s3_input_pin = 25
s4_input_pin = 17
s5_input_pin = 27

# LED Pin (Output)
led_pin = 21

def output_csv_file(hostname, sensor_name, file):
    """Generates the unique path for today's log file."""
    today = datetime.now().strftime("%Y-%m-%d")
    return f"{today}_{hostname}_{sensor_name}{file}"

# --- Action Functions ---
def led_flash():
    """Flashing the LED to confirm detection."""
    GPIO.setup(led_pin, GPIO.OUT)
    GPIO.output(led_pin, True)
    time.sleep(0.1) # Short pulse for confirmation
    GPIO.output(led_pin, False)

def callback_function(channel):
    """
    Interrupt service routine (ISR). This function runs immediately upon a GPIO edge detection.
    It must be fast and only handle the immediate action.
    """
    # Map channel pin to sensor details for logging/action
    channel_map = {s1_input_pin: "Sensor_1", s2_input_pin: "Sensor_2", s3_input_pin: "Sensor_3", s4_input_pin: "Sensor_4", s5_input_pin: "Sensor_5"}
    sensor_name = channel_map.get(channel)

    if not sensor_name:
        return 

    # Read current state to confirm the transition (assuming FALLING edge means press)
    current_state = GPIO.input(channel)
    
    # Since we are using FALLING edge detection, the interrupt fires when the press happens.
    # We perform all necessary actions here:
    try:
        now = datetime.now()
        hostname = os.uname()[1]
        
        # 1. Log to CSV (Append mode)
        csv_file = output_csv_file(hostname, sensor_name, "_data.csv")
        with open(csv_file, 'a', newline='') as file:
            writer = csv.writer(file)
            # Write timestamp, hostname, sensor name, and status
            writer.writerow([now.strftime("%Y-%m-%d %H:%M:%S"), hostname, sensor_name, "Detected"])

        # 2. Flash LED
        led_flash()

    except Exception as e:
        print(f"Error during interrupt handling for {sensor_name}: {e}")


# --- Main Execution Block ---
try:
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    # Setup all sensor pins as inputs and attach interrupts
    GPIO.setup(s1_input_pin, GPIO.IN)
    GPIO.setup(s2_input_pin, GPIO.IN)
    GPIO.setup(s3_input_pin, GPIO.IN)
    GPIO.setup(s4_input_pin, GPIO.IN)
    GPIO.setup(s5_input_pin, GPIO.IN)

    # Attach interrupt detection on FALLING edge (press detected)
    GPIO.add_event_detect(s1_input_pin, GPIO.FALLING, callback=callback_function, bouncetime=100)
    GPIO.add_event_detect(s2_input_pin, GPIO.FALLING, callback=callback_function, bouncetime=100)
    GPIO.add_event_detect(s3_input_pin, GPIO.FALLING, callback=callback_function, bouncetime=100)
    GPIO.add_event_detect(s4_input_pin, GPIO.FALLING, callback=callback_function, bouncetime=100)
    GPIO.add_event_detect(s5_input_pin, GPIO.FALLING, callback=callback_function, bouncetime=100)

    print("System armed. Waiting for sensor interrupts...")
    # Main loop sleeps indefinitely, allowing the OS/hardware to handle interrupts efficiently.
    while True:
        time.sleep(1) 

except KeyboardInterrupt:
    print("\nExiting gracefully via user interrupt.")

finally:
    # Cleanup GPIO settings upon exit
    GPIO.cleanup()
    print("GPIO cleaned up.")
