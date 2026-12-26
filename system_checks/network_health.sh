#!/bin/bash
# Logs network speed and alerts on problems. Run "network_health.sh test" to check messaging.
source "$HOME/.alerts.env" || exit 1

MIN_DOWN=50   # Mbit/s
MIN_UP=10     # Mbit/s
MAX_PING=100  # ms

loss=$(ping -c 20 -q 1.1.1.1 | grep -oP '[\d.]+(?=% packet loss)')
result=$(speedtest-cli --simple 2>/dev/null)
ping_ms=$(awk '/^Ping/ {print $2}' <<< "$result")
down=$(awk '/^Download/ {print $2}' <<< "$result")
up=$(awk '/^Upload/ {print $2}' <<< "$result")

echo "$(date -Is),$ping_ms,$down,$up,$loss" >> "$HOME/net-log.csv"

# mark <awk condition>: flag text if true, nothing if not
mark() { awk "BEGIN {exit !($1)}" && echo " (LOW)" || echo ""; }

bad=0
if [ -z "$result" ]; then
  bad=1
  msg="**Network check: speed test failed**
- **Packet loss:** ${loss:-100}%"
else
  d=$(mark "$down<$MIN_DOWN")
  u=$(mark "$up<$MIN_UP")
  p=$(mark "$ping_ms>$MAX_PING"); p=${p/LOW/HIGH}
  l=$(mark "${loss:-100}>5"); l=${l/LOW/HIGH}
  title="all good"
  [[ "$d$u$p$l" == *"("* ]] && { bad=1; title="problem found"; }
  msg="**Network check: $title**
- **Download:** $down Mbit/s$d
- **Upload:** $up Mbit/s$u
- **Ping:** $ping_ms ms$p
- **Packet loss:** ${loss:-100}%$l"
fi

if [ "$1" = "test" ] || [ "$bad" = 1 ]; then
  openclaw message send --channel "$CHANNEL" --target "$TARGET" --message "$msg"
fi
