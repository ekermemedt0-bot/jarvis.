# jarvis.

An Android voice assistant. Say "hey ultron", then ask something. Claude answers out loud and can
open apps, change the volume, switch the flashlight, set timers and control media. With screen
control on, it can also tap, type, scroll and press Home or Back.

## Set up

1. In GitHub **Actions**, open the newest green run and download **ultron-lite**, or
   **ultron-full** for screen control, which some phones refuse to install.
2. Uninstall the old Ultron (each build is signed differently), then install the
   `.apk` file.
3. Create an API key at platform.claude.com, paste it into Ultron and press **Save key**.
   Never put the key in this repository.
4. Optional, ultron-full only: press **Allow screen control** and turn Ultron on. If Android says the setting is
   restricted, open the phone's Settings > Apps > Ultron, use the three-dot menu and choose
   **Allow restricted settings**, then try again.
5. Press **Start Ultron**.

**Change voice** switches between the British Ultron voice (English) and your phone's language.

Without a key, "hey ultron" opens the phone's own assistant.

## What leaves the phone

The wake word is detected on the phone. After it, your speech goes to the phone's speech
recognition service (often Google), and the text goes to Anthropic, along with whether each phone
action worked. What is on the screen is not sent.

Ultron asks before it taps buttons with words such as Send, Buy or Delete. It knows these words in
English and Turkish only, so watch it in other languages.
