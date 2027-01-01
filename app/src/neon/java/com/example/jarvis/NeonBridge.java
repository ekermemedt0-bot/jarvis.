package com.example.jarvis;

import android.Manifest;
import android.app.ActivityOptions;
import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.WallpaperManager;
import android.app.role.RoleManager;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.ColorMatrix;
import android.graphics.ColorMatrixColorFilter;
import android.graphics.Paint;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.Drawable;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.location.LocationManager;
import android.media.AudioManager;
import android.media.MediaMetadata;
import android.media.session.MediaController;
import android.media.session.MediaSessionManager;
import android.media.session.PlaybackState;
import android.net.Uri;
import android.net.wifi.WifiManager;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.StatFs;
import android.os.SystemClock;
import android.provider.AlarmClock;
import android.provider.MediaStore;
import android.provider.Settings;
import android.provider.Telephony;
import android.service.notification.StatusBarNotification;
import android.util.Log;
import android.view.HapticFeedbackConstants;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceResponse;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.text.Collator;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * What the home screen page can ask the phone. The page calls these methods on a WebView thread, so
 * anything that opens a screen goes through the main thread.
 */
final class NeonBridge {
  private static final int ICON = 168;
  /** Android's brightness is not even to the eye; this makes the slider feel even. */
  private static final double GAMMA = 2.2;

  private final NeonActivity a;
  private final Handler main = new Handler(Looper.getMainLooper());
  private final SharedPreferences prefs;
  private final CameraManager cameras;
  private final AudioManager audio;
  private volatile boolean torch;
  private volatile Bitmap art;

  private final CameraManager.TorchCallback torchWatch = new CameraManager.TorchCallback() {
    @Override public void onTorchModeChanged(String id, boolean on) {
      if (id.equals(flash())) torch = on;
    }
  };
  private final BroadcastReceiver appWatch = new BroadcastReceiver() {
    @Override public void onReceive(Context c, Intent i) { a.js("window.neon&&neon.apps()"); }
  };

  NeonBridge(NeonActivity a) {
    this.a = a;
    prefs = a.getSharedPreferences("neon", Context.MODE_PRIVATE);
    cameras = a.getSystemService(CameraManager.class);
    audio = a.getSystemService(AudioManager.class);
    cameras.registerTorchCallback(torchWatch, main);
    IntentFilter f = new IntentFilter();
    f.addAction(Intent.ACTION_PACKAGE_ADDED);
    f.addAction(Intent.ACTION_PACKAGE_REMOVED);
    f.addAction(Intent.ACTION_PACKAGE_CHANGED);
    f.addDataScheme("package");
    a.registerReceiver(appWatch, f);
  }

  void close() {
    cameras.unregisterTorchCallback(torchWatch);
    a.unregisterReceiver(appWatch);
  }

  // ---------- files for the page ----------

  WebResourceResponse serve(Uri u) {
    try {
      if (NeonActivity.HOST.equals(u.getHost())) {
        String path = u.getPath() == null ? "/" : u.getPath();
        if (path.equals("/icon")) {
          return reply("image/png", png(icon(ComponentName.unflattenFromString(u.getQueryParameter("id")))));
        }
        if (path.equals("/art")) {
          Bitmap b = art;
          if (b != null) return reply("image/png", png(b));
        } else {
          return reply(type(path), a.getAssets().open("neon" + path));
        }
      }
    } catch (IOException | PackageManager.NameNotFoundException | RuntimeException e) {
      Log.w("Neon", "Could not load " + u, e);
    }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not found",
        Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
  }

  private static WebResourceResponse reply(String type, InputStream in) {
    WebResourceResponse r = new WebResourceResponse(type, type.startsWith("text") ? "utf-8" : null, in);
    r.setResponseHeaders(Collections.singletonMap("Cache-Control", "no-store"));
    return r;
  }

  private static String type(String path) {
    if (path.endsWith(".html")) return "text/html";
    if (path.endsWith(".css")) return "text/css";
    if (path.endsWith(".js")) return "text/javascript";
    if (path.endsWith(".jpg")) return "image/jpeg";
    if (path.endsWith(".woff2")) return "font/woff2";
    return "application/octet-stream";
  }

  private static InputStream png(Bitmap b) {
    ByteArrayOutputStream out = new ByteArrayOutputStream();
    b.compress(Bitmap.CompressFormat.PNG, 100, out);
    return new ByteArrayInputStream(out.toByteArray());
  }

  /** The app's own one-colour icon in ice blue, or its normal icon redrawn in shades of blue. */
  private Bitmap icon(ComponentName app) throws PackageManager.NameNotFoundException {
    Drawable d = a.getPackageManager().getActivityIcon(app);
    Bitmap plain = Bitmap.createBitmap(ICON, ICON, Bitmap.Config.ARGB_8888);
    Canvas c = new Canvas(plain);
    // Android's icon layers are half as big again as the part you see
    int out = ICON / 4;
    if (d instanceof AdaptiveIconDrawable) {
      AdaptiveIconDrawable layers = (AdaptiveIconDrawable) d;
      Drawable line = Build.VERSION.SDK_INT >= 33 ? layers.getMonochrome() : null;
      if (line != null) {
        line.mutate().setTint(0xFF8FD6FF);
        line.setBounds(-out, -out, ICON + out, ICON + out);
        line.draw(c);
        return plain;
      }
      for (Drawable layer : new Drawable[] {layers.getBackground(), layers.getForeground()}) {
        if (layer == null) continue;
        layer.setBounds(-out, -out, ICON + out, ICON + out);
        layer.draw(c);
      }
    } else {
      d.setBounds(0, 0, ICON, ICON);
      d.draw(c);
    }
    // Light icons are flipped so every tile stays dark
    float k = brightness(plain) > 0.55f ? -1 : 1, up = k < 0 ? 255 : 0;
    float r = .30f * k, g = .59f * k, b = .11f * k;
    Paint blue = new Paint(Paint.FILTER_BITMAP_FLAG);
    blue.setColorFilter(new ColorMatrixColorFilter(new ColorMatrix(new float[] {
        r * .62f, g * .62f, b * .62f, 0, up * .62f,
        r * .88f, g * .88f, b * .88f, 0, up * .88f + 8,
        r, g, b, 0, up + 26,
        0, 0, 0, 1, 0})));
    Bitmap tinted = Bitmap.createBitmap(ICON, ICON, Bitmap.Config.ARGB_8888);
    new Canvas(tinted).drawBitmap(plain, 0, 0, blue);
    return tinted;
  }

  private static float brightness(Bitmap b) {
    float sum = 0, seen = 0;
    for (int y = 4; y < ICON; y += 12) for (int x = 4; x < ICON; x += 12) {
      int p = b.getPixel(x, y), alpha = p >>> 24;
      sum += alpha / 255f * ((p >> 16 & 255) * .30f + (p >> 8 & 255) * .59f + (p & 255) * .11f) / 255f;
      seen += alpha / 255f;
    }
    return seen == 0 ? 0 : sum / seen;
  }

  // ---------- what the page reads ----------

  @JavascriptInterface public String apps() throws JSONException {
    PackageManager pm = a.getPackageManager();
    List<ResolveInfo> found = pm.queryIntentActivities(
        new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
    List<JSONObject> list = new ArrayList<>();
    for (ResolveInfo r : found) {
      if (r.activityInfo.name.equals(NeonActivity.class.getName())) continue;
      long stamp = 0;
      try { stamp = pm.getPackageInfo(r.activityInfo.packageName, 0).lastUpdateTime; }
      catch (PackageManager.NameNotFoundException gone) { continue; }
      list.add(new JSONObject()
          .put("id", new ComponentName(r.activityInfo.packageName, r.activityInfo.name).flattenToString())
          .put("n", r.loadLabel(pm).toString())
          .put("p", r.activityInfo.packageName)
          .put("v", stamp));
    }
    Collator order = Collator.getInstance();
    list.sort((x, y) -> order.compare(x.optString("n"), y.optString("n")));
    return new JSONObject().put("apps", new JSONArray(list)).put("kinds", kinds())
        .put("pins", prefs.getString("pins", "")).toString();
  }

  /** Which installed app does each everyday job. */
  private JSONObject kinds() throws JSONException {
    JSONObject k = new JSONObject();
    k.put("phone", owner(new Intent(Intent.ACTION_DIAL)));
    k.put("msg", Telephony.Sms.getDefaultSmsPackage(a));
    k.put("web", owner(new Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com"))));
    k.put("cam", owner(new Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA)));
    k.put("clock", owner(new Intent(AlarmClock.ACTION_SHOW_ALARMS)));
    k.put("gear", owner(new Intent(Settings.ACTION_SETTINGS)));
    k.put("pic", owner(category(Intent.CATEGORY_APP_GALLERY)));
    k.put("cal", owner(category(Intent.CATEGORY_APP_CALENDAR)));
    k.put("map", owner(category(Intent.CATEGORY_APP_MAPS)));
    k.put("music", owner(category(Intent.CATEGORY_APP_MUSIC)));
    k.put("bag", owner(category(Intent.CATEGORY_APP_MARKET)));
    k.put("mail", owner(category(Intent.CATEGORY_APP_EMAIL)));
    return k;
  }

  private static Intent category(String c) { return new Intent(Intent.ACTION_MAIN).addCategory(c); }

  private String owner(Intent i) {
    PackageManager pm = a.getPackageManager();
    ResolveInfo r = pm.resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY);
    if (r != null && !r.activityInfo.packageName.equals("android")
        && pm.getLaunchIntentForPackage(r.activityInfo.packageName) != null) return r.activityInfo.packageName;
    for (ResolveInfo other : pm.queryIntentActivities(i, 0)) {
      if (pm.getLaunchIntentForPackage(other.activityInfo.packageName) != null) return other.activityInfo.packageName;
    }
    return null;
  }

  @JavascriptInterface public String state() throws JSONException {
    Intent bat = a.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
    int level = 0;
    boolean charging = false;
    if (bat != null) {
      level = Math.round(100f * bat.getIntExtra(BatteryManager.EXTRA_LEVEL, 0)
          / Math.max(1, bat.getIntExtra(BatteryManager.EXTRA_SCALE, 100)));
      charging = bat.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0;
    }
    StatFs disk = new StatFs(Environment.getDataDirectory().getPath());
    AlarmManager.AlarmClockInfo alarm = a.getSystemService(AlarmManager.class).getNextAlarmClock();
    NotificationManager nm = a.getSystemService(NotificationManager.class);
    int max = Math.max(1, audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC));
    double bright = Settings.System.getInt(a.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, 128) / 255.0;
    return new JSONObject()
        .put("top", a.top).put("bottom", a.bottom)
        .put("bat", level).put("charging", charging)
        .put("disk", Math.round(100.0 * (disk.getTotalBytes() - disk.getAvailableBytes()) / disk.getTotalBytes()))
        .put("alarm", alarm == null ? 0 : alarm.getTriggerTime())
        .put("wifi", a.getApplicationContext().getSystemService(WifiManager.class).isWifiEnabled())
        .put("bt", global("bluetooth_on")).put("plane", global("airplane_mode_on"))
        .put("torch", torch)
        .put("save", a.getSystemService(PowerManager.class).isPowerSaveMode())
        .put("loc", a.getSystemService(LocationManager.class).isLocationEnabled())
        .put("dnd", nm.getCurrentInterruptionFilter() > NotificationManager.INTERRUPTION_FILTER_ALL)
        .put("sound", audio.getRingerMode() == AudioManager.RINGER_MODE_NORMAL)
        .put("vol", Math.round(100f * audio.getStreamVolume(AudioManager.STREAM_MUSIC) / max))
        .put("bri", Math.round(100 * Math.pow(Math.min(1, bright), 1 / GAMMA)))
        .put("canBri", Settings.System.canWrite(a))
        .put("isHome", a.getSystemService(RoleManager.class).isRoleHeld(RoleManager.ROLE_HOME))
        .put("canNotes", Notes.get() != null).put("notes", Notes.version)
        .put("seen", prefs.getBoolean("seen", false))
        .put("jarvis", WakeService.state)
        .put("media", media())
        .toString();
  }

  private boolean global(String name) {
    return Settings.Global.getInt(a.getContentResolver(), name, 0) != 0;
  }

  private MediaController player() {
    if (Notes.get() == null) return null;
    try {
      List<MediaController> all = a.getSystemService(MediaSessionManager.class)
          .getActiveSessions(new ComponentName(a, Notes.class));
      for (MediaController c : all) if (playing(c)) return c;
      for (MediaController c : all) {
        if (c.getMetadata() != null && c.getMetadata().getString(MediaMetadata.METADATA_KEY_TITLE) != null) return c;
      }
    } catch (SecurityException turnedOff) {
      // Notification access was switched off a moment ago
    }
    return null;
  }

  private static boolean playing(MediaController c) {
    PlaybackState s = c.getPlaybackState();
    return s != null && s.getState() == PlaybackState.STATE_PLAYING;
  }

  private JSONObject media() throws JSONException {
    MediaController c = player();
    MediaMetadata m = c == null ? null : c.getMetadata();
    if (m == null) { art = null; return null; }
    Bitmap b = m.getBitmap(MediaMetadata.METADATA_KEY_ALBUM_ART);
    if (b == null) b = m.getBitmap(MediaMetadata.METADATA_KEY_ART);
    art = b;
    String title = m.getString(MediaMetadata.METADATA_KEY_TITLE);
    String artist = m.getString(MediaMetadata.METADATA_KEY_ARTIST);
    PlaybackState s = c.getPlaybackState();
    long at = s == null ? 0 : s.getPosition();
    if (playing(c)) at += (long) ((SystemClock.elapsedRealtime() - s.getLastPositionUpdateTime()) * s.getPlaybackSpeed());
    return new JSONObject().put("t", title == null ? "Playing" : title).put("a", artist == null ? "" : artist)
        .put("on", playing(c)).put("at", Math.max(0, at))
        .put("len", m.getLong(MediaMetadata.METADATA_KEY_DURATION)).put("art", b != null);
  }

  @JavascriptInterface public String notes() throws JSONException {
    JSONArray out = new JSONArray();
    Notes n = Notes.get();
    StatusBarNotification[] all = null;
    try { if (n != null) all = n.getActiveNotifications(n.getCurrentRanking().getOrderedKeys()); }
    catch (RuntimeException notReady) { Log.w("Neon", "Notifications are not ready", notReady); }
    if (all == null) return "[]";
    PackageManager pm = a.getPackageManager();
    for (StatusBarNotification s : all) {
      if (s == null || !Notes.worthShowing(s)) continue;
      Notification note = s.getNotification();
      String app = s.getPackageName(), main = "";
      try { app = pm.getApplicationLabel(pm.getApplicationInfo(s.getPackageName(), 0)).toString(); }
      catch (PackageManager.NameNotFoundException hidden) { /* system parts have no visible label */ }
      Intent open = pm.getLaunchIntentForPackage(s.getPackageName());
      if (open != null && open.getComponent() != null) main = open.getComponent().flattenToString();
      String text = Notes.text(note.extras, Notification.EXTRA_BIG_TEXT);
      if (text.isEmpty()) text = Notes.text(note.extras, Notification.EXTRA_TEXT);
      int max = note.extras.getInt(Notification.EXTRA_PROGRESS_MAX);
      JSONArray acts = new JSONArray();
      if (note.actions != null) for (int i = 0; i < note.actions.length && acts.length() < 3; i++) {
        // Replies need a keyboard, so those open in the app itself
        if (note.actions[i].getRemoteInputs() == null && note.actions[i].title != null) {
          acts.put(new JSONObject().put("i", i).put("t", note.actions[i].title.toString()));
        }
      }
      out.put(new JSONObject().put("k", s.getKey()).put("app", app).put("p", s.getPackageName()).put("id", main)
          .put("h", Notes.text(note.extras, Notification.EXTRA_TITLE)).put("m", text)
          .put("at", s.getPostTime()).put("fixed", !s.isClearable()).put("acts", acts)
          .put("pr", max > 0 ? 100 * note.extras.getInt(Notification.EXTRA_PROGRESS) / max : -1));
    }
    return out.toString();
  }

  // ---------- what the page does ----------

  @JavascriptInterface public void savePins(String json) { prefs.edit().putString("pins", json).apply(); }

  @JavascriptInterface public void setupSeen() { prefs.edit().putBoolean("seen", true).apply(); }

  @JavascriptInterface public void buzz() {
    main.post(() -> a.web.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS));
  }

  @JavascriptInterface public void launch(String id, int x, int y, int w, int h) {
    main.post(() -> {
      try {
        a.startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
            .setComponent(ComponentName.unflattenFromString(id))
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED),
            a.growFrom(x, y, w, h));
      } catch (RuntimeException e) { say("That app could not be opened"); }
    });
  }

  /** Opens the first of these screens this phone has. */
  private void open(Intent... choices) {
    main.post(() -> {
      for (Intent i : choices) {
        try { a.startActivity(i); return; } catch (RuntimeException e) { Log.w("Neon", "No screen for " + i, e); }
      }
      say("This phone has no screen for that");
    });
  }

  private Uri me() { return Uri.parse("package:" + a.getPackageName()); }

  @JavascriptInterface public void tool(String name) {
    switch (name) {
      // Android lets only the system switch these, so each opens the system's own switch
      case "wifi": open(new Intent(Settings.Panel.ACTION_WIFI), new Intent(Settings.ACTION_WIFI_SETTINGS)); break;
      case "bt": open(new Intent(Settings.ACTION_BLUETOOTH_SETTINGS)); break;
      case "plane": open(new Intent(Settings.ACTION_AIRPLANE_MODE_SETTINGS), new Intent(Settings.ACTION_WIRELESS_SETTINGS)); break;
      case "save": open(new Intent(Settings.ACTION_BATTERY_SAVER_SETTINGS), new Intent(Settings.ACTION_SETTINGS)); break;
      case "eye": open(new Intent(Settings.ACTION_DISPLAY_SETTINGS)); break;
      case "loc": open(new Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS)); break;
      case "settings": open(new Intent(Settings.ACTION_SETTINGS)); break;
      case "clock": open(new Intent(AlarmClock.ACTION_SHOW_ALARMS)); break;
      case "power": open(new Intent(Intent.ACTION_POWER_USAGE_SUMMARY), new Intent(Settings.ACTION_SETTINGS)); break;
      case "torch": flashlight(); break;
      case "sound":
        try {
          audio.setRingerMode(audio.getRingerMode() == AudioManager.RINGER_MODE_NORMAL
              ? AudioManager.RINGER_MODE_VIBRATE : AudioManager.RINGER_MODE_NORMAL);
        } catch (SecurityException silent) { askForDnd(); }
        break;
      case "dnd":
        NotificationManager nm = a.getSystemService(NotificationManager.class);
        if (!nm.isNotificationPolicyAccessGranted()) { askForDnd(); break; }
        nm.setInterruptionFilter(nm.getCurrentInterruptionFilter() > NotificationManager.INTERRUPTION_FILTER_ALL
            ? NotificationManager.INTERRUPTION_FILTER_ALL : NotificationManager.INTERRUPTION_FILTER_PRIORITY);
        break;
      case "home": main.post(a::askToBeHome); break;
      case "access":
        say("Turn on Galaxy Neon in this list");
        open(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS));
        break;
      case "info": open(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, me())); break;
      case "bright": open(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS, me())); break;
      case "lockpaper": lockPaper(); break;
      case "jarvis": jarvis(); break;
      case "jarvisapp": open(new Intent(a, MainActivity.class)); break;
      default: Log.w("Neon", "Unknown tool " + name);
    }
  }

  private void askForDnd() {
    say("Allow Galaxy Neon to change Do not disturb first");
    open(new Intent(Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS));
  }

  private String flash() {
    try {
      for (String id : cameras.getCameraIdList()) {
        if (Boolean.TRUE.equals(cameras.getCameraCharacteristics(id)
            .get(CameraCharacteristics.FLASH_INFO_AVAILABLE))) return id;
      }
    } catch (Exception e) { Log.w("Neon", "Cameras are not ready", e); }
    return null;
  }

  private void flashlight() {
    String id = flash();
    if (id == null) { say("This phone has no flashlight"); return; }
    try { cameras.setTorchMode(id, !torch); torch = !torch; }
    catch (Exception busy) { say("The camera is in use, so the flashlight can't turn on"); }
  }

  /** Starts or stops "hey jarvis". Missing permissions are handled on Jarvis's own screen. */
  private void jarvis() {
    main.post(() -> {
      Intent service = new Intent(a, WakeService.class);
      if (!WakeService.state.startsWith("Stopped")) { a.stopService(service); return; }
      if (a.checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED
          || !Settings.canDrawOverlays(a)) {
        a.startActivity(new Intent(a, MainActivity.class));
        return;
      }
      a.startForegroundService(service);
    });
  }

  private void lockPaper() {
    new Thread(() -> {
      try (InputStream in = a.getAssets().open("neon/city.jpg")) {
        a.getSystemService(WallpaperManager.class).setStream(in, null, false, WallpaperManager.FLAG_LOCK);
        say("The neon city is on your lock screen");
      } catch (IOException | RuntimeException e) {
        Log.w("Neon", "Wallpaper failed", e);
        say("The lock screen picture could not be changed");
      }
    }).start();
  }

  @JavascriptInterface public void slide(String name, int percent) {
    int p = Math.max(0, Math.min(100, percent));
    if (name.equals("vol")) {
      int max = audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC);
      audio.setStreamVolume(AudioManager.STREAM_MUSIC, Math.round(max * p / 100f), 0);
    } else if (Settings.System.canWrite(a)) {
      Settings.System.putInt(a.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS_MODE,
          Settings.System.SCREEN_BRIGHTNESS_MODE_MANUAL);
      Settings.System.putInt(a.getContentResolver(), Settings.System.SCREEN_BRIGHTNESS,
          Math.max(2, (int) Math.round(255 * Math.pow(p / 100.0, GAMMA))));
    }
  }

  @JavascriptInterface public void play(String what) {
    MediaController c = player();
    if (c == null) return;
    MediaController.TransportControls t = c.getTransportControls();
    if (what.equals("next")) t.skipToNext();
    else if (what.equals("prev")) t.skipToPrevious();
    else if (playing(c)) t.pause();
    else t.play();
  }

  @JavascriptInterface public void app(String id, String what) {
    Uri pkg = Uri.parse("package:" + id.substring(0, id.indexOf('/')));
    open(new Intent(what.equals("remove") ? Intent.ACTION_DELETE : Settings.ACTION_APPLICATION_DETAILS_SETTINGS, pkg));
  }

  /** action: -1 opens the notification, 0 and up presses one of its buttons. */
  @JavascriptInterface public void openNote(String key, int action) {
    main.post(() -> {
      Notes n = Notes.get();
      if (n == null) return;
      StatusBarNotification[] found = n.getActiveNotifications(new String[] {key});
      if (found == null || found.length == 0) return;
      Notification note = found[0].getNotification();
      PendingIntent go = action < 0 ? note.contentIntent
          : note.actions != null && action < note.actions.length ? note.actions[action].actionIntent : null;
      if (go == null) return;
      try {
        ActivityOptions may = ActivityOptions.makeBasic();
        if (Build.VERSION.SDK_INT >= 34) {
          may.setPendingIntentBackgroundActivityStartMode(ActivityOptions.MODE_BACKGROUND_ACTIVITY_START_ALLOWED);
        }
        go.send(a, 0, null, null, null, null, may.toBundle());
        if (action < 0 && (note.flags & Notification.FLAG_AUTO_CANCEL) != 0) n.cancelNotification(key);
      } catch (Exception e) { say("That notification could not be opened"); }
    });
  }

  @JavascriptInterface public void dismiss(String key) {
    Notes n = Notes.get();
    if (n == null) return;
    if (key.isEmpty()) n.cancelAllNotifications(); else n.cancelNotification(key);
  }

  private void say(String s) { main.post(() -> Toast.makeText(a, s, Toast.LENGTH_LONG).show()); }
}
