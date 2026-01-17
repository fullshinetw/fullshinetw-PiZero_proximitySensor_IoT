#!/bin/bash
# call by /etc/rc.local
sleep 10
nohup /usr/local/bin/oledinfo.py &
pushd /home/user/csv_output
nohup /usr/local/bin/sensor_detection_csv.py &
