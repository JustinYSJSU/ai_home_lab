#!/bin/bash
# Checks the external SSD. Run "ssd_health.sh test" to get a report now.
source "$HOME/.alerts.env" || exit 1

MOUNT="${SSD_MOUNT:-/mnt/ssd}"   # set SSD_MOUNT in ~/.alerts.env
MAX_USED=85                      # percent

problems=()
used="n/a"; free="n/a"; pct=""

if ! mountpoint -q "$MOUNT"; then
  problems+=("Not mounted at $MOUNT")
else
  used=$(df --output=pcent "$MOUNT" | tail -1 | tr -dc '0-9')
  free=$(df -h --output=avail "$MOUNT" | tail -1 | tr -d ' '); pct="%"
  [ "$used" -ge "$MAX_USED" ] && problems+=("Disk is ${used}% full")

  if tmp=$(mktemp "$MOUNT/.healthcheck.XXXXXX" 2>/dev/null); then
    echo ok > "$tmp" || problems+=("Write test failed")
    rm -f "$tmp"
  else
    problems+=("Cannot write to drive (read-only or permissions)")
  fi
fi

errors=$(journalctl -k --since "24 hours ago" --no-pager 2>/dev/null |
  grep -ciE 'I/O error|EXT4-fs error|uas_eh|reset .*USB device')
[ "$errors" -gt 0 ] && problems+=("$errors disk or USB error lines in the last 24h")

title="all good"
[ "${#problems[@]}" -gt 0 ] && title="problem found"

msg="**SSD check: $title**
- **Used:** ${used}${pct}
- **Free:** $free"
for item in "${problems[@]}"; do
  msg+=$'\n'"- **Problem:** $item"
done

if [ "$1" = "test" ] || [ "${#problems[@]}" -gt 0 ]; then
  openclaw message send --channel "$CHANNEL" --target "$TARGET" --message "$msg"
fi
