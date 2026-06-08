#!/bin/bash
# Script to start the Investment Advisor API server

cd "$(dirname "$0")"
source venv/bin/activate
uvicorn backend.app.main:app --host 0.0.0.0 --port 8001 --reload

