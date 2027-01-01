package com.example.jarvis;

import android.content.Context;

/** The Claude API key, kept in this app's private storage. */
final class Settings {
  private static final String FILE = "jarvis", KEY = "api_key";

  static String apiKey(Context c) {
    return c.getSharedPreferences(FILE, Context.MODE_PRIVATE).getString(KEY, "");
  }

  static void setApiKey(Context c, String key) {
    c.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putString(KEY, key).apply();
  }

  private Settings() {}
}
