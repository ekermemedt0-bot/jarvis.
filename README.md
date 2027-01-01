# jarvis.

An Android voice assistant. Say "hey jarvis", then ask something. Claude answers out loud and can
open apps, change the volume, switch the flashlight and set timers.

## Set up

1. In GitHub **Actions**, open the newest green run and download **jarvis-apk**.
2. Uninstall the old Jarvis (each build is signed differently), then install `app-debug.apk`.
3. Create an API key at platform.claude.com, paste it into Jarvis and press **Save key**.
   Never put the key in this repository.
4. Press **Start Jarvis**.

Without a key, "hey jarvis" opens the phone's own assistant.

## What leaves the phone

The wake word is detected on the phone. After it, your speech goes to the phone's speech
recognition service (often Google), and the text goes to Anthropic.
