package com.example.jarvis;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {
  private final Handler clock = new Handler(Looper.getMainLooper());
  private final Runnable tick = this::showNow;
  private TextView status, now;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(48, 200, 48, 48);

    status = new TextView(this);
    now = new TextView(this);
    now.setTextSize(20);
    now.setPadding(0, 0, 0, 32);
    EditText key = new EditText(this);
    key.setHint("Claude API key");
    key.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
    key.setSaveEnabled(false);

    box.addView(now);
    box.addView(status);
    box.addView(key);
    box.addView(button("Save key", () -> {
      String k = key.getText().toString().trim();
      if (k.isEmpty()) { toast("Paste your Claude API key first"); return; }
      Settings.setApiKey(this, k);
      key.setText("");
      showStatus();
      toast("Key saved");
    }));
    box.addView(button("Remove key", () -> { Settings.setApiKey(this, ""); showStatus(); }));
    box.addView(button("Change voice", () -> {
      Settings.setBritishVoice(this, !Settings.britishVoice(this));
      showStatus();
    }));
    if (screenControl()) box.addView(button("Allow screen control", () -> {
      toast("Find Jarvis in the list and turn it on. Turn it off there any time.");
      startActivity(new Intent(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS));
    }));
    box.addView(button("Start Jarvis", this::start));
    box.addView(button("Stop Jarvis", () -> stopService(new Intent(this, WakeService.class))));
    // Keeps every button reachable while the keyboard is open
    ScrollView scroll = new ScrollView(this);
    scroll.addView(box);
    setContentView(scroll);
    showStatus();

    if (b == null) requestPermissions(new String[] {
        Manifest.permission.RECORD_AUDIO,
        "android.permission.POST_NOTIFICATIONS" }, 1);
  }

  @Override protected void onResume() { super.onResume(); showStatus(); showNow(); }

  @Override protected void onPause() { clock.removeCallbacks(tick); super.onPause(); }

  private void showNow() {
    now.setText(WakeService.voiceName.isEmpty() ? WakeService.state
        : WakeService.state + "\nVoice: " + WakeService.voiceName);
    clock.removeCallbacks(tick);
    clock.postDelayed(tick, 300);
  }

  private Button button(String text, Runnable action) {
    Button b = new Button(this);
    b.setText(text);
    b.setOnClickListener(v -> action.run());
    return b;
  }

  private boolean screenControl() { return getResources().getBoolean(R.bool.screen_control); }

  private void showStatus() {
    status.setText(Settings.apiKey(this).isEmpty()
        ? "No Claude key. \"Hey Jarvis\" opens your phone's assistant."
        : "Claude key saved. \"Hey Jarvis\" talks to Claude.");
    if (screenControl()) status.append(Hands.isOn() ? "\nScreen control is on." : "\nScreen control is off.");
    status.append(Settings.britishVoice(this)
        ? "\nLanguage: English." : "\nLanguage: your phone's language.");
  }

  private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

  private void start() {
    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO)
        != PackageManager.PERMISSION_GRANTED) {
      toast("Allow the microphone in app settings");
      return;
    }
    if (!android.provider.Settings.canDrawOverlays(this)) {
      toast("Allow display over other apps, then press Start again");
      startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
          Uri.parse("package:" + getPackageName())));
      return;
    }
    startForegroundService(new Intent(this, WakeService.class));
  }
}
