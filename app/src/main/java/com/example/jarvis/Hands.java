package com.example.jarvis;

import android.accessibilityservice.AccessibilityService;
import android.graphics.Rect;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.function.Predicate;

/**
 * Presses, scrolls and types on the screen. Works only while the user has turned it on in
 * Accessibility settings. Results never include what is on the screen, because they go to Claude.
 */
public class Hands extends AccessibilityService {
  private static volatile Hands on;

  /** Words on buttons that need a spoken yes first (English and Turkish). */
  private static final List<String> RISKY = Arrays.asList(
      "send", "pay", "buy", "purchase", "order", "checkout", "transfer", "delete", "remove",
      "erase", "reset", "call", "post", "publish", "share", "submit", "confirm", "allow",
      "install", "uninstall", "subscribe",
      "gönder", "öde", "ödeme", "satın", "sipariş", "sil", "kaldır", "sıfırla", "ara", "paylaş",
      "onayla", "yükle", "abone");

  private String waitingLabel;
  private int waitingRequest;

  static boolean isOn() { return on != null; }

  static Hands get() {
    Hands h = on;
    if (h == null) {
      throw new IllegalStateException(
          "screen control is off. The user can turn it on with Allow screen control in the Jarvis app");
    }
    return h;
  }

  @Override protected void onServiceConnected() { on = this; }
  @Override public void onAccessibilityEvent(AccessibilityEvent e) { }
  @Override public void onInterrupt() { }
  @Override public void onDestroy() { on = null; super.onDestroy(); }

  String press(String button) {
    int action;
    switch (button) {
      case "home": action = GLOBAL_ACTION_HOME; break;
      case "back": action = GLOBAL_ACTION_BACK; break;
      case "recent_apps": action = GLOBAL_ACTION_RECENTS; break;
      case "notifications": action = GLOBAL_ACTION_NOTIFICATIONS; break;
      case "lock": action = GLOBAL_ACTION_LOCK_SCREEN; break;
      case "screenshot": action = GLOBAL_ACTION_TAKE_SCREENSHOT; break;
      default: throw new IllegalArgumentException("unknown button " + button);
    }
    if (!performGlobalAction(action)) throw new IllegalStateException("the phone refused");
    return "Pressed " + button;
  }

  /** request counts what the user has said, so a risky tap needs a new spoken answer. */
  String tap(String wanted, int request) throws InterruptedException {
    String want = clean(wanted);
    if (want.isEmpty()) throw new IllegalArgumentException("nothing to tap was named");
    AccessibilityNodeInfo found = waitFor(n -> label(n).equals(want));
    if (found == null) found = find(screen(), n -> label(n).contains(want));
    if (found == null) throw new IllegalStateException("that is not on the screen");

    String label = label(found);
    if (isRisky(label) || isRisky(want)) {
      boolean answered = label.equals(waitingLabel) && request == waitingRequest + 1;
      waitingLabel = answered ? null : label;
      waitingRequest = request;
      if (!answered) {
        throw new IllegalStateException("not tapped yet. Ask the user to confirm out loud, and "
            + "call tap again with the same text only if they say yes");
      }
    }
    for (AccessibilityNodeInfo n = found; n != null; n = n.getParent()) {
      if (n.isClickable()) {
        long start = SystemClock.uptimeMillis();
        if (n.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return "Tapped";
        // What kind of control it was, never what it says
        Log.w("Hands", "Tap refused after " + (SystemClock.uptimeMillis() - start) + " ms: "
            + n.getClassName() + " enabled=" + n.isEnabled() + " focused=" + n.isFocused()
            + " stillThere=" + n.refresh() + " focusedNow=" + n.isFocused());
        break;
      }
    }
    throw new IllegalStateException("it can't be tapped");
  }

  String type(String text) throws InterruptedException {
    AccessibilityNodeInfo field = waitFor(n -> n.isEditable() && n.isFocused());
    if (field == null) throw new IllegalStateException("no text box is selected. Tap one first");
    if (field.isPassword()) throw new IllegalStateException("Jarvis doesn't type passwords");
    Bundle b = new Bundle();
    b.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text);
    if (!field.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, b)) {
      throw new IllegalStateException("that text box didn't accept the text");
    }
    return "Typed it. Nothing has been sent";
  }

  String scroll(String direction) throws InterruptedException {
    if (!direction.equals("up") && !direction.equals("down")) {
      throw new IllegalArgumentException("direction must be up or down");
    }
    if (waitFor(AccessibilityNodeInfo::isScrollable) == null) {
      throw new IllegalStateException("nothing here scrolls");
    }
    AccessibilityNodeInfo[] biggest = new AccessibilityNodeInfo[1];
    long[] size = {-1};
    find(screen(), n -> {
      Rect r = new Rect();
      n.getBoundsInScreen(r);
      long area = (long) r.width() * r.height();
      if (n.isScrollable() && area > size[0]) { size[0] = area; biggest[0] = n; }
      return false;
    });
    if (biggest[0] == null || !biggest[0].performAction(direction.equals("down")
        ? AccessibilityNodeInfo.ACTION_SCROLL_FORWARD
        : AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD)) {
      throw new IllegalStateException("it can't scroll further " + direction);
    }
    return "Scrolled " + direction;
  }

  /**
   * What the user is looking at. Just after switching apps Android can say there is no active
   * window, so then use the focused app window, or else the top one.
   */
  AccessibilityNodeInfo screen() {
    AccessibilityNodeInfo root = getRootInActiveWindow();
    if (root != null) return root;
    AccessibilityNodeInfo top = null;
    for (AccessibilityWindowInfo w : getWindows()) { // listed from the top down
      if (w.getType() != AccessibilityWindowInfo.TYPE_APPLICATION) continue;
      AccessibilityNodeInfo r = w.getRoot();
      if (r != null && w.isFocused()) return r;
      if (top == null) top = r;
    }
    return top;
  }

  /** Gives a screen that has just opened up to three seconds to appear. */
  private AccessibilityNodeInfo waitFor(Predicate<AccessibilityNodeInfo> wanted)
      throws InterruptedException {
    for (int i = 0; ; i++) {
      AccessibilityNodeInfo n = find(screen(), wanted);
      if (n != null || i == 10) return n;
      Thread.sleep(300);
    }
  }

  private static AccessibilityNodeInfo find(
      AccessibilityNodeInfo n, Predicate<AccessibilityNodeInfo> wanted) {
    if (n == null) return null;
    if (n.isVisibleToUser() && wanted.test(n)) return n;
    for (int i = 0; i < n.getChildCount(); i++) {
      AccessibilityNodeInfo hit = find(n.getChild(i), wanted);
      if (hit != null) return hit;
    }
    return null;
  }

  private static String label(AccessibilityNodeInfo n) {
    CharSequence s = n.getText() != null && n.getText().length() > 0
        ? n.getText() : n.getContentDescription();
    return s == null ? "" : clean(s.toString());
  }

  private static String clean(String s) {
    // Turkish has both dotted and dotless i. Treat them as one letter so that INSTALL, install
    // and \u0131nstall all match whatever language the phone is set to.
    return s.toLowerCase(Locale.ROOT).replace("i\u0307", "i").replace('\u0131', 'i').replaceAll("[^\\p{L}\\p{N}]+", " ").trim();
  }

  static boolean isRisky(String label) {
    for (String word : clean(label).split(" ")) {
      for (String entry : RISKY) {
        String risky = clean(entry);
        if (word.equals(risky) || (risky.length() > 3 && word.startsWith(risky))) return true;
      }
    }
    return false;
  }
}
