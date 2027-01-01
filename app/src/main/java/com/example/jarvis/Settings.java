package com.example.jarvis;

import android.content.Context;

/** The Claude API key and voice choice, kept in this app's private storage. */
final class Settings {
  private static final String FILE = "jarvis", KEY = "api_key";

  static String apiKey(Context c) {
    return c.getSharedPreferences(FILE, Context.MODE_PRIVATE).getString(KEY, "");
  }

  static void setApiKey(Context c, String key) {
    c.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putString(KEY, key).apply();
  }

  /** True: speak and hear English with a British voice. False: use the phone's language. */
  static boolean britishVoice(Context c) {
    return c.getSharedPreferences(FILE, Context.MODE_PRIVATE).getBoolean("british", true);
  }

  static void setBritishVoice(Context c, boolean on) {
    c.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putBoolean("british", on).apply();
  }

  private Settings() {}
}
