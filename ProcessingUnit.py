import configparser
import os
import socket

import paho.mqtt.client as mqtt

import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS
import json
import sys

#print(data)

#Precisamos do ip dos outros raspberrys
MQTT_SERVER = "10.6.1.4" #specify the broker address, it can be IP of raspberry pi or simply localhost
MQTT_PATHLUM = "11_luminosity"
MQTT_PATHTEMP = "11_temperature"
MQTT_PATHPRESS = "11_pressure"
MQTT_PATHHUM1 = "sensor_data_hum_1"
MQTT_PATHHUM2 = "sensor_data_hum_2"
MQTT_PATHENERGY = "sensor_data_energy"


#this is the name of topic, like temp
#srsa
token = os.getenv("INFLUXDB_TOKEN")   # CHANGE TO YOUR INFLUXDB CLOUD TOKEN
org = os.getenv("INFLUXDB_ORG", "FCTUC")		# CHANGE TO YOUR INFLUXDB CLOUD ORGANIZATION
url = os.getenv("INFLUXDB_URL", "https://us-east-1-1.aws.cloud2.influxdata.com")			# CHANGE CHANGE TO YOUR INFLUXDB CLOUD HOST URL
bucket = os.getenv("INFLUXDB_BUCKET", "trabalho")		# CHANGE TO YOUR INFLUXDB CLOUD BUCKET

write_client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)

# Synchronous writes block the application while data is sent to InfluxDB
write_api = write_client.write_api(write_options=SYNCHRONOUS)

read_client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)

query_api = read_client.query_api()

config = configparser.ConfigParser()
config.sections()
config.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "healthy_intervals.ini"))


ServerSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sens_ativ_temp = "cancel"
sens_ativ_press = "cancel"
sens_ativ_lum = "cancel"
sens_ativ_hum1 = "cancel"
sens_ativ_hum2 = "cancel"

# The callback for when the client receives a CONNACK response from the server.
def on_connect(client, userdata, flags, rc):
    print("Connected with result code "+str(rc))
 
    # Subscribing in on_connect() means that if we lose the connection and
    # reconnect then subscriptions will be renewed.
    client.subscribe(MQTT_PATHLUM)
    client.subscribe(MQTT_PATHTEMP)
    client.subscribe(MQTT_PATHPRESS)
    client.subscribe(MQTT_PATHHUM1)
    client.subscribe(MQTT_PATHHUM2)
    client.subscribe(MQTT_PATHENERGY)
 
# The callback for when a PUBLISH message is received from the server.
def query_data(query_requested):
  results = 0
  # The query client sends the Flux query to InfluxDB and returns a Flux object with a table structure.
  result = query_api.query(org=org, query=query_requested)
  for table in result:
    for record in table.records:
        results = record.get_value()
  return results

def on_message(client, userdata, msg, read_client=None):

    global sens_ativ_temp
    global sens_ativ_press
    global sens_ativ_lum
    global sens_ativ_hum1
    global sens_ativ_hum2

    try:
        host, port = "127.0.0.1", 2501
        ServerSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        #ServerSocket.bind((host, port))

    except socket.error as e:
        print(str(e))
        sys.exit(1)
    if msg.topic == "11_luminosity":
        lum = msg.payload.decode("utf-8")
        lum = float(lum)
        p = influxdb_client.Point("Photoresistor").tag("device", "Photoresistor").field("luminosity",lum)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic+" "+str(msg.payload))
        if lum > float(config['Luminosity']['Max']) or lum < float(config['Luminosity']['Min']):
            sens_ativ_lum = "nocancel"
            data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_lum
            data = data.encode('utf-8')
            ServerSocket.sendto(data, (host, port))
        else:
            if sens_ativ_lum == "cancel":
                pass
            else:
                sens_ativ_lum = "cancel"
                data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_lum
                data = data.encode('utf-8')
                ServerSocket.sendto(data, (host, port))
    elif msg.topic == "11_temperature":
        temp = msg.payload.decode("utf-8")
        temp = float(temp)
        p = influxdb_client.Point("Barometer").tag("device", "Barometer").field("Temperature",temp)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic+" "+str(msg.payload))

        read_client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)

        query_api = read_client.query_api()

        media = query_data(query1)
        p = influxdb_client.Point("Average").field("Average", media)
        print("Celsius Average:",media)
        print("Fahrenheit Average:", (float(media)*1.8)+32)
        write_api.write(bucket=bucket, org=org, record=p)

        if temp > float(config['Temperature']['Max']) or temp < float(config['Temperature']['Min']):
            sens_ativ_temp = "nocancel"
            data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_temp
            data = data.encode('utf-8')
            ServerSocket.sendto(data, (host, port))
        else:
            if sens_ativ_temp == "cancel":
                pass
            else:
                sens_ativ_temp = "cancel"
                data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_temp
                data = data.encode('utf-8')
                ServerSocket.sendto(data, (host, port))
    elif msg.topic == "11_pressure":
        press = msg.payload.decode("utf-8")
        press = float(press)
        p = influxdb_client.Point("Barometer").tag("device", "Barometer").field("pressure",press)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic+" "+str(msg.payload))
        if press > float(config['Pressure']['Max']) or press < float(config['Pressure']['Min']):
            sens_ativ_press = "nocancel"
            data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_press
            data = data.encode('utf-8')
            ServerSocket.sendto(data, (host, port))
        else:
            if sens_ativ_press == "cancel":
                pass
            else:
                sens_ativ_press = "cancel"
                data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_press
                data = data.encode('utf-8')
                ServerSocket.sendto(data, (host, port))
    elif msg.topic == "sensor_data_hum_1":
        hum1 = msg.payload.decode("utf-8")
        hum1 = float(hum1)
        p = influxdb_client.Point("Sintetic").tag("device", "Sintetic").field("Humidade1",hum1)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic+" "+str(msg.payload))
        if hum1 > float(config['Humidity1']['Max']) or hum1 < float(config['Humidity1']['Min']):
            sens_ativ_hum1 = "nocancel"
            data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_hum1
            data = data.encode('utf-8')
            ServerSocket.sendto(data,(host,port))
        else:
            if sens_ativ_hum1 == "cancel":
                pass
            else:
                sens_ativ_hum1 = "cancel"
                data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_hum1
                data = data.encode('utf-8')
                ServerSocket.sendto(data,(host,port))


    elif msg.topic == "sensor_data_hum_2":
        hum2 = msg.payload.decode("utf-8")
        hum2 = float(hum2)
        p = influxdb_client.Point("Sintetic").tag("device", "Sintetic").field("Humidade2",hum2)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic+" "+str(msg.payload))
        if hum2 > float(config['Humidity2']['Max']) or hum2 < float(config['Humidity2']['Min']):
            sens_ativ_hum2 = "nocancel"
            data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_hum2
            data = data.encode('utf-8')
            ServerSocket.sendto(data,(host,port))
        else:
            if sens_ativ_hum2 == "cancel":
                pass
            else:
                sens_ativ_hum2 = "cancel"
                data = msg.topic + " " + msg.payload.decode('utf-8') + " " + sens_ativ_hum2
                data = data.encode('utf-8')
                ServerSocket.sendto(data,(host,port))
    elif msg.topic == "sensor_data_energy":
        ener = msg.payload.decode("utf-8")
        p = influxdb_client.Point("Sintetic").tag("device", "Sintetic").field("Energia",ener)  # CHANGE TO YOUR MEASUREMENT NAME
        write_api.write(bucket=bucket, org=org, record=p)
        print(msg.topic + " " + str(msg.payload))
        ener = json.loads(msg.payload.decode('utf-8'))
        peak = ener['peak']
        offpeak= ener['off_peak']
        p = influxdb_client.Point("Sintetic").tag("device","Sintetic").field("Peak",(peak*0.2)/1000)
        write_api.write(bucket=bucket, org=org, record=p)
        p = influxdb_client.Point("Sintetic").tag("device","Sintetic").field("Off_Peak",(offpeak*0.1)/1000)
        write_api.write(bucket=bucket, org=org, record=p)
    #print(msg.topic+" "+str(msg.payload))
    # more callbacks, etc

query1 = 'from(bucket: "trabalho")\
  |> range(start: -30s)\
  |> filter(fn: (r) => (r._measurement == "Barometer") and (r._field == "Temperature"))\
  |> mean()'


client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(MQTT_SERVER)
client.loop_forever()# use this line if you don't want to write any further code. It blocks the code forever to check for data
#client.loop_start() #use this line if you want to write any more code here