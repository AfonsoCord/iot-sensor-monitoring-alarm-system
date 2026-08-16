import sys
import socket
import time

host, port = "127.0.0.1",2501

ServerSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

try:
    ServerSocket.bind((host, port))
except socket.error as e:
    print(str(e))
    sys.exit(1)

print(f'UDP server is listening in address {host} and port {port} ...')

start_times = {"11_temperature":0,"11_pressure":0,"11_luminosity":0,"sensor_data_hum_1":0,"sensor_data_hum_2":0}
times = start_times = {"11_temperature":0,"11_pressure":0,"11_luminosity":0,"sensor_data_hum_1":0,"sensor_data_hum_2":0}

try:
    while True:
        data,addr = ServerSocket.recvfrom(1024)
        topic,payload,cancel = data.decode('utf-8').split(" ")
        if cancel == "cancel":
            start_times[topic] = 0
            print(time.strftime("%d/%m/%y %H:%M:%S") + " " + topic + " - Rasp09 - Value: " + payload + " (ALARM CANCELLED)")
        elif start_times[topic] == 0:
            start_times[topic] = time.localtime()
            times[topic] = time.time()
            print(time.strftime("%d/%m/%y %H:%M:%S") + " " + topic + " - Rasp09 - Value: " + payload + " (NEW ALARM)")
        elif times[topic] + 20 <= time.time():
            times[topic] = time.time()
            print(time.strftime("%d/%m/%y %H:%M:%S") + " " + topic + " - Rasp09 - Value: " + payload + " started " + time.strftime("%d/%m/%y %H:%M:%S"))
        pass
except KeyboardInterrupt:
    print("\nCaught keyboard interrupt, exiting")
finally:
    ServerSocket.close()
