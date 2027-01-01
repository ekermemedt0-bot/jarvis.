package com.example.jarvis;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.app.Instrumentation;
import android.content.Context;
import android.content.Intent;
import android.media.AudioManager;
import android.os.ParcelFileDescriptor;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.FileInputStream;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

/** Runs the real home screen page against the real phone. */
@RunWith(AndroidJUnit4.class)
public class NeonTest {
  private final Instrumentation test = InstrumentationRegistry.getInstrumentation();
  private final Context phone = test.getTargetContext();
  private NeonActivity screen;

  @Before public void open() throws Exception {
    String listener = phone.getPackageName() + "/com.example.jarvis.Notes";
    shell("cmd notification allow_listener " + listener);
    shell("appops set " + phone.getPackageName() + " WRITE_SETTINGS allow");
    screen = (NeonActivity) test.startActivitySync(
        new Intent(phone, NeonActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    waitFor("window.neonReady===true");
    js("go('home')");
  }

  @After public void close() { screen.finish(); }

  @Test public void showsInstalledAppsWithIcons() throws Exception {
    waitFor("document.querySelectorAll('#all .app').length>5");
    waitFor("document.querySelectorAll('#dock .app').length>0");
    js("go('drawer')");
    waitFor("[...document.querySelectorAll('#all img')].some(i=>i.naturalWidth==168)");
  }

  @Test public void homeScreenIsFilledIn() throws Exception {
    waitFor("getComputedStyle(os).opacity=='1'&&getComputedStyle($('.home')).opacity=='1'");
    waitFor("/^\\d\\d$/.test($('.home .hh').textContent)&&/%/.test($('.pct').textContent)&&$('#jst').textContent");
    waitFor("$$('#pins .app').length>3&&$$('#dock .app').length>1");
  }

  @Test public void opensAnApp() throws Exception {
    js("launch(apps.find(a=>a.p=='com.android.settings').id,document.querySelector('#dock'))");
    long end = System.currentTimeMillis() + 15000;
    while (System.currentTimeMillis() < end) {
      if (shell("dumpsys activity activities").matches("(?s).*ResumedActivity[^\\n]*com\\.android\\.settings.*")) return;
      Thread.sleep(300);
    }
    throw new AssertionError("Settings did not open");
  }

  @Test public void controlsThePhone() throws Exception {
    AudioManager audio = phone.getSystemService(AudioManager.class);
    js("Bridge.slide('vol',100)");
    assertEquals(audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC), audio.getStreamVolume(AudioManager.STREAM_MUSIC));
    js("Bridge.slide('bri',50)");
    waitFor("JSON.parse(Bridge.state()).bri==50");
  }

  @Test public void showsAndDismissesNotifications() throws Exception {
    waitFor("JSON.parse(Bridge.state()).canNotes");
    shell("cmd notification post -t Hello neon <b>there</b>");
    waitFor("JSON.parse(Bridge.notes()).some(n=>n.h=='Hello')");
    js("go('notes')");
    waitFor("[...document.querySelectorAll('#list .nc')].some(c=>c.textContent.includes('Hello'))");
    js("Bridge.dismiss(JSON.parse(Bridge.notes()).find(n=>n.h=='Hello').k)");
    waitFor("!JSON.parse(Bridge.notes()).some(n=>n.h=='Hello')");
  }

  @Test public void cannotReachTheInternet() throws Exception {
    js("window.got='';fetch('https://example.com/',{mode:'no-cors'}).then(()=>got='open',()=>got='blocked')");
    waitFor("got!=''");
    assertEquals("\"blocked\"", js("got"));
  }

  private void waitFor(String condition) throws Exception {
    long end = System.currentTimeMillis() + 20000;
    String last = "";
    while (System.currentTimeMillis() < end) {
      last = js("(()=>{try{return !!(" + condition + ")}catch(e){return String(e)}})()");
      if (last.equals("true")) return;
      Thread.sleep(200);
    }
    throw new AssertionError("Never true: " + condition + " (" + last + ")");
  }

  private String js(String code) throws Exception {
    CountDownLatch done = new CountDownLatch(1);
    String[] out = new String[1];
    test.runOnMainSync(() -> screen.web.evaluateJavascript(code, r -> { out[0] = r; done.countDown(); }));
    assertTrue("The page did not answer", done.await(15, TimeUnit.SECONDS));
    return String.valueOf(out[0]);
  }

  private String shell(String command) throws Exception {
    try (ParcelFileDescriptor p = test.getUiAutomation().executeShellCommand(command);
         FileInputStream in = new FileInputStream(p.getFileDescriptor())) {
      return new String(in.readAllBytes());
    }
  }
}
