#!/usr/bin/env bash
# Tests the neon home screen on a running emulator, then takes pictures of it in shots/
set -eu
gradle connectedNeonDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=com.example.jarvis.NeonTest

app=io.github.ekermemedt0bot.jarvis.neon
gradle installNeonDebug
adb shell cmd package set-home-activity "$app/com.example.jarvis.NeonActivity"
adb shell cmd notification allow_listener "$app/com.example.jarvis.Notes"
adb shell appops set "$app" WRITE_SETTINGS allow
adb shell "cmd notification post -t 'Design review' one 'Room 4, second floor'"
adb shell "cmd notification post -t 'Rain until 18:00' two 'Heaviest around 16:00'"
mkdir -p shots
shot() { sleep 2; adb exec-out screencap -p > "shots/$1.png"; }
adb shell am start -W -n "$app/com.example.jarvis.NeonActivity"
sleep 5; shot setup
adb shell input keyevent HOME; shot home
adb shell input swipe 850 700 850 1500 200; shot controls
adb shell input keyevent BACK; sleep 1
adb shell input swipe 250 700 250 1500 200; shot notifications
adb shell input keyevent BACK; sleep 1
adb shell input swipe 540 1500 540 700 200; shot apps
# Small copies in the log, readable without downloading the pictures
for f in shots/*.png; do
  convert "$f" -resize 400x -quality 75 /tmp/s.jpg 2>/dev/null || break
  echo "PICTURE $(basename "$f" .png) $(base64 -w0 /tmp/s.jpg)"
done
