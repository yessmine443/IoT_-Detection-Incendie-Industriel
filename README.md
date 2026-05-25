# 🔥 IoT Industrial Fire Detection System

An IoT-based industrial fire detection and monitoring system using **AWS IoT Core**, **AWS Lambda**, **DynamoDB**, MQTT/TLS communication, and a real-time monitoring dashboard.

The project simulates industrial sensors that continuously send environmental data to AWS Cloud services for real-time analysis and fire alert detection.

---

# 📁 Project Architecture

```bash
iot-incendie/
├── .env
├── certs/
│   ├── root-CA.crt
│   ├── device.pem.crt
│   └── device.private.key
├── simulateur.py
├── lambda_function.py
├── moniteur.py
├── dashboard.py
├── dashboard_iot.html
└── setup_aws.py
```

---

# 🚀 Features

- Real-time IoT sensor simulation
- MQTT secure communication with TLS
- AWS IoT Core integration
- AWS Lambda automatic alert processing
- DynamoDB data storage
- Terminal monitoring system
- Web dashboard visualization
- Industrial fire detection logic

---

# 🛠 Technologies Used

- Python
- AWS IoT Core
- AWS Lambda
- AWS DynamoDB
- MQTT / TLS
- Boto3
- Paho MQTT
- HTML / JavaScript

---

# ⚙️ Installation

## 1️⃣ Install Python Dependencies

```bash
pip install awsiotsdk boto3 paho-mqtt python-dotenv matplotlib
```

---

## 2️⃣ Create Project Structure

```bash
mkdir -p iot-incendie/certs
cd iot-incendie
```

---

# ☁️ AWS IoT Core Configuration

## 1️⃣ Get AWS IoT Endpoint

```bash
aws iot describe-endpoint \
--endpoint-type iot:Data-ATS \
--query endpointAddress \
--output text
```

---

## 2️⃣ Create IoT Thing

```bash
aws iot create-thing \
--thing-name capteur-incendie-node1
```

---

## 3️⃣ Generate Certificates

```bash
aws iot create-keys-and-certificate \
--set-as-active \
--certificate-pem-outfile certs/device.pem.crt \
--public-key-outfile certs/device.public.key \
--private-key-outfile certs/device.private.key
```

---

## 4️⃣ Download Amazon Root CA

```bash
curl -o certs/root-CA.crt \
https://www.amazontrust.com/repository/AmazonRootCA1.pem
```

---

## 5️⃣ Create IoT Policy

```bash
aws iot create-policy \
--policy-name politique-incendie \
--policy-document '{
"Version":"2012-10-17",
"Statement":[
{
"Effect":"Allow",
"Action":[
"iot:Connect",
"iot:Publish",
"iot:Subscribe",
"iot:Receive"
],
"Resource":"*"
}
]}'
```

---

## 6️⃣ Attach Policy to Certificate

```bash
aws iot attach-policy \
--policy-name politique-incendie \
--target YOUR_CERTIFICATE_ARN
```

---

## 7️⃣ Attach Certificate to Thing

```bash
aws iot attach-thing-principal \
--thing-name capteur-incendie-node1 \
--principal YOUR_CERTIFICATE_ARN
```

---

# 🔐 Environment Variables

Create a `.env` file:

```env
AWS_ENDPOINT=your-endpoint.iot.us-east-1.amazonaws.com
AWS_REGION=us-east-1
THING_NAME=capteur-incendie-node1
CERT_PATH=certs/device.pem.crt
KEY_PATH=certs/device.private.key
CA_PATH=certs/root-CA.crt
```

---

# 📡 Sensor Simulator

The `simulateur.py` script simulates industrial sensors and publishes data securely to AWS IoT Core using MQTT/TLS.

Run the simulator:

```bash
python3 simulateur.py
```

---

# ⚡ AWS Lambda Integration

## 1️⃣ Create DynamoDB Table

```bash
aws dynamodb create-table \
--table-name iot_donnees \
--attribute-definitions \
AttributeName=node_id,AttributeType=S \
AttributeName=timestamp,AttributeType=S \
--key-schema \
AttributeName=node_id,KeyType=HASH \
AttributeName=timestamp,KeyType=RANGE \
--billing-mode PAY_PER_REQUEST \
--region us-east-1
```

---

## 2️⃣ Deploy Lambda Function

```bash
zip lambda.zip lambda_function.py
```

```bash
aws lambda create-function \
--function-name lambda-alerte-incendie \
--runtime python3.12 \
--role arn:aws:iam::YOUR_ACCOUNT_ID:role/LabRole \
--handler lambda_function.lambda_handler \
--zip-file fileb://lambda.zip \
--region us-east-1
```

---

# 📜 IoT Core Rule

## Create Topic Rule

```bash
aws iot create-topic-rule \
--rule-name regle_alertes_incendie \
--topic-rule-payload '{
"sql":"SELECT * FROM \"incendie/+/data\"",
"actions":[
{
"lambda":{
"functionArn":"arn:aws:lambda:us-east-1:YOUR_ACCOUNT_ID:function:lambda-alerte-incendie"
}
}],
"ruleDisabled":false
}'
```

---

## Allow IoT Core to Invoke Lambda

```bash
aws lambda add-permission \
--function-name lambda-alerte-incendie \
--statement-id iot-invoke \
--action lambda:InvokeFunction \
--principal iot.amazonaws.com \
--region us-east-1
```

---

# 🖥 Real-Time Monitoring

Run the terminal monitoring system:

```bash
python3 moniteur.py
```

---

# 🌐 Web Dashboard

## Launch Dashboard

```bash
python3 -m http.server 8080
```

Open in browser:

```text
http://localhost:8080/dashboard_iot.html
```

---

# 🔑 AWS Credentials

At dashboard startup, provide:

| Field | Description |
|---|---|
| Access Key ID | AWS Access Key |
| Secret Access Key | AWS Secret Key |
| AWS Region | Deployment Region |

---

# ▶️ Run the Complete Project

## Terminal 1 — Sensor Simulator

```bash
python3 simulateur.py
```

---

## Terminal 2 — Real-Time Monitor

```bash
python3 moniteur.py
```

---

## Terminal 3 — Web Dashboard

```bash
python3 -m http.server 8080
```

Then open:

```text
http://localhost:8080/dashboard_iot.html
```

---

# 📊 System Workflow

1. Sensors generate environmental data
2. MQTT publishes data to AWS IoT Core
3. AWS IoT Rule triggers Lambda
4. Lambda analyzes data and stores it in DynamoDB
5. Dashboard and monitor display alerts in real time

---

# 🔥 Example Fire Detection Parameters

- High temperature
- Smoke concentration
- Gas detection
- Humidity anomalies
- Flame sensor activation

---

# 📌 Future Improvements

- SMS / Email notifications
- Mobile application
- AI-based fire prediction
- Multi-node sensor network
- Historical analytics dashboard

