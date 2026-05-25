import json, time, random, math, ssl
from datetime import datetime
import paho.mqtt.client as mqtt

ENDPOINT   = "a3tvcb3j8fx0wf-ats.iot.us-east-1.amazonaws.com"
PORT       = 8883
THING_NAME = "capteur-incendie-node1"
TOPIC      = f"incendie/{THING_NAME}/data"
CERT_PATH  = "certs/device.pem.crt"
KEY_PATH   = "certs/device.private.key"
CA_PATH    = "certs/root-CA.crt"

client = mqtt.Client(client_id=THING_NAME)
client.tls_set(ca_certs=CA_PATH, certfile=CERT_PATH, keyfile=KEY_PATH,
               tls_version=ssl.PROTOCOL_TLSv1_2)

print("Connexion a AWS IoT Core...")
client.connect(ENDPOINT, PORT)
client.loop_start()
print("Connecte!")

class Sim:
    def __init__(self):
        self.t = 25.0
        self.tick = 0
        self.incident = False
        self.itimer = 0

    def update(self):
        if self.tick == 5 and not self.incident:
            self.incident = True
            self.itimer = 0
            print("*** INCIDENT DECLENCHE ***")
        if self.incident:
            self.itimer += 1
            if self.itimer > 100:
                self.incident = False
                self.t = 25.0
        self.tick += 1

    def data(self):
        self.update()
        if self.incident:
            self.t = min(self.t + random.uniform(1,3), 120)
        return {
            "node_id": THING_NAME,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "incident": self.incident,
            "capteurs": {
                "temperature": round(self.t + random.gauss(0,0.5), 2) if self.incident else round(25 + 2*math.sin(self.tick/60) + random.gauss(0,0.5), 2),
                "humidite":    round(random.uniform(10,30), 2) if self.incident else round(random.gauss(55,5), 2),
                "gaz":         round(random.uniform(400,900), 1) if self.incident else round(random.uniform(10,80), 1),
                "fumee":       round(random.uniform(0.5,0.95), 3) if self.incident else round(random.uniform(0.01,0.08), 3),
                "vibration":   round(random.uniform(5,12), 3) if self.incident else round(random.gauss(0.3,0.1), 3)
            }
        }

sim = Sim()
print("Simulation demarree (Ctrl+C pour arreter)...")
try:
    while True:
        d = sim.data()
        client.publish(TOPIC, json.dumps(d), qos=1)
        c = d["capteurs"]
        print(f"[{'INCIDENT' if d['incident'] else 'normal  '}] T={c['temperature']}C Gaz={c['gaz']}ppm Fumee={c['fumee']} Vib={c['vibration']}")
        time.sleep(2)
except KeyboardInterrupt:
    print("Arret...")
finally:
    client.loop_stop()
    client.disconnect()