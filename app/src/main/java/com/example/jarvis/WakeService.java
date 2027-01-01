package com.example.jarvis;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.Bundle;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.widget.Toast;
import java.util.ArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.vosk.Model;
import org.vosk.Recognizer;
import org.vosk.android.RecognitionListener;
import org.vosk.android.SpeechService;
import org.vosk.android.StorageService;

/**
 * Waits for "hey jarvis" offline, then: hear a command, ask Claude, speak the answer, wait again.
 * Only one step uses the microphone or speaker at a time. Everything runs on the main thread
 * except the call to Claude.
 */
public class WakeService extends Service implements RecognitionListener {
  private final Handler handler = new Handler(Looper.getMainLooper());
  private final ExecutorService worker = Executors.newSingleThreadExecutor();
  private Model model;
  private Recognizer recognizer;
  private SpeechService mic;
  private SpeechRecognizer ears;
  private TextToSpeech voice;
  private boolean voiceReady, loading, stopped;
  private Runnable afterSpeech;
  private Brain brain;
  private String brainKey;

  @Override public IBinder onBind(Intent i) { return null; }

  @Override public int onStartCommand(Intent i, int flags, int id) {
    NotificationManager nm = getSystemService(NotificationManager.class);
    nm.createNotificationChannel(new NotificationChannel(
        "jarvis", "Jarvis", NotificationManager.IMPORTANCE_LOW));
    startForeground(1, new Notification.Builder(this, "jarvis")
        .setContentTitle("Jarvis is listening")
        .setSmallIcon(android.R.drawable.ic_btn_speak_now)
        .build());
    if (voice == null) startVoice();
    if (model == null && !loading) {
      loading = true;
      StorageService.unpack(this, "model-en", "model",
          m -> { if (!stopped) { model = m; listen(); } },
          e -> { loading = false; toast("Model failed: " + e.getMessage()); });
    }
    return START_NOT_STICKY;
  }

  // ---- Step 1: wait for the wake word (offline) ----

  private void listen() {
    if (stopped || mic != null) return;
    try {
      recognizer = new Recognizer(model, 16000.0f, "[\"hey jarvis\", \"[unk]\"]");
      mic = new SpeechService(recognizer, 16000.0f);
      mic.startListening(this);
    } catch (Exception e) {
      toast("Microphone failed: " + e.getMessage());
    }
  }

  private void release() {
    if (mic != null) { mic.stop(); mic.shutdown(); mic = null; }
    if (recognizer != null) { recognizer.close(); recognizer = null; }
  }

  private void check(String text) {
    if (mic == null || !text.contains("hey jarvis")) return;
    release();
    if (Settings.apiKey(this).isEmpty() || !SpeechRecognizer.isRecognitionAvailable(this)) {
      openAssistant();
    } else {
      speak("Yes?", this::hearCommand);
    }
  }

  /** Without a Claude key, or speech recognition, use the phone's own assistant. */
  private void openAssistant() {
    try {
      startActivity(new Intent(Intent.ACTION_VOICE_COMMAND)
          .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    } catch (Exception e) {
      toast("No voice assistant found");
    }
    // Give the assistant the microphone, then listen again
    handler.postDelayed(this::listen, 30000);
  }

  // ---- Step 2: hear the command, in the phone's language ----

  private void hearCommand() {
    if (stopped) return;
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
    ears.startListening(new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
        .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
            RecognizerIntent.LANGUAGE_MODEL_FREE_FORM));
  }

  private void closeEars() {
    if (ears != null) { ears.destroy(); ears = null; }
  }

  // ---- Step 3: ask Claude ----

  private void think(String words) {
    String key = Settings.apiKey(this);
    worker.execute(() -> {
      String reply;
      try {
        if (brain == null || !key.equals(brainKey)) {
          brain = new Brain(key, null, new Phone(this));
          brainKey = key;
        }
        reply = brain.ask(words);
      } catch (RuntimeException e) {
        reply = "Something went wrong: " + e.getMessage();
      }
      String answer = reply;
      // If Jarvis asked something back, hear the answer without a new "hey jarvis"
      boolean question = answer.endsWith("?");
      handler.post(() -> speak(answer, question ? this::hearCommand : this::listen));
    });
  }

  // ---- Step 4: speak ----

  private void startVoice() {
    voice = new TextToSpeech(this, status -> voiceReady = status == TextToSpeech.SUCCESS);
    voice.setOnUtteranceProgressListener(new UtteranceProgressListener() {
      @Override public void onStart(String id) { }
      @Override public void onDone(String id) { handler.post(WakeService.this::spoken); }
      @Override public void onError(String id) { handler.post(WakeService.this::spoken); }
    });
  }

  private void speak(String text, Runnable then) {
    if (stopped) return;
    afterSpeech = then;
    int max = TextToSpeech.getMaxSpeechInputLength() - 1;
    String part = text.length() > max ? text.substring(0, max) : text;
    if (!voiceReady
        || voice.speak(part, TextToSpeech.QUEUE_FLUSH, null, "jarvis") != TextToSpeech.SUCCESS) {
      toast(text);
      spoken();
    }
  }

  private void spoken() {
    Runnable next = afterSpeech;
    afterSpeech = null;
    if (next != null && !stopped) next.run();
  }

  private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

  @Override public void onPartialResult(String s) { check(s); }
  @Override public void onResult(String s) { check(s); }
  @Override public void onFinalResult(String s) { }
  @Override public void onError(Exception e) { toast("Error: " + e.getMessage()); }
  @Override public void onTimeout() { }

  @Override public void onDestroy() {
    stopped = true;
    handler.removeCallbacksAndMessages(null);
    worker.shutdownNow();
    release();
    closeEars();
    if (voice != null) voice.shutdown();
    super.onDestroy();
  }
}
