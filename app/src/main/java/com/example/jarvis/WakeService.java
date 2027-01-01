package com.example.jarvis;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.media.MediaPlayer;
import android.os.Bundle;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import android.util.Log;
import android.widget.Toast;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Pattern;
import org.vosk.Model;
import org.vosk.Recognizer;
import org.vosk.android.RecognitionListener;
import org.vosk.android.SpeechService;
import org.vosk.android.StorageService;

/**
 * Waits for "hey ultron" offline, then: hear a command, ask Claude, speak the answer, wait again.
 * Only one step uses the microphone or speaker at a time. Everything runs on the main thread
 * except the call to Claude.
 */
public class WakeService extends Service implements RecognitionListener {
  /** Male British voices in Google's speech engine; other engines use their default British one. */
  private static final String[] MALE_BRITISH = {"en-gb-x-rjs", "en-gb-x-gbd", "en-gb-x-gbb"};

  static final String WAITING = "Listening. Say \"hey ultron\".";
  /**
   * "Ultron" is not in the speech model's dictionary, so listen for how the model hears it.
   */
  private static final String WAKE_GRAMMAR = "[\"hey all tron\", \"hey ultra on\", "
      + "\"hey old tron\", \"hey ultra tron\", \"hey tron\", \"[unk]\"]";
  private static final Pattern WAKE =
      Pattern.compile("hey (all tron|ultra on|old tron|ultra tron|tron)");

  /** What Ultron is doing now, shown in the app and the notification. */
  static volatile String state = "Stopped.";

  private final Handler handler = new Handler(Looper.getMainLooper());
  private final ExecutorService worker = Executors.newSingleThreadExecutor();
  private Model model;
  private Recognizer recognizer;
  private SpeechService mic;
  private SpeechRecognizer ears;
  private TextToSpeech voice;
  private boolean voiceReady, voiceStarted, greeted, loading, stopped;
  private Boolean voiceIsBritish;
  private Runnable afterSpeech;
  private int speechId;
  private String speechText;
  private MediaPlayer player;
  private enum Step { MAKING, PLAYING, ALOUD }
  private Step step = Step.ALOUD;
  private Brain brain;
  private String brainKey;

  @Override public IBinder onBind(Intent i) { return null; }

  @Override public int onStartCommand(Intent i, int flags, int id) {
    NotificationManager nm = getSystemService(NotificationManager.class);
    nm.createNotificationChannel(new NotificationChannel(
        "ultron", "Ultron", NotificationManager.IMPORTANCE_LOW));
    if (model == null) state = "Starting...";
    startForeground(1, notification());
    if (voice == null) startVoice();
    if (model == null && !loading) {
      loading = true;
      StorageService.unpack(this, "model-en", "model",
          m -> { if (!stopped) { model = m; greet(); } },
          e -> { loading = false; show("The speech model failed to load."); toast("Model failed: " + e.getMessage()); });
    }
    return START_NOT_STICKY;
  }

  private Notification notification() {
    return new Notification.Builder(this, "ultron")
        .setContentTitle("Ultron")
        .setContentText(state)
        .setOnlyAlertOnce(true)
        .setSmallIcon(android.R.drawable.ic_btn_speak_now)
        .build();
  }

  private void show(String now) {
    if (stopped) return;
    state = now;
    getSystemService(NotificationManager.class).notify(1, notification());
  }

  /** Once both the speech model and the voice have loaded, say so and start waiting. */
  private void greet() {
    if (model == null || !voiceStarted || greeted) return;
    greeted = true;
    speak("Sir, I'm ready.", this::listen);
  }

  // ---- Step 1: wait for the wake word (offline) ----

  private void listen() {
    if (stopped || mic != null) return;
    try {
      recognizer = new Recognizer(model, 16000.0f, WAKE_GRAMMAR);
      mic = new SpeechService(recognizer, 16000.0f);
      mic.startListening(this);
      show(WAITING);
    } catch (Exception e) {
      retryMic(e);
    }
  }

  /** Another app may be holding the microphone, so keep trying. */
  private void retryMic(Exception e) {
    release();
    show("Microphone problem, trying again: " + e.getMessage());
    handler.postDelayed(this::listen, 2000);
  }

  private void release() {
    if (mic != null) { mic.stop(); mic.shutdown(); mic = null; }
    if (recognizer != null) { recognizer.close(); recognizer = null; }
  }

  static boolean isWake(String heard) { return WAKE.matcher(heard).find(); }

  private void check(String text) {
    if (mic == null || !isWake(text)) return;
    release();
    if (Settings.apiKey(this).isEmpty() || !SpeechRecognizer.isRecognitionAvailable(this)) {
      openAssistant();
    } else {
      speak("Yes, sir?", this::hearCommand);
    }
  }

  /** Without a Claude key, or speech recognition, use the phone's own assistant. */
  private void openAssistant() {
    show(Settings.apiKey(this).isEmpty()
        ? "No Claude key saved, so your phone's assistant has the microphone for 30 seconds."
        : "This phone has no speech recognition, so its assistant was opened.");
    try {
      startActivity(new Intent(Intent.ACTION_VOICE_COMMAND)
          .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    } catch (Exception e) {
      toast("No voice assistant found");
    }
    // Give the assistant the microphone, then listen again
    handler.postDelayed(this::listen, 30000);
  }

  // ---- Step 2: hear the command ----

  private void hearCommand() {
    if (stopped) return;
    show("Listening to your question...");
    ears = SpeechRecognizer.createSpeechRecognizer(this);
    ears.setRecognitionListener(new android.speech.RecognitionListener() {
      @Override public void onResults(Bundle b) {
        if (ears == null) return;
        closeEars();
        ArrayList<String> heard = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        if (heard == null || heard.isEmpty() || heard.get(0).trim().isEmpty()) listen();
        else think(heard.get(0));
      }
      @Override public void onError(int error) {
        if (ears == null) return;
        closeEars();
        if (error == SpeechRecognizer.ERROR_NO_MATCH
            || error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
          listen();
        } else {
          speak("Speech recognition failed, error " + error, WakeService.this::listen);
        }
      }
      @Override public void onReadyForSpeech(Bundle b) { }
      @Override public void onBeginningOfSpeech() { }
      @Override public void onRmsChanged(float v) { }
      @Override public void onBufferReceived(byte[] b) { }
      @Override public void onEndOfSpeech() { }
      @Override public void onPartialResults(Bundle b) { }
      @Override public void onEvent(int type, Bundle b) { }
    });
    Intent request = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
            RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
    if (Settings.britishVoice(this) && !Locale.getDefault().getLanguage().equals("en")) {
      request.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US");
    }
    ears.startListening(request);
  }

  private void closeEars() {
    if (ears != null) { ears.destroy(); ears = null; }
  }

  // ---- Step 3: ask Claude ----

  private void think(String words) {
    show("Thinking about: " + words);
    String key = Settings.apiKey(this);
    worker.execute(() -> {
      String reply;
      try {
        if (brain == null || !key.equals(brainKey)) {
          brain = new Brain(key, null,
              getResources().getBoolean(R.bool.screen_control), new Phone(this));
          brainKey = key;
        }
        reply = brain.ask(words);
      } catch (RuntimeException e) {
        reply = "Something went wrong: " + e.getMessage();
      }
      String answer = reply;
      // If Ultron asked something back, hear the answer without a new "hey ultron"
      boolean question = answer.endsWith("?");
      handler.post(() -> speak(answer, question ? this::hearCommand : this::listen));
    });
  }

  // ---- Step 4: speak ----

  private void startVoice() {
    voice = new TextToSpeech(this, status -> {
      voiceReady = status == TextToSpeech.SUCCESS;
      voiceStarted = true;
      greet();
    });
    voice.setOnUtteranceProgressListener(new UtteranceProgressListener() {
      @Override public void onStart(String id) { }
      @Override public void onDone(String id) { handler.post(() -> engineDone(id)); }
      @Override public void onError(String id) { handler.post(() -> engineDone(id)); }
    });
  }

  /** Picks a deep British voice if the phone has one, or the phone's own language. */
  private void chooseVoice() {
    boolean british = Settings.britishVoice(this);
    if (!voiceReady || (voiceIsBritish != null && voiceIsBritish == british)) return;
    voiceIsBritish = british;
    voice.setLanguage(british ? Locale.UK : Locale.getDefault());
    voice.setPitch(0.7f);
    voice.setSpeechRate(0.92f);
    Set<Voice> all = british ? voice.getVoices() : null;
    if (all == null) return;
    for (String male : MALE_BRITISH) {
      for (Voice v : all) {
        if (v.getName().startsWith(male) && !v.isNetworkConnectionRequired()
            && !v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED)
            && voice.setVoice(v) == TextToSpeech.SUCCESS) {
          return;
        }
      }
    }
  }

  private void speak(String text, Runnable then) {
    if (stopped) return;
    chooseVoice();
    afterSpeech = then;
    String id = String.valueOf(++speechId);
    show("Speaking: " + text);
    int max = TextToSpeech.getMaxSpeechInputLength() - 1;
    String part = text.length() > max ? text.substring(0, max) : text;
    speechText = part;
    // The phone's voice goes to a file first, so that it can be made metallic before playing
    plain().delete();
    step = Step.MAKING;
    if (voiceReady
        && voice.synthesizeToFile(part, new Bundle(), plain(), id) == TextToSpeech.SUCCESS) {
      handler.postDelayed(() -> checkSpeech(id), 2000);
    } else {
      speakPlainly(id);
    }
  }

  private File plain() { return new File(getCacheDir(), "plain.wav"); }

  /** The phone's speech engine has finished either making the file or speaking aloud. */
  private void engineDone(String id) {
    if (stopped || !id.equals(String.valueOf(speechId))) return;
    if (step == Step.ALOUD) { spoken(id); return; }
    if (step != Step.MAKING) return;
    step = Step.PLAYING;
    File metal = new File(getCacheDir(), "metal.wav");
    worker.execute(() -> {
      boolean made = false;
      try {
        Files.write(metal.toPath(), MetalVoice.convert(Files.readAllBytes(plain().toPath())));
        made = true;
      } catch (IOException | RuntimeException e) {
        Log.w("Ultron", "Using the plain voice", e);
      }
      boolean ok = made;
      handler.post(() -> { if (ok) play(metal, id); else speakPlainly(id); });
    });
  }

  private void play(File sound, String id) {
    if (stopped || !id.equals(String.valueOf(speechId))) return;
    stopPlayer();
    try {
      player = new MediaPlayer();
      player.setDataSource(sound.getPath());
      player.setOnCompletionListener(p -> { stopPlayer(); spoken(id); });
      player.setOnErrorListener((p, what, extra) -> { stopPlayer(); speakPlainly(id); return true; });
      player.prepare();
      player.start();
    } catch (IOException | RuntimeException e) {
      stopPlayer();
      speakPlainly(id);
    }
  }

  private void stopPlayer() {
    if (player != null) { player.release(); player = null; }
  }

  /** Without the metal effect, for when it can't be made. */
  private void speakPlainly(String id) {
    if (stopped || !id.equals(String.valueOf(speechId))) return;
    step = Step.ALOUD;
    if (!voiceReady || voice.speak(speechText, TextToSpeech.QUEUE_FLUSH, null, id)
        != TextToSpeech.SUCCESS) {
      toast(speechText);
      spoken(id);
    } else {
      handler.postDelayed(() -> checkSpeech(id), 2000);
    }
  }

  /** Some phones never report that speech ended. Without this Ultron would wait forever. */
  private void checkSpeech(String id) {
    if (stopped || afterSpeech == null || !id.equals(String.valueOf(speechId))) return;
    if (step == Step.PLAYING) return; // the player reports its own end
    if (voice.isSpeaking()) handler.postDelayed(() -> checkSpeech(id), 500);
    else engineDone(id);
  }

  private void spoken(String id) {
    if (!id.equals(String.valueOf(speechId))) return;
    Runnable next = afterSpeech;
    afterSpeech = null;
    if (next != null && !stopped) next.run();
  }

  private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

  @Override public void onPartialResult(String s) { /* half-heard words match too easily */ }
  @Override public void onResult(String s) { check(s); }
  @Override public void onFinalResult(String s) { }
  @Override public void onError(Exception e) { if (!stopped) retryMic(e); }
  @Override public void onTimeout() { }

  @Override public void onDestroy() {
    stopped = true;
    state = "Stopped.";
    handler.removeCallbacksAndMessages(null);
    worker.shutdownNow();
    release();
    closeEars();
    stopPlayer();
    if (voice != null) voice.shutdown();
    super.onDestroy();
  }
}
