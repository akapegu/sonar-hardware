#!/bin/bash
# Full chain for one board: place -> Freerouting -> pours/stitching -> DRC.   usage: v2/pcb/route.sh main|mic|speaker
set -e
cd "$(dirname "$0")"
KP=~/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
KC=~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
JAVA=/opt/homebrew/opt/openjdk/bin/java
FR=../local/tools/freerouting.jar
b=$1
$KP build.py place $b 2>&1 | grep -v "assert\|wxApp" || true
(cd $b && $JAVA -Djava.awt.headless=true -jar ../$FR -de $b.dsn -do $b.ses -mp 40 > freerouting.log 2>&1)
grep -o "incomplete connections: [0-9]*, clearance violations: [0-9]*" $b/freerouting.log | tail -1
$KP build.py finish $b 2>&1 | grep -v "assert\|wxApp" || true
$KC pcb drc --severity-error -o $b/drc.txt $b/$b.kicad_pcb | grep Found
grep -E "^\[" $b/drc.txt | sed 's/\].*/]/' | sort | uniq -c || true
