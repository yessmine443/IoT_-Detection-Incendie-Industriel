import boto3, json, time, os
from datetime import datetime

dynamo = boto3.resource('dynamodb', region_name='us-east-1')
table  = dynamo.Table('iot_donnees')
THING  = "capteur-incendie-node1"

def afficher():
    os.system('clear')
    print("="*55)
    print("   SYSTEME IoT - DETECTION INCENDIE INDUSTRIEL")
    print(f"   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*55)

    try:
        r = table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key('node_id').eq(THING),
            ScanIndexForward=False, Limit=1
        )
        if not r['Items']:
            print("En attente de donnees...")
            return

        d = r['Items'][0]
        niveau = d.get('niveau','?')

        couleur = "\033[91m" if niveau=="CRITIQUE" else ("\033[93m" if niveau=="ALERTE" else "\033[92m")
        reset   = "\033[0m"

        print(f"\n  Noeud    : {d.get('node_id')}")
        print(f"  Horodatage: {d.get('timestamp','')[:19]}")
        print(f"  Statut   : {couleur}{niveau}{reset}")
        print("\n  --- Valeurs capteurs ---")

        t   = float(d.get('temperature',0))
        g   = float(d.get('gaz',0))
        f   = float(d.get('fumee',0))
        v   = float(d.get('vibration',0))
        h   = float(d.get('humidite',0))

        def barre(val, maxi, seuil):
            pct  = min(int(val/maxi*30), 30)
            col  = "\033[91m" if val>seuil else "\033[92m"
            return f"{col}{'|'*pct}{' '*(30-pct)}\033[0m"

        print(f"  Temperature : {t:6.2f} C    {barre(t,120,85)}  seuil:85C")
        print(f"  Humidite    : {h:6.2f} %    {barre(h,100,999)}")
        print(f"  Gaz         : {g:6.1f} ppm  {barre(g,1000,400)}  seuil:400ppm")
        print(f"  Fumee       : {f:6.3f}      {barre(f,1,0.5)}  seuil:0.5")
        print(f"  Vibration   : {v:6.3f} m/s2 {barre(v,15,5)}  seuil:5")

        alertes = json.loads(d.get('alertes','[]'))
        if alertes:
            print(f"\n  \033[91m*** ALERTES ***\033[0m")
            for a in alertes:
                print(f"  \033[91m! {a}\033[0m")
        else:
            print(f"\n  \033[92mAucune alerte active\033[0m")

        print("\n  --- Historique recent ---")
        r2 = table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key('node_id').eq(THING),
            ScanIndexForward=False, Limit=5
        )
        for item in r2['Items']:
            niv = item.get('niveau','?')
            col = "\033[91m" if niv=="CRITIQUE" else ("\033[93m" if niv=="ALERTE" else "\033[92m")
            print(f"  {item['timestamp'][11:19]}  T={item.get('temperature','?')}C  Gaz={item.get('gaz','?')}ppm  {col}{niv}\033[0m")

    except Exception as e:
        print(f"Erreur: {e}")

    print("\n" + "="*55)
    print("  Actualisation toutes les 3s  |  Ctrl+C pour quitter")
    print("="*55)

print("Demarrage du moniteur...")
try:
    while True:
        afficher()
        time.sleep(3)
except KeyboardInterrupt:
    print("\nMoniteur arrete.")