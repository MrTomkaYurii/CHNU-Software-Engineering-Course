#!/bin/bash
# Знімки сторінок для інструкції. SHOT: шлях до програми, що відкриває адресу у браузері й зберігає PNG.
# bash shots.sh targets|query|calm|mail|range НАЗВА ПОЧАТОК КІНЕЦЬ (мс)
O="$(cd "$(dirname "$0")/../../рисунки" && pwd)"; cd "$(dirname "$SHOT")"; NOW=$(date +%s%3N)
G="http://localhost:3000/d/shop?kiosk&theme=light"
case $1 in
  targets) node "$SHOT" http://localhost:9090/targets "$O/targets.png" 1200 620 3000;;
  query) node "$SHOT" 'http://localhost:9090/query?g0.expr=histogram_quantile%280.95%2C+sum+by+%28le%29+%28rate%28http_server_request_duration_seconds_bucket%7Bhttp_route%3D%22api%2Fcatalog%22%7D%5B30s%5D%29%29%29&g0.tab=graph&g0.range_input=5m' "$O/query.png" 1200 700 4000;;
  calm) node "$SHOT" "$G&from=$((NOW-300000))&to=$NOW" "$O/panel0.png" 1500 1200 6000;;
  range) node "$SHOT" "$G&from=$3&to=$4" "$O/$2.png" 1500 ${5:-1200} 6000;;
  mail) node "$SHOT" http://localhost:8025 "$O/mail.png" 1200 520 3000;;
esac
