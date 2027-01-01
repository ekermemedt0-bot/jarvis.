package com.example.jarvis;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.app.UiAutomation;
import android.content.Context;
import android.content.Intent;
import android.media.MediaPlayer;
import android.os.ParcelFileDescriptor;
import androidx.test.core.app.ActivityScenario;
import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import com.anthropic.core.ObjectMappers;
import com.anthropic.models.beta.messages.BetaMessage;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.util.Map;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

/** Checks that run on a real Android system. None of them needs a working API key. */
@RunWith(AndroidJUnit4.class)
public class JarvisTest {
  private final Context app = ApplicationProvider.getApplicationContext();

  /** Otherwise Android's permission question stays on top of the screen for later tests. */
  @Before public void allowMicrophone() throws Exception {
    run(InstrumentationRegistry.getInstrumentation()
            .getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES),
        "pm grant " + app.getPackageName() + " android.permission.RECORD_AUDIO");
  }

  @Test public void screenOpens() {
    try (ActivityScenario<MainActivity> s = ActivityScenario.launch(MainActivity.class)) {
      assertTrue(s.getState() != null);
    }
  }

  @Test public void claudeRejectsABadKeyCleanly() {
    String reply = new Brain("not-a-real-key", null, true, (n, in) -> "").ask("hello");
    assertEquals("Claude didn't accept the API key. Please check it in the Ultron app.", reply);
  }

  @Test public void noInternetIsExplained() {
    String reply = new Brain("x", "https://127.0.0.1:1", true, (n, in) -> "").ask("hello");
    assertEquals("I can't reach Claude. Check your internet connection.", reply);
  }

  @Test public void claudeRepliesCanBeReadOnAndroid() throws Exception {
    BetaMessage m = ObjectMappers.jsonMapper().readValue(
        "{\"id\":\"m\",\"type\":\"message\",\"role\":\"assistant\",\"model\":\"x\","
        + "\"stop_reason\":\"tool_use\",\"content\":[{\"type\":\"tool_use\",\"id\":\"t\","
        + "\"name\":\"volume\",\"input\":{\"action\":\"set\",\"percent\":40}}]}", BetaMessage.class);
    Map<?, ?> in = m.content().get(0).toolUse().get()._input().convert(Map.class);
    assertEquals(40, ((Number) in.get("percent")).intValue());
  }

  @Test public void volumeCanBeSet() throws Exception {
    assertEquals("Media volume is now 100%",
        new Phone(app).run("volume", Map.of("action", "set", "percent", 100)));
  }

  @Test public void appsCanBeFound() throws Exception {
    assertEquals("Opened Ultron", new Phone(app).run("open_app", Map.of("name", "ultron")));
  }

  @Test(expected = IllegalArgumentException.class) public void unknownAppFails() throws Exception {
    new Phone(app).run("open_app", Map.of("name", "no such app zzz"));
  }

  @Test public void screenControlAsksFirstAndKeepsOutOfPasswords() throws Exception {
    UiAutomation shell = InstrumentationRegistry.getInstrumentation()
        .getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES);
    run(shell, "settings put secure enabled_accessibility_services "
        + app.getPackageName() + "/" + Hands.class.getName());
    run(shell, "settings put secure accessibility_enabled 1");
    for (int i = 0; i < 50 && !Hands.isOn(); i++) Thread.sleep(200);
    assertTrue("screen control did not start", Hands.isOn());

    Settings.setApiKey(app, "test");
    Phone phone = new Phone(app);
    try (ActivityScenario<MainActivity> s = ActivityScenario.launch(MainActivity.class)) {
      phone.newRequest();
      assertEquals("Tapped", phone.run("tap", Map.of("text", "Save key")));
      // "Remove" is risky: refused twice for one request, allowed after the user speaks again
      for (int i = 0; i < 2; i++) assertFails("not tapped yet", phone, "tap", "Remove key");
      assertEquals("test", Settings.apiKey(app));
      phone.newRequest();
      assertEquals("Tapped", phone.run("tap", Map.of("text", "Remove key")));
      for (int i = 0; i < 25 && !Settings.apiKey(app).isEmpty(); i++) Thread.sleep(200);
      assertEquals("", Settings.apiKey(app));
      assertEquals("Tapped", phone.run("tap", Map.of("text", "Claude API key")));
      assertFails("passwords", phone, "type_text", "secret");
      assertFails("not on the screen", phone, "tap", "zzz nothing");
    }
    assertEquals("Pressed home", phone.run("press_button", Map.of("button", "home")));
  }

  @Test public void startsListeningAfterTheGreeting() throws Exception {
    Intent service = new Intent(app, WakeService.class);
    try (ActivityScenario<MainActivity> s = ActivityScenario.launch(MainActivity.class)) {
      s.onActivity(a -> a.startForegroundService(service));
      for (int i = 0; i < 300 && !WakeService.state.equals(WakeService.WAITING); i++) {
        Thread.sleep(200);
      }
      assertEquals(WakeService.WAITING, WakeService.state);
      // Still listening a little later, so the microphone really opened
      Thread.sleep(3000);
      assertEquals(WakeService.WAITING, WakeService.state);
    } finally {
      app.stopService(service);
    }
  }

  @Test public void metalVoicePlaysOnAndroid() throws Exception {
    int rate = 24000;
    ByteBuffer wav = ByteBuffer.allocate(44 + rate * 2).order(ByteOrder.LITTLE_ENDIAN);
    wav.put("RIFF".getBytes()).putInt(36 + rate * 2).put("WAVEfmt ".getBytes()).putInt(16)
        .putShort((short) 1).putShort((short) 1).putInt(rate).putInt(rate * 2)
        .putShort((short) 2).putShort((short) 16).put("data".getBytes()).putInt(rate * 2);
    for (int i = 0; i < rate; i++) wav.putShort((short) (9000 * Math.sin(i * 0.05)));
    File f = new File(app.getCacheDir(), "test.wav");
    Files.write(f.toPath(), MetalVoice.convert(wav.array()));
    MediaPlayer p = new MediaPlayer();
    p.setDataSource(f.getPath());
    p.prepare();
    assertEquals(1600, p.getDuration(), 60);
    p.release();
  }

  @Test(expected = IOException.class) public void brokenSoundIsRefused() throws Exception {
    MetalVoice.convert(new byte[10]);
  }

  @Test public void wakeWord() {
    assertTrue(WakeService.isWake("{\"text\" : \"hey all tron\"}"));
    assertTrue(WakeService.isWake("{\"text\" : \"hey tron\"}"));
    assertTrue(!WakeService.isWake("{\"text\" : \"hey [unk]\"}"));
  }

  @Test public void riskyWords() {
    assertTrue(Hands.isRisky("Send message"));
    assertTrue(Hands.isRisky("Deleted items"));
    assertTrue(Hands.isRisky("Sil"));
    assertTrue(Hands.isRisky("INSTALL"));
    assertTrue(Hands.isRisky("SİPARİŞ VER"));
    assertTrue(Hands.isRisky("Satın al"));
    assertTrue(!Hands.isRisky("Settings"));
    assertTrue(!Hands.isRisky("Arama"));
  }

  private static void assertFails(String why, Phone phone, String action, String text) {
    try {
      phone.run(action, Map.of("text", text));
    } catch (Exception e) {
      assertTrue(String.valueOf(e.getMessage()), String.valueOf(e.getMessage()).contains(why));
      return;
    }
    throw new AssertionError(action + " should have failed: " + why);
  }

  private static void run(UiAutomation shell, String command) throws Exception {
    try (InputStream in = new ParcelFileDescriptor.AutoCloseInputStream(
        shell.executeShellCommand(command))) {
      while (in.read() != -1) { }
    }
  }
}
