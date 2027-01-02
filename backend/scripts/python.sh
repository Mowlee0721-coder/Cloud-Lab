#!/bin/bash

set -euo pipefail

echo "Starting Python environment setup..."

sudo apt-get update -y

sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    build-essential

python3 --version
python3 -m pip --version

echo "Python environment setup completed."
