#!/bin/bash
# Run the backup every Sunday at 10:00 on this Mac, with launchd. A Mac that is
# asleep then runs it when it wakes; one that is shut down skips that week.
#
#     supabase/install_backup_schedule.sh            # install, and run once now
#     supabase/install_backup_schedule.sh --remove   # stop the schedule
#
# macOS does not let a background job read ~/Documents, where this repository and
# its .env live. So the two scripts and the two keys the export needs are copied to
# ~/Library/Application Support/math-sheets/ (keys readable by you only), and the
# backups go to ~/math-sheets-backups. Run this again after changing backup.mjs or
# the secret key, so the copies match.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
LABEL="local.math-sheets.backup"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
APP="$HOME/Library/Application Support/math-sheets"
DEST="$HOME/math-sheets-backups"

if [ "${1:-}" = "--remove" ]; then
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  rm -rf "$APP"
  echo "removed the weekly backup and its copy of the keys (backups already made are kept in $DEST)"
  exit 0
fi

# The copies
mkdir -p "$APP" && chmod 700 "$APP"
cp "$HERE/backup.mjs" "$HERE/scheduled_backup.sh" "$APP/"
( umask 077
  grep -E '^\s*(SUPABASE_URL|SUPABASE_SECRET_KEY)\s*=' "$HERE/../.env" >"$APP/keys.env" )
[ "$(grep -c . "$APP/keys.env")" = 2 ] || { echo "SUPABASE_URL and SUPABASE_SECRET_KEY must both be in .env"; exit 1; }

mkdir -p "$HOME/Library/LaunchAgents" "$DEST" && chmod 700 "$DEST"
cat >"$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$APP/scheduled_backup.sh</string>
    <string>$DEST</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string></dict>
  <key>StartCalendarInterval</key>
  <dict><key>Weekday</key><integer>0</integer><key>Hour</key><integer>10</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardErrorPath</key><string>$DEST/launchd.err</string>
</dict>
</plist>
EOF
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl kickstart "gui/$(id -u)/$LABEL"
echo "installed: every Sunday at 10:00 -> $DEST (ran once now; see $DEST/backup.log)"
