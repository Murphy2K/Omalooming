#!/bin/bash

AEG=5
KLIKID=100

echo "Peatamiseks vajuta: Ctrl + C"
echo "Kokku klikke: $((AEG * 60 * KLIKID))"
echo ""

echo "Klikkimine algab 10 sekundi pärast..."
for i in {10..1}; do
    echo -ne "  $i...\033[K\r"
    sleep 1
done
echo "Algas!          "

INTERVAL=$(awk "BEGIN {printf \"%.6f\", 1/$KLIKID}")

while true; do
    ydotool click 0
    sleep "$INTERVAL"
done