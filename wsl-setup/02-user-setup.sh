#!/usr/bin/env bash
# Runs as the normal user inside the "timber" WSL distro.
# Installs Node 24 (nvm), Claude Code, Gas Town (gt), beads (bd) and Paperclip.
set -euo pipefail

# PATH for Go and user binaries.
if ! grep -q 'timber-setup PATH' ~/.bashrc; then
  cat >> ~/.bashrc <<'EOF'
# timber-setup PATH
export PATH="/usr/local/go/bin:$HOME/go/bin:$HOME/.local/bin:$PATH"
EOF
fi
export PATH="/usr/local/go/bin:$HOME/go/bin:$HOME/.local/bin:$PATH"

# Node 24 via nvm.
export NVM_DIR="$HOME/.nvm"
if [ ! -s "$NVM_DIR/nvm.sh" ]; then
  curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/master/install.sh | bash
fi
# shellcheck disable=SC1091
. "$NVM_DIR/nvm.sh"
nvm install 24
nvm alias default 24
corepack enable || true

# Claude Code (native installer).
curl -fsSL https://claude.ai/install.sh | bash

# Gas Town and beads.
go install github.com/steveyegge/gastown/cmd/gt@latest
go install github.com/steveyegge/beads/cmd/bd@v1.0.0  # must match the beads version in gastown go.mod

# Paperclip (managed install into ~/.local/bin).
npx --yes paperclipai@latest install

echo "USER SETUP DONE"
echo "node $(node -v) | claude $(claude --version) | gt $(gt version 2>&1 | head -1) | bd $(bd version 2>&1 | head -1) | paperclipai $(paperclipai --version 2>&1 | head -1)"
