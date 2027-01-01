package com.example.jarvis;

import android.app.Notification;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

/** Reads notifications so the neon home screen can show them. Nothing is stored or sent anywhere. */
public class Notes extends NotificationListenerService {
  private static volatile Notes live;
  /** Goes up on every change, so the home screen only redraws when it has to. */
  static volatile int version;

  /** The running service, or null until the owner allows notification access. */
  static Notes get() { return live; }

  @Override public void onListenerConnected() { live = this; version++; }
  @Override public void onListenerDisconnected() { live = null; version++; }
  @Override public void onDestroy() { live = null; version++; super.onDestroy(); }
  @Override public void onNotificationPosted(StatusBarNotification n) { version++; }
  @Override public void onNotificationRemoved(StatusBarNotification n) { version++; }

  static String text(Bundle b, String key) {
    CharSequence s = b.getCharSequence(key);
    return s == null ? "" : s.toString();
  }

  /** Group headers repeat what their children say, and media has its own card. */
  static boolean worthShowing(StatusBarNotification s) {
    Notification n = s.getNotification();
    if ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return false;
    if (n.extras.containsKey(Notification.EXTRA_MEDIA_SESSION)) return false;
    return !text(n.extras, Notification.EXTRA_TITLE).isEmpty()
        || !text(n.extras, Notification.EXTRA_TEXT).isEmpty();
  }
}
