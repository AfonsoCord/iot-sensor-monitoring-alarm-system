# Project: IoT Sensor Monitoring and Alarm System

A Raspberry Pi based sensor monitoring system. Temperature, pressure, luminosity, humidity, and energy readings are published over MQTT, stored as time series in InfluxDB, and checked against configurable healthy ranges to trigger and clear alarms over UDP.

## Workflow
1. `RaspberryPiFile.py` runs on a Raspberry Pi with a barometer and photoresistor attached, reading temperature, pressure, and luminosity and publishing each to its own MQTT topic.
2. `ProcessingUnit.py` subscribes to all sensor topics over MQTT, writes every reading to InfluxDB, and compares each value against the healthy range defined in `healthy_intervals.ini`.
3. When a reading falls outside its healthy range, `ProcessingUnit.py` sends a UDP alarm message; when it returns to a healthy range, it sends a cancel message.
4. `Surveillance.py` listens on UDP for those alarm and cancel messages and logs new alarms and their status over time.

## Technologies
Python, MQTT (paho-mqtt), InfluxDB, UDP sockets, Raspberry Pi (BMP085 barometer, PCF8591 ADC with a photoresistor).

## Contents
* `RaspberryPiFile.py` Raspberry Pi sensor reader and MQTT publisher
* `ProcessingUnit.py` MQTT subscriber that writes to InfluxDB and evaluates alarm conditions
* `Surveillance.py` UDP listener that logs alarm and cancel events
* `healthy_intervals.ini` configurable min/max healthy ranges per sensor

## Setup
The following environment variables are required, not committed:
* `INFLUXDB_TOKEN` InfluxDB Cloud API token
* `MQTT_USERNAME`, `MQTT_PASSWORD` MQTT broker credentials

Optional, with defaults matching the original setup:
* `INFLUXDB_ORG` (default `FCTUC`)
* `INFLUXDB_URL` (default `https://us-east-1-1.aws.cloud2.influxdata.com`)
* `INFLUXDB_BUCKET` (default `trabalho`)
