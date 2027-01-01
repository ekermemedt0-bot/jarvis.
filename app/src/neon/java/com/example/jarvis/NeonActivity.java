package com.example.jarvis;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.ActivityOptions;
import android.app.role.RoleManager;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** The neon home screen. The page in assets/neon draws it; NeonBridge connects it to the phone. */
public class NeonActivity extends Activity {
  static final String HOST = "neon.local";
  /** Android keeps the home screen apart from the copy opened by its icon, so the newest one wins. */
  private static NeonActivity newest;
  WebView web;
  private NeonBridge bridge;
  /** System bar heights in CSS pixels. */
  volatile float top, bottom;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    if (newest != null) newest.finish();
    newest = this;
    Window w = getWindow();
    w.setStatusBarColor(Color.TRANSPARENT);
    w.setNavigationBarColor(Color.TRANSPARENT);
    w.setNavigationBarContrastEnforced(false);
    w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    bridge = new NeonBridge(this);
    show();
  }

  @SuppressLint("SetJavaScriptEnabled")
  private void show() {
    web = new WebView(this);
    web.setBackgroundColor(Color.BLACK);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.setVerticalScrollBarEnabled(false);
    web.setHapticFeedbackEnabled(true);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    s.setTextZoom(100);
    web.addJavascriptInterface(bridge, "Bridge");
    web.setWebViewClient(new WebViewClient() {
      // The page can only ever load this app's own files, never the internet
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        return bridge.serve(r.getUrl());
      }

      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }

      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
        if (v == web) {
          ((ViewGroup) v.getParent()).removeView(v);
          v.destroy();
          show();
        }
        return true;
      }
    });
    web.setOnApplyWindowInsetsListener((v, in) -> {
      float density = getResources().getDisplayMetrics().density;
      top = in.getSystemWindowInsetTop() / density;
      bottom = in.getSystemWindowInsetBottom() / density;
      return in;
    });
    setContentView(web);
    web.loadUrl("https://" + HOST + "/index.html");
  }

  void js(String code) { web.evaluateJavascript(code, null); }

  @Override protected void onResume() {
    super.onResume();
    web.onResume();
    js("window.neon&&neon.resume()");
  }

  @Override protected void onPause() { web.onPause(); super.onPause(); }

  /** The Home button, pressed while this screen is already open. */
  @Override protected void onNewIntent(Intent i) {
    super.onNewIntent(i);
    js("window.neon&&neon.home()");
  }

  @Override public void onBackPressed() { js("window.neon&&neon.back()"); }

  @Override protected void onDestroy() {
    if (newest == this) newest = null;
    bridge.close();
    web.destroy();
    super.onDestroy();
  }

  void askToBeHome() {
    RoleManager roles = getSystemService(RoleManager.class);
    if (roles.isRoleAvailable(RoleManager.ROLE_HOME) && !roles.isRoleHeld(RoleManager.ROLE_HOME)) {
      startActivityForResult(roles.createRequestRoleIntent(RoleManager.ROLE_HOME), 1);
    } else {
      startActivity(new Intent(android.provider.Settings.ACTION_HOME_SETTINGS));
    }
  }

  Bundle growFrom(int x, int y, int w, int h) {
    return ActivityOptions.makeScaleUpAnimation(web, x, y, w, h).toBundle();
  }
}
