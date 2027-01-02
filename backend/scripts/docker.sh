#!/bin/bash

set -euo pipefail

echo "Starting Docker environment setup..."

sudo apt-get update -y

sudo apt-get install -y docker.io

sudo systemctl enable docker
sudo systemctl start docker

docker --version

echo "Docker environment setup completed."
