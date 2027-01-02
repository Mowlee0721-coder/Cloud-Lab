#!/bin/bash
set -euo pipefail

echo "Starting Java environment setup..."

sudo apt-get update -y

sudo apt-get install -y openjdk-21-jdk

java -version
javac -version

echo "Java environment setup completed."
