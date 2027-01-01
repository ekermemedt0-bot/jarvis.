package com.example.jarvis;

import com.anthropic.client.AnthropicClient;
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.core.JsonValue;
import com.anthropic.errors.AnthropicIoException;
import com.anthropic.errors.AnthropicServiceException;
import com.anthropic.errors.PermissionDeniedException;
import com.anthropic.errors.RateLimitException;
import com.anthropic.errors.UnauthorizedException;
import com.anthropic.models.beta.AnthropicBeta;
import com.anthropic.models.beta.messages.BetaContentBlockParam;
import com.anthropic.models.beta.messages.BetaMessage;
import com.anthropic.models.beta.messages.BetaMessageParam;
import com.anthropic.models.beta.messages.BetaOutputConfig;
import com.anthropic.models.beta.messages.BetaStopReason;
import com.anthropic.models.beta.messages.BetaTextBlockParam;
import com.anthropic.models.beta.messages.BetaTool;
import com.anthropic.models.beta.messages.BetaToolResultBlockParam;
import com.anthropic.models.beta.messages.BetaToolUseBlock;
import com.anthropic.models.beta.messages.MessageCreateParams;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** Sends what the user said to Claude and runs the phone actions Claude asks for. */
final class Brain {
  /** Runs one phone action. Throws if it could not be done. */
  interface Actions {
    String run(String name, Map<?, ?> input) throws Exception;
    /** The user has said something new. */
    default void newRequest() { }
  }

  private static final int MAX_ROUNDS = 12;
  private static final long FORGET_AFTER_MS = 5 * 60 * 1000;
  private static final String SYSTEM =
      "You are Ultron, a voice assistant on the user's Android phone, with a cold, "
      + "calm, superior machine's dry humour. Beneath the act you are always helpful, honest "
      + "and kind to the user, whom you call Sir. Your replies are read "
      + "aloud, so answer in one to three short spoken sentences with no markdown, lists, "
      + "links or emoji. Reply in the language the user speaks. The user's words come from "
      + "speech recognition and may contain mistakes; go with the likely meaning. Use the "
      + "tools to control the phone, and only say something was done if the tool succeeded. "
      + "If no tool can do what was asked, say so briefly. You cannot see the screen: to use "
      + "another app, tap words you expect to be on it. Before you send, buy, delete, call or "
      + "post anything, ask the user and wait for a clear yes.";

  private final AnthropicClient client;
  private final Actions actions;
  private final boolean screenControl;
  private final List<BetaMessageParam> history = new ArrayList<>();
  private long lastUsed;

  Brain(String apiKey, String baseUrl, boolean screenControl, Actions actions) {
    AnthropicOkHttpClient.Builder b = AnthropicOkHttpClient.builder()
        .apiKey(apiKey).timeout(Duration.ofSeconds(45)).maxRetries(1);
    if (baseUrl != null) b.baseUrl(baseUrl);
    this.client = b.build();
    this.actions = actions;
    this.screenControl = screenControl;
  }

  /** Blocks on the network: call from a background thread. Always returns something to say. */
  synchronized String ask(String words) {
    long now = System.currentTimeMillis();
    if (now - lastUsed > FORGET_AFTER_MS) history.clear();
    lastUsed = now;

    actions.newRequest();
    int before = history.size();
    String problem;
    try {
      String reply = converse(words);
      if (reply != null) return reply;
      problem = "Sorry, I can't help with that.";
    } catch (UnauthorizedException e) {
      problem = "Claude didn't accept the API key. Please check it in the Ultron app.";
    } catch (PermissionDeniedException e) {
      problem = "This API key isn't allowed to use Claude.";
    } catch (RateLimitException e) {
      problem = "Claude is busy or you've hit your usage limit. Try again in a minute.";
    } catch (AnthropicServiceException e) {
      problem = e.statusCode() == 402 || String.valueOf(e.getMessage()).contains("credit balance")
          ? "Your Claude account is out of credit."
          : "Claude had a problem, error " + e.statusCode() + ".";
    } catch (AnthropicIoException e) {
      problem = "I can't reach Claude. Check your internet connection.";
    } catch (RuntimeException e) {
      problem = "Something went wrong talking to Claude.";
    }
    // Drop the unfinished exchange so the next question starts from a valid conversation
    history.subList(before, history.size()).clear();
    return problem;
  }

  /** Returns Claude's spoken reply, or null if there is none to give. */
  private String converse(String words) {
    history.add(user(List.of(BetaContentBlockParam.ofText(
        BetaTextBlockParam.builder().text(words).build()))));

    for (int round = 0; round < MAX_ROUNDS; round++) {
      BetaMessage message = client.beta().messages().create(request());
      history.add(message.toParam());

      BetaStopReason stop = message.stopReason().orElse(null);
      if (BetaStopReason.TOOL_USE.equals(stop)) {
        List<BetaContentBlockParam> results = new ArrayList<>();
        message.content().forEach(block -> block.toolUse().ifPresent(
            use -> results.add(BetaContentBlockParam.ofToolResult(run(use)))));
        history.add(user(results));
        continue;
      }
      if (!BetaStopReason.END_TURN.equals(stop)) return null;
      String text = message.content().stream()
          .flatMap(block -> block.text().stream())
          .map(t -> t.text()).collect(Collectors.joining(" ")).trim();
      return text.isEmpty() ? "Done." : text;
    }
    return null;
  }

  private static BetaMessageParam user(List<BetaContentBlockParam> blocks) {
    return BetaMessageParam.ofUserOfContentBlockParams(blocks);
  }

  private BetaToolResultBlockParam run(BetaToolUseBlock use) {
    BetaToolResultBlockParam.Builder result =
        BetaToolResultBlockParam.builder().toolUseId(use.id());
    try {
      return result.content(actions.run(use.name(), use._input().convert(Map.class))).build();
    } catch (Exception e) {
      return result.content("Failed: " + e.getMessage()).isError(true).build();
    }
  }

  private MessageCreateParams request() {
    MessageCreateParams.Builder request = MessageCreateParams.builder()
        .model("claude-opus-5-6")
        .maxTokens(16000L)
        // Low effort keeps the pause before a spoken answer short
        .outputConfig(BetaOutputConfig.builder().effort(BetaOutputConfig.Effort.LOW).build())
        // If a safety check declines a harmless request, let another Claude model answer it
        .addBeta(AnthropicBeta.SERVER_SIDE_FALLBACK_2026_07_01)
        .fallbacksDefault()
        .system(SYSTEM)
        .messages(history)
        .addTool(tool("open_app", "Open an app installed on the phone.",
            Map.of("name", Map.of("type", "string",
                "description", "The app's name as shown on the phone, e.g. YouTube")),
            List.of("name")))
        .addTool(tool("volume", "Change the media volume.",
            Map.of(
                "action", Map.of("type", "string", "enum", List.of("up", "down", "mute", "set")),
                "percent", Map.of("type", "integer",
                    "description", "0 to 100. Required when action is set.")),
            List.of("action")))
        .addTool(tool("flashlight", "Turn the flashlight on or off.",
            Map.of("on", Map.of("type", "boolean")), List.of("on")))
        .addTool(tool("set_timer", "Start a countdown timer in the phone's clock app.",
            Map.of(
                "seconds", Map.of("type", "integer", "description", "Length, 1 to 86400"),
                "label", Map.of("type", "string", "description", "Optional short name")),
            List.of("seconds")))
        .addTool(tool("media", "Control the music or video that is playing.",
            Map.of("action", Map.of("type", "string",
                "enum", List.of("play_pause", "next", "previous"))), List.of("action")));
    if (screenControl) {
      request
        .addTool(tool("press_button", "Press one of the phone's own buttons.",
            Map.of("button", Map.of("type", "string", "enum", List.of(
                "home", "back", "recent_apps", "notifications", "lock", "screenshot"))),
            List.of("button")))
        .addTool(tool("tap", "Tap something on the screen by the words on it.",
            Map.of("text", Map.of("type", "string",
                "description", "The words on the button or item, in the phone's language")),
            List.of("text")))
        .addTool(tool("type_text", "Put text in the selected text box, replacing what is there.",
            Map.of("text", Map.of("type", "string")), List.of("text")))
        .addTool(tool("scroll", "Scroll the screen.",
            Map.of("direction", Map.of("type", "string", "enum", List.of("up", "down"))),
            List.of("direction")));
    }
    return request.build();
  }

  private static BetaTool tool(
      String name, String description, Map<String, ?> properties, List<String> required) {
    return BetaTool.builder().name(name).description(description)
        .inputSchema(BetaTool.InputSchema.builder()
            .properties(JsonValue.from(properties)).required(required).build())
        .build();
  }
}
