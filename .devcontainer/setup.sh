#!/usr/bin/env bash
# Menyiapkan lingkungan lab TokoLab di GitHub Codespaces.
set -e

cp -n .env.example .env || true

echo "== Library Python"
pip install --user -r requirements.txt
pipx install semgrep && pipx install pip-audit

echo "== psql dan openssl"
sudo apt-get update -y
sudo apt-get install -y postgresql-client openssl

echo "== Mengunduh image ZAP dan Dependency-Check (untuk Lab 6)"
docker pull ghcr.io/zaproxy/zaproxy:stable || true
docker pull owasp/dependency-check:latest || true

echo "Lingkungan TokoLab siap."
