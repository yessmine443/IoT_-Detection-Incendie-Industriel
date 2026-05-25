import json, boto3
from datetime import datetime

dynamo = boto3.resource('dynamodb')
table  = dynamo.Table('iot__donnees')

SEUILS = {"temperature":85, "gaz":400, "fumee":0.5, "vibration":5.0}

def lambda_handler(event, context):
    node_id   = event.get("node_id", "inconnu")
    timestamp = event.get("timestamp", datetime.utcnow().isoformat()+"Z")
    capteurs  = event.get("capteurs", {})
    alertes   = []

    for param, seuil in SEUILS.items():
        val = capteurs.get(param, 0)
        if float(val) > seuil:
            alertes.append(f"ALERTE {param.upper()}: {val} > {seuil}")

    niveau = "CRITIQUE" if len(alertes) > 1 else ("ALERTE" if alertes else "NORMAL")

    table.put_item(Item={
        "node_id":   node_id,
        "timestamp": timestamp,
        "temperature": str(capteurs.get("temperature",0)),
        "humidite":    str(capteurs.get("humidite",0)),
        "gaz":         str(capteurs.get("gaz",0)),
        "fumee":       str(capteurs.get("fumee",0)),
        "vibration":   str(capteurs.get("vibration",0)),
        "niveau":      niveau,
        "alertes":     json.dumps(alertes)
    })

    print(f"[{niveau}] {node_id} | alertes: {alertes}")
    return {"statusCode": 200, "niveau": niveau}