#!/bin/bash
set -euo pipefail

echo "Installing Linux utilities..."
sudo apt-get update -y

sudo apt-get install -y \
    curl wget git vim nano htop \
    unzip zip tree jq

echo "Linux setup completed."
