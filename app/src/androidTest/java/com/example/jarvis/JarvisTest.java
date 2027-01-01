package com.example.jarvis;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.content.Context;
import androidx.test.core.app.ActivityScenario;
import androidx.test.core.app.ApplicationProvider;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import com.anthropic.core.ObjectMappers;
import com.anthropic.models.beta.messages.BetaMessage;
import java.util.Map;
import org.junit.Test;
import org.junit.runner.RunWith;

/** Checks that run on a real Android system. None of them needs a working API key. */
@RunWith(AndroidJUnit4.class)
public class JarvisTest {
  private final Context app = ApplicationProvider.getApplicationContext();

  @Test public void screenOpens() {
    try (ActivityScenario<MainActivity> s = ActivityScenario.launch(MainActivity.class)) {
      assertTrue(s.getState() != null);
    }
  }

  @Test public void claudeRejectsABadKeyCleanly() {
    String reply = new Brain("not-a-real-key", null, (n, in) -> "").ask("hello");
    assertEquals("Claude didn't accept the API key. Please check it in the Jarvis app.", reply);
  }

  @Test public void noInternetIsExplained() {
    String reply = new Brain("x", "https://127.0.0.1:1", (n, in) -> "").ask("hello");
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
    assertEquals("Opened Jarvis", new Phone(app).run("open_app", Map.of("name", "jarvis")));
  }

  @Test(expected = IllegalArgumentException.class) public void unknownAppFails() throws Exception {
    new Phone(app).run("open_app", Map.of("name", "no such app zzz"));
  }
}
