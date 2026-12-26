#!/bin/bash
# Alerts when the Pi is unhealthy. Run "health.sh test" to check messaging.
source "$HOME/.alerts.env" || exit 1

temp=$(( $(cat /sys/class/thermal/thermal_zone0/temp) / 1000 ))
disk=$(df --output=pcent / | tail -1 | tr -dc '0-9')
mem=$(free | awk '/^Mem:/ {printf "%d", $7*100/$2}')
failed=$(systemctl --failed --no-legend --plain | awk '{print $1}')

alert=""
[ "$temp" -ge 75 ] && alert+="Temperature: ${temp}C"$'\n'
[ "$disk" -ge 85 ] && alert+="Disk used: ${disk}%"$'\n'
[ "$mem" -le 10 ] && alert+="Memory available: ${mem}%"$'\n'
[ -n "$failed" ] && alert+="Failed services: ${failed}"$'\n'

if [ "$1" = "test" ]; then alert="Health watch test OK"; fi

if [ -n "$alert" ]; then
  openclaw message send --channel "$CHANNEL" --target "$TARGET" --message "$alert"
fi
