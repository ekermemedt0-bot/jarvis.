package com.example.jarvis;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;

/** Turns ordinary speech in a 16-bit WAV file into a deep, metallic machine voice. */
final class MetalVoice {
  static byte[] convert(byte[] wav) throws IOException { return convert(wav, DARK); }

  static byte[] convert(byte[] wav, Style style) throws IOException {
    ByteBuffer in = ByteBuffer.wrap(wav).order(ByteOrder.LITTLE_ENDIAN);
    if (wav.length < 44 || !tag(wav, 0).equals("RIFF")) throw new IOException("not a WAV file");
    int rate = 0, channels = 0, bits = 0, start = -1, size = 0;
    for (int at = 12; at + 8 <= wav.length && start < 0; ) {
      String name = tag(wav, at);
      int length = in.getInt(at + 4);
      if (name.equals("fmt ")) {
        channels = in.getShort(at + 10);
        rate = in.getInt(at + 12);
        bits = in.getShort(at + 22);
      } else if (name.equals("data")) {
        start = at + 8;
        // Some engines leave the length empty or wrong, so trust the real file size
        size = length <= 0 || length > wav.length - start ? wav.length - start : length;
      }
      if (length < 0) break;
      at += 8 + length + (length & 1);
    }
    if (start < 0 || rate <= 0 || channels < 1 || bits != 16) {
      throw new IOException("unsupported WAV format");
    }
    float[] voice = new float[size / 2 / channels];
    for (int i = 0; i < voice.length; i++) {
      voice[i] = in.getShort(start + i * 2 * channels) / 32768f;
    }
    return write(effect(voice, rate, style), rate);
  }

  /** How strong each part of the machine sound is. */
  static final class Style {
    final double main, giant;
    final float giantLevel, metal, hum, hall, grit;
    final int humHz;

    Style(double main, double giant, float giantLevel, float metal, float hum, int humHz,
        float hall, float grit) {
      this.main = main; this.giant = giant; this.giantLevel = giantLevel; this.metal = metal;
      this.hum = hum; this.humHz = humHz; this.hall = hall; this.grit = grit;
    }
  }

  static final Style DARK = new Style(0.90, 0.68, 0.45f, 0.35f, 0.20f, 45, 0.16f, 1.8f);
  static final Style GIANT = new Style(0.82, 0.55, 0.80f, 0.25f, 0.15f, 35, 0.30f, 2.0f);
  static final Style MACHINE = new Style(0.92, 0.75, 0.35f, 0.60f, 0.50f, 70, 0.10f, 2.6f);

  static float[] effect(float[] voice, int rate, Style style) {
    int n = voice.length + rate * 6 / 10; // room for the hall to fade
    float[] main = lower(voice, n, rate, style.main);
    float[] giant = lower(voice, n, rate, style.giant);
    float[] out = new float[n];
    int combA = rate * 5 / 1000, combB = rate * 8 / 1000;
    float[] a = new float[n], b = new float[n];
    float low = 0, bass = (float) (1 - Math.exp(-2 * Math.PI * 200 / rate));
    for (int i = 0; i < n; i++) {
      float v = main[i];
      // Short echoes inside a metal shell
      a[i] = v + (i >= combA ? 0.6f * a[i - combA] : 0);
      b[i] = v - (i >= combB ? 0.5f * b[i - combB] : 0);
      float body = v + style.giantLevel * giant[i];
      low += bass * (body - low);
      float mix = body + style.metal * 0.5f * (a[i] + b[i]) + 0.5f * low
          + style.hum * v * (float) Math.sin(2 * Math.PI * style.humHz * i / rate);
      out[i] = (float) Math.tanh(style.grit * 0.6 * mix);
    }
    addHall(out, rate, style.hall);
    float peak = 0.05f;
    for (float v : out) peak = Math.max(peak, Math.abs(v));
    for (int i = 0; i < n; i++) out[i] *= 0.92f / peak;
    return out;
  }

  /** Lowers the pitch without slowing the words, by blending two moving read points. */
  private static float[] lower(float[] s, int n, int rate, double ratio) {
    float[] out = new float[n];
    double window = rate * 0.045, phase = 0;
    for (int i = 0; i < n; i++) {
      phase = (phase + (1 - ratio) / window) % 1;
      double other = (phase + 0.5) % 1;
      float mix = (float) (0.5 - 0.5 * Math.cos(2 * Math.PI * phase));
      out[i] = mix * at(s, i - phase * window) + (1 - mix) * at(s, i - other * window);
    }
    return out;
  }

  private static void addHall(float[] s, int rate, float level) {
    double[] seconds = {0.0297, 0.0371, 0.0411, 0.0437};
    float[] wet = new float[s.length];
    for (double d : seconds) {
      int gap = (int) (d * rate);
      float[] c = new float[s.length];
      for (int i = 0; i < s.length; i++) {
        c[i] = s[i] + (i >= gap ? 0.7f * c[i - gap] : 0);
        if (i >= gap) wet[i] += 0.5f * c[i - gap];
      }
    }
    for (int i = 0; i < s.length; i++) s[i] += level * wet[i];
  }

  private static float at(float[] s, double where) {
    int i = (int) Math.floor(where);
    if (i < 0 || i + 1 >= s.length) return 0;
    float part = (float) (where - i);
    return s[i] * (1 - part) + s[i + 1] * part;
  }

  private static byte[] write(float[] s, int rate) {
    ByteBuffer b = ByteBuffer.allocate(44 + s.length * 2).order(ByteOrder.LITTLE_ENDIAN);
    b.put("RIFF".getBytes(StandardCharsets.US_ASCII)).putInt(36 + s.length * 2);
    b.put("WAVEfmt ".getBytes(StandardCharsets.US_ASCII)).putInt(16);
    b.putShort((short) 1).putShort((short) 1).putInt(rate).putInt(rate * 2);
    b.putShort((short) 2).putShort((short) 16);
    b.put("data".getBytes(StandardCharsets.US_ASCII)).putInt(s.length * 2);
    for (float v : s) b.putShort((short) (v * 32767));
    return b.array();
  }

  private static String tag(byte[] b, int at) {
    return new String(b, at, 4, StandardCharsets.US_ASCII);
  }

  private MetalVoice() {}
}
