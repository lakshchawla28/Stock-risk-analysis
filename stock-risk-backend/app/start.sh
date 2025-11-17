#!/bin/bash

# Start script for Stock Risk Analysis Platform

echo "=========================================="
echo "Stock Risk Analysis Platform"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠ Warning: .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "Please edit .env with your database credentials before running."
    exit 1
fi

# Run setup if first time
if [ "$1" == "--setup" ]; then
    echo "Running database setup..."
    python setup.py
    exit 0
fi

# Start the application
echo ""
echo "Starting application..."
echo "API will be available at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m app.main