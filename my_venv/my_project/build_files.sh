#!/usr/bin/env bash
echo "--- Installing Vercel dependencies ---"
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo "--- Collecting static files for Vercel ---"
python3 manage.py collectstatic --no-input --clear

echo "--- Build successful ---"
