#!/bin/bash
set -euo pipefail

echo "Installing Node.js..."
sudo apt-get update -y
sudo apt-get install -y nodejs npm

node --version
npm --version

echo "Node.js setup completed."
