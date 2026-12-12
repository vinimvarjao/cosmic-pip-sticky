#!/bin/sh
# User-level install: no root, no packages.
set -eu
cd "$(dirname "$0")"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
install -Dm755 cosmic-pip-sticky.py "$HOME/.local/bin/cosmic-pip-sticky"
install -Dm644 cosmic-pip-sticky.service "$units/cosmic-pip-sticky.service"
systemctl --user daemon-reload
systemctl --user enable cosmic-pip-sticky.service
systemctl --user restart cosmic-pip-sticky.service
echo "Installed. Check it with: systemctl --user status cosmic-pip-sticky"
