#!/usr/bin/env bash
# Runs as root inside the "timber" WSL distro.
# Isolates the distro from Windows, then installs system packages, Dolt and Go.
set -euo pipefail

LINUX_USER="${1:?usage: 01-root-setup.sh <linux-user>}"

# 1. Isolation: no Windows drives, no launching Windows programs, no Windows PATH.
cat > /etc/wsl.conf <<EOF
[boot]
systemd=true

[automount]
enabled=false
mountFsTab=false

[interop]
enabled=false
appendWindowsPath=false

[user]
default=${LINUX_USER}
EOF

# 2. System packages.
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y git sqlite3 libicu-dev tmux curl ca-certificates build-essential unzip jq python3 gh

# 3. Dolt (official install script, installs to /usr/local/bin).
curl -fsSL https://github.com/dolthub/dolt/releases/latest/download/install.sh | bash

# 4. Go (Gas Town needs 1.26.11+).
GO_VERSION="$(curl -fsSL 'https://go.dev/VERSION?m=text' | head -1)"
curl -fsSL "https://go.dev/dl/${GO_VERSION}.linux-amd64.tar.gz" -o /tmp/go.tgz
rm -rf /usr/local/go && tar -C /usr/local -xzf /tmp/go.tgz && rm /tmp/go.tgz

echo "ROOT SETUP DONE: $(git --version) | tmux $(tmux -V) | $(dolt version | head -1) | $(/usr/local/go/bin/go version)"
