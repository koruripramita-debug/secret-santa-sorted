# 🎁 Secret Santa, Sorted – AWS Lambda

A Python-based Secret Santa assignment engine developed using AWS Lambda and AWS SAM CLI.

## ✨ Features

- Generates randomized Secret Santa assignments.
- Requires at least 3 participants.
- Prevents participants from drawing themselves.
- Validates empty and duplicate names.
- Returns JSON responses.
- Handles invalid participant input.

## 🛠️ Technologies

- Python 3.12
- AWS Lambda
- AWS SAM CLI
- Docker

## 📁 Project Structure

```text
secret-santa-aws-lambda/
├── hello_world/
│   └── app.py
├── events/
│   └── secret-santa-event.json
├── template.yaml
├── samconfig.toml
└── README.md
```

## 🚀 Run Locally

Build the project:

```bash
sam build --no-cached
```

Run the Lambda function locally:

```bash
sam local invoke HelloWorldFunction --event events/secret-santa-event.json
```

## 🧪 Testing

Tested with:
- Five participants: successful assignment generation (HTTP 200).
- Two participants: validation error (HTTP 400).

## 📌 Deployment Status

The Lambda function has been built and tested locally using AWS SAM CLI and Docker. It has not been deployed to AWS Cloud.

## 👩‍💻 Project Purpose

This project demonstrates how AWS Lambda can be used to implement the assignment logic for a digital Secret Santa gift exchange.
