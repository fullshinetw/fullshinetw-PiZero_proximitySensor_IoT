#!/usr/bin/python3
# Author: Phillips Hsieh
# ver 2.0
# Add influxdb client for store sensor detection

import RPi.GPIO as GPIO
import time
import csv
import threading
import os
import influxdb_client

from datetime import datetime
from datetime import date
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

myhost = os.uname()[1]
token = "FRXQbLUDbFSHiCkXRL95XlQdV5M_AmW3Y69SWp3m0D_I4XOgKT9uT9RY7M7xr3-aewaCDjNwAXI0NBdgu0WyjA=="
org_name = "homeassistant"

influxdb_url = "http://192.168.1.215:8086/"
client = influxdb_client.InfluxDBClient(url=influxdb_url, token=token, org=org_name)
write_api = client.write_api(write_options=SYNCHRONOUS)

bucket_name = "iot_database"

s1_input_pin = 23
s2_input_pin = 24
s3_input_pin = 25
s4_input_pin = 17
s5_input_pin = 27
# s6_input_pin = 22
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

def callback_function(channel):
    print("Input changed!")


def write_time_to_csv(csv_file,s):
    now = datetime.now()
    hostname = os.uname()[1]
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    data = [timestamp, hostname, s, "Detected"]
    with open(csv_file, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(data)

def led_flash():
    led_pin = 21
    GPIO.setup(21, GPIO.OUT)
    GPIO.output(21,True)
    time.sleep(0.5)
    GPIO.output(21,False)
    print("LED light")

class Inductive(threading.Thread):
    """A Thread that monitors a GPIO Port"""
    def __init__(self, channel):
        threading.Thread.__init__(self)
        self._pressed = False
        self.channel = channel
        # set up pin as input
        GPIO.setup(self.channel, GPIO.IN)
        # terminate this thread when main program finishes
        self.daemon = True
         # start thread running
        self.start()
    def pressed(self):
        if self._pressed:
        # clear the pressed flag now we have detected it
            self._pressed = False
            return True
        else:
            return False
      
    def run(self):
        previous = None
        while 1:
        # read gpio channel
            current = GPIO.input(self.channel)
            time.sleep(0.1) # wait 100 ms
            # detect change from 1 to 0 (a inductive press)
            if current == False and previous == True:
                self._pressed = True
                # wait for flag to be cleared
                while self._pressed:
                    time.sleep(0.1) # wait 100 ms
            previous = current

def output_csv_file(myhost,sensor,file):
   today = date.today()
   output_data_file = str(today) + "_" + myhost + "_" + sensor  + file
   return output_data_file

def insert_influxdb_db(hostname, sensor_id):
  print("sensor_id:", sensor_id)
  try:
      point = ( 
          Point("iot")
          .tag("location", hostname) 
          .field("sensor", sensor_id)
          .time(time.time_ns(), WritePrecision.NS)
      ) 
      write_api.write(bucket=bucket_name, org=org_name, record=point)
      print("Point data written successfully!")
  
  except Exception as error:
      print(f"Error writing to InfluxDB: {error}")
  
  finally:
      client.close()


# define sensor function
def sensors_check():
    # GPIO.setup(gpio_pin, GPIO.IN)
    # GPIO.add_event_detect(gpio_pin, GPIO.BOTH, callback=callback_function, bouncetime=100)
    file = '_data.csv'
    Inductive1_state = Inductive(s1_input_pin)
    Inductive2_state = Inductive(s2_input_pin)
    Inductive3_state = Inductive(s3_input_pin)
    Inductive4_state = Inductive(s4_input_pin)
    Inductive5_state = Inductive(s5_input_pin)
    # Inductive6_state = Inductive(s6_input_pin)
    while True:
        if Inductive1_state.pressed():
            sensor="Sensor_1"
            sensor_id=1
            csv_file=output_csv_file(myhost,sensor,file) 
            write_time_to_csv(csv_file,sensor)
            led_flash()
            insert_influxdb_db(myhost, sensor_id) 
            print("Current state Inductive 1 On")
            del sensor_id
        elif Inductive2_state.pressed():
            sensor="Sensor_2"
            sensor_id=2
            csv_file=output_csv_file(myhost,sensor,file) 
            write_time_to_csv(csv_file,sensor)
            led_flash()
            insert_influxdb_db(myhost, sensor_id)
            print("Current state Inductive 2 On")
            del sensor_id
        elif Inductive3_state.pressed():
           sensor="Sensor_3"
           sensor_id=3
           csv_file=output_csv_file(myhost,sensor,file) 
           write_time_to_csv(csv_file,sensor)
           led_flash()
           insert_influxdb_db(myhost, sensor_id)
           print("Current state Inductive 3 On")
           del sensor_id
        elif Inductive4_state.pressed():
           sensor="Sensor_4"
           sensor_id=4
           csv_file=output_csv_file(myhost,sensor,file) 
           write_time_to_csv(csv_file,sensor)
           led_flash()
           insert_influxdb_db(myhost, sensor_id)
           print("Current state Inductive 4 On")
           del sensor_id
        elif Inductive5_state.pressed():
           sensor="Sensor_5"
           sensor_id=5
           csv_file=output_csv_file(myhost,sensor,file) 
           write_time_to_csv(csv_file,sensor)
           led_flash()
           insert_influxdb_db(myhost, sensor_id)
           print("Current state Inductive 5 On")
           del sensor_id
     #   elif Inductive6_state.pressed():
     #     sensor="Sensor_6"
     #     csv_file=output_csv_file(myhost,sensor,file) 
     #     write_time_to_csv(csv_file,sensor)
     #     led_flash()
     #     print("Current state Inductive 6 On")
 
try:
    sensors_check()

except KeyboardInterrupt:
    print("Exiting...")


except KeyboardInterrupt:
    print("Exiting...")

finally:
    GPIO.cleanup()
