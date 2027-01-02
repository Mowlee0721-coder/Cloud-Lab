#!/bin/bash
set -euo pipefail

echo "Installing Go..."

sudo apt-get update -y
sudo apt-get install -y golang-go

go version

echo "Go environment ready."
