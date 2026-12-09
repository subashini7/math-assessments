#!/bin/bash
# The weekly backup: export every family's records to a private folder outside the
# repository, and keep the newest 8. Run by the schedule that
# install_backup_schedule.sh sets up; it can also be run by hand.
#
#     supabase/scheduled_backup.sh [folder]      # default ~/math-sheets-backups
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HOME/math-sheets-backups}"
KEEP=8
NODE="$(command -v node || echo /opt/homebrew/bin/node)"
# The scheduled copy keeps its keys beside it (see install_backup_schedule.sh)
[ -f "$HERE/keys.env" ] && export MATH_SHEETS_ENV="$HERE/keys.env"

mkdir -p "$DEST" && chmod 700 "$DEST"
LOG="$DEST/backup.log"
FILE="$DEST/backup-$(date +%Y-%m-%d-%H%M%S).json"
# Written under another name and moved into place only when complete, so a failed
# run can never remove or half-overwrite a good backup.
TMP="$DEST/.incomplete-$$.json"

if "$NODE" "$HERE/backup.mjs" export "$TMP" >>"$LOG" 2>&1 && mv "$TMP" "$FILE"; then
  echo "$(date '+%Y-%m-%d %H:%M') ok $(basename "$FILE")" >>"$LOG"
  # Keep the newest $KEEP backups
  ls -1t "$DEST"/backup-*.json 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do rm -f "$old"; done
else
  echo "$(date '+%Y-%m-%d %H:%M') FAILED, see above" >>"$LOG"
  rm -f "$TMP"
  exit 1
fi
