#!/bin/bash
set -euo pipefail

echo "Installing C compiler..."

sudo apt-get update -y
sudo apt-get install -y gcc make

gcc --version

echo "C environment ready."
