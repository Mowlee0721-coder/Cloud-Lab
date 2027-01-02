#!/bin/bash
set -euo pipefail

echo "Installing MySQL..."
sudo apt-get update -y
sudo apt-get install -y mysql-server

mysql --version

echo "MySQL setup completed."
