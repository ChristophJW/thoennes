#!/usr/bin/env bash
# SSH-Verbindung zum Hausverwaltungs-Server
# Nutzung:
#   ./ssh.sh                 -> interaktive Shell
#   ./ssh.sh "uptime"        -> Befehl remote ausführen
# Optional: SSH_KEY=~/.ssh/anderer_key ./ssh.sh
set -euo pipefail

HOST="213.109.163.43"
USER="root"
PORT="${SSH_PORT:-22}"
KEY="${SSH_KEY:-$HOME/.ssh/id_ed25519}"

exec ssh -i "$KEY" -p "$PORT" \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  "$USER@$HOST" "$@"
