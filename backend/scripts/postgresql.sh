#!/bin/bash
set -euo pipefail

echo "Installing PostgreSQL..."

sudo apt-get update -y
sudo apt-get install -y postgresql postgresql-client

psql --version

echo "PostgreSQL environment ready."
