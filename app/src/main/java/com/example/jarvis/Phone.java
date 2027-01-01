package com.example.jarvis;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.media.AudioManager;
import android.provider.AlarmClock;
import android.view.KeyEvent;
import java.util.Locale;
import java.util.Map;

/** The phone controls Claude can use. */
final class Phone implements Brain.Actions {
  private final Context context;
  private int request;

  Phone(Context context) { this.context = context; }

  @Override public void newRequest() { request++; }

  @Override public String run(String name, Map<?, ?> in) throws Exception {
    switch (name) {
      case "open_app": return openApp(String.valueOf(in.get("name")));
      case "volume": return volume(String.valueOf(in.get("action")), in.get("percent"));
      case "flashlight": return flashlight(in.get("on"));
      case "set_timer": return timer(in.get("seconds"), in.get("label"));
      case "media": return media(String.valueOf(in.get("action")));
      case "press_button": return Hands.get().press(String.valueOf(in.get("button")));
      case "tap": return Hands.get().tap(text(in), request);
      case "type_text": return Hands.get().type(text(in));
      case "scroll": return Hands.get().scroll(String.valueOf(in.get("direction")));
      default: throw new IllegalArgumentException("unknown action " + name);
    }
  }

  private String openApp(String wanted) {
    PackageManager pm = context.getPackageManager();
    String want = simple(wanted);
    if (want.isEmpty()) throw new IllegalArgumentException("no app name given");
    ResolveInfo best = null;
    for (ResolveInfo app : pm.queryIntentActivities(
        new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)) {
      String label = simple(app.loadLabel(pm).toString());
      if (label.equals(want)) { best = app; break; }
      if (best == null && (label.contains(want) || (label.length() > 3 && want.contains(label)))) {
        best = app;
      }
    }
    if (best == null) throw new IllegalArgumentException("no app called " + wanted + " is installed");
    context.startActivity(new Intent(Intent.ACTION_MAIN)
        .addCategory(Intent.CATEGORY_LAUNCHER)
        .setClassName(best.activityInfo.packageName, best.activityInfo.name)
        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED));
    return "Opened " + best.loadLabel(pm);
  }

  private static String simple(String s) {
    return s.toLowerCase(Locale.ROOT).replaceAll("[^\\p{L}\\p{N}]", "");
  }

  private String volume(String action, Object percent) {
    AudioManager audio = context.getSystemService(AudioManager.class);
    int stream = AudioManager.STREAM_MUSIC;
    int max = audio.getStreamMaxVolume(stream);
    int now = audio.getStreamVolume(stream);
    int step = Math.max(1, Math.round(max * 0.15f));
    int level;
    switch (action) {
      case "up": level = now + step; break;
      case "down": level = now - step; break;
      case "mute": level = 0; break;
      case "set": level = Math.round(max * number(percent, "percent", 0, 100) / 100f); break;
      default: throw new IllegalArgumentException("unknown volume action " + action);
    }
    audio.setStreamVolume(stream, Math.max(0, Math.min(max, level)), AudioManager.FLAG_SHOW_UI);
    return "Media volume is now " + Math.round(100f * audio.getStreamVolume(stream) / max) + "%";
  }

  private static String text(Map<?, ?> in) {
    if (!(in.get("text") instanceof String)) throw new IllegalArgumentException("text is missing");
    return (String) in.get("text");
  }

  private String media(String action) {
    int key;
    switch (action) {
      case "play_pause": key = KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE; break;
      case "next": key = KeyEvent.KEYCODE_MEDIA_NEXT; break;
      case "previous": key = KeyEvent.KEYCODE_MEDIA_PREVIOUS; break;
      default: throw new IllegalArgumentException("unknown media action " + action);
    }
    AudioManager audio = context.getSystemService(AudioManager.class);
    audio.dispatchMediaKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, key));
    audio.dispatchMediaKeyEvent(new KeyEvent(KeyEvent.ACTION_UP, key));
    return "Sent " + action + " to the media player";
  }

  private String flashlight(Object on) throws Exception {
    if (!(on instanceof Boolean)) throw new IllegalArgumentException("on must be true or false");
    CameraManager cameras = context.getSystemService(CameraManager.class);
    for (String id : cameras.getCameraIdList()) {
      if (Boolean.TRUE.equals(cameras.getCameraCharacteristics(id)
          .get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) {
        cameras.setTorchMode(id, (Boolean) on);
        return "Flashlight is " + ((Boolean) on ? "on" : "off");
      }
    }
    throw new IllegalStateException("this phone has no flashlight");
  }

  private String timer(Object seconds, Object label) {
    int length = number(seconds, "seconds", 1, 86400);
    Intent i = new Intent(AlarmClock.ACTION_SET_TIMER)
        .putExtra(AlarmClock.EXTRA_LENGTH, length)
        .putExtra(AlarmClock.EXTRA_SKIP_UI, true)
        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
    if (label instanceof String) i.putExtra(AlarmClock.EXTRA_MESSAGE, (String) label);
    context.startActivity(i);
    return "Asked the clock app for a " + length + " second timer";
  }

  private static int number(Object value, String name, int min, int max) {
    if (!(value instanceof Number)) throw new IllegalArgumentException(name + " is missing");
    int n = ((Number) value).intValue();
    if (n < min || n > max) {
      throw new IllegalArgumentException(name + " must be from " + min + " to " + max);
    }
    return n;
  }
}
