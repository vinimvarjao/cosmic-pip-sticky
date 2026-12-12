#!/bin/sh
set -eu
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
systemctl --user disable --now cosmic-pip-sticky.service || true
rm -f "$HOME/.local/bin/cosmic-pip-sticky" "$units/cosmic-pip-sticky.service"
systemctl --user daemon-reload
echo "Removed."
