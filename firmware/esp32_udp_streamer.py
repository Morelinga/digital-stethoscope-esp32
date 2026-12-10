import network
import usocket as socket
from machine import ADC, Pin
import time

SSID = 'XXX'
PWRD = 'XXX'

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PWRD)

while not wlan.isconnected():
    pass

print('Conectado', wlan.ifconfig())
time.sleep(3)

adc = ADC(Pin(36))
adc.atten(ADC.ATTN_6DB)
p27 = Pin(27, Pin.IN, Pin.PULL_UP)

udp_s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_ip = '192.168.XXX.XXX'
server_prt = 80

dt_ms = 1

while p27.value():
    arr_adc = ""

    for t in range(100):
        valor_adc = adc.read()
        arr_adc += "," + str(valor_adc)
        time.sleep_ms(dt_ms)

    udp_s.sendto(arr_adc, (server_ip, server_prt))

udp_s.close()
