#---------------------------------------------------------
#
#		This is a program for Barometer Pressure Sensor
#	Module. It could measure the pressure and temperature.
#
#		This program depend on BMP085.py writted by 
#	Adafruit. 
#
#	   Barometer Module			   Pi
#			VCC ----------------- 3.3V
#			GND ------------------ GND
#			SCL ----------------- SCL1
#			SDA ----------------- SDA1
#
#---------------------------------------------------------
#!/usr/bin/env python3

import os

import BMP085
import PCF8591 as ADC
import time

import paho.mqtt.publish as publish
import paho.mqtt as mqtt


ADC_VALUE = 0.0048828125

MQTT_SERVER = "10.6.1.4"
MQTT_PATHLUM = "11_luminosity"
MQTT_PATHTEMP = "11_temperature"
MQTT_PATHPRESS = "11_pressure"
MQTT_AUTH = {"username": os.getenv("MQTT_USERNAME"), "password": os.getenv("MQTT_PASSWORD")}


def setup():
	ADC.setup(0x48)
	print ('\n Barometer begins...')
	print('\n Photoresistor begins...')
def loop(MQTT_SERVER,MQTT_PATHLUM,MQTT_PATHTEMP,MQTT_PATHPRESS):
	while True:
		sensor = BMP085.BMP085()

		inlux = (250.0 / (ADC_VALUE * ADC.read(1))) - 50
		temp = sensor.read_temperature()	# Read temperature to veriable temp
		pressure = sensor.read_pressure()	# Read pressure to veriable pressure

		publish.single(MQTT_PATHLUM, payload=inlux, qos=0, retain=False,
					   hostname=MQTT_SERVER, port=1883, client_id="", keepalive=60,
					   will=None, auth=MQTT_AUTH, tls=None,
					   transport="tcp")

		publish.single(MQTT_PATHTEMP, payload= temp, qos=0, retain=False,
					   hostname=MQTT_SERVER, port=1883, client_id="", keepalive=60,
					   will=None, auth=MQTT_AUTH, tls=None,
					   transport="tcp")

		publish.single(MQTT_PATHPRESS, payload=pressure, qos=0, retain=False,
					   hostname=MQTT_SERVER, port=1883, client_id="", keepalive=60,
					   will=None, auth=MQTT_AUTH, tls=None,
					   transport="tcp")

		time.sleep(3)

def destroy():
	pass

if __name__ == '__main__':		# Program start from here
	setup()
	try:
		loop(MQTT_SERVER,MQTT_PATHLUM,MQTT_PATHTEMP,MQTT_PATHPRESS)
	except KeyboardInterrupt:
		destroy()