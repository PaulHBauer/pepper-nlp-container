#!/bin/bash

python3 --version

pip install -r requirements.txt
pip install pymysql

python3 -m uvicorn app.main:app