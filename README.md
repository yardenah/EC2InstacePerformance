## Overview

Fetch CPU usage metrics for an AWS EC2 instance and display them over time.

## Architecture

- Backend: FastAPI + boto3
- Frontend: HTML + JS + Chart.js

## How to run

1. cd server
2. pip install -r requirements.txt
3. uvicorn main:app 
4. open client/index.html

## Assumptions

- AWS credentials are configured locally
- Uses private IP address
