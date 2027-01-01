#!/usr/bin/env bash
# Takes pictures of the neon home screen on a running emulator (in shots/), then tests it.
# Build first: gradle assembleNeonDebug assembleNeonDebugAndroidTest
set -u
app=io.github.ekermemedt0bot.jarvis.neon
out=app/build/outputs/apk
mkdir -p shots
pip install -q --break-system-packages pillow
adb logcat -c
adb logcat > shots/logcat.txt &

why() {
  echo "::error::$1"
  adb devices; free -m
  sudo dmesg | grep -iE "out of memory|oom|killed|segfault" | tail -5
  grep -E "FATAL EXCEPTION|AndroidRuntime|Fatal signal|chromium|Neon" shots/logcat.txt | tail -60 | cut -c1-300
  exit 1
}
adb install -r -g "$out/neon/debug/app-neon-debug.apk" || why "install failed"
adb install -r "$out/androidTest/neon/debug/app-neon-debug-androidTest.apk" || why "test install failed"
adb shell cmd package set-home-activity "$app/com.example.jarvis.NeonActivity"
adb shell cmd notification allow_listener "$app/com.example.jarvis.Notes"
adb shell appops set "$app" WRITE_SETTINGS allow
adb shell "cmd notification post -t 'Design review' one 'Room 4, second floor'"
adb shell "cmd notification post -t 'Rain until 18:00' two 'Heaviest around 16:00'"

# The small copy in the log can be read without downloading the picture
shot() {
  sleep 4
  adb exec-out screencap -p > "shots/$1.png" || why "no picture of $1"
  python3 -c "from PIL import Image; i=Image.open('shots/$1.png').convert('RGB'); i.resize((400, 400*i.height//i.width)).save('/tmp/s.jpg', quality=75)" && echo "PICTURE $1 $(base64 -w0 /tmp/s.jpg)"
}
adb shell am start -W -n "$app/com.example.jarvis.NeonActivity"
sleep 8; shot setup
adb shell input keyevent HOME; sleep 15; shot home
adb shell input swipe 850 700 850 1500 200; shot controls
adb shell input keyevent BACK; sleep 2
adb shell input swipe 250 700 250 1500 200; shot notifications
adb shell input keyevent BACK; sleep 2
adb shell input swipe 540 1500 540 700 200; shot apps
# Opening an app and pressing Home has to come back to a finished home screen
adb shell am start -W -a android.settings.SETTINGS >/dev/null; sleep 3
adb shell input keyevent HOME; shot back

adb shell am instrument -w -e class com.example.jarvis.NeonTest \
  "$app.test/androidx.test.runner.AndroidJUnitRunner" | tee shots/tests.txt
grep -q "^OK (6 tests)" shots/tests.txt || why "tests failed"
