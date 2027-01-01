package com.example.jarvis;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;

/** Turns ordinary speech in a 16-bit WAV file into a deep, metallic machine voice. */
final class MetalVoice {
  static byte[] convert(byte[] wav) throws IOException {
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
    return write(effect(voice, rate), rate);
  }

  static float[] effect(float[] voice, int rate) {
    float[] out = new float[voice.length + rate / 4]; // room for the ring to fade
    int combA = rate * 7 / 1000, combB = rate * 11 / 1000;
    float[] a = new float[out.length], b = new float[out.length];
    float low = 0, bass = (float) (1 - Math.exp(-2 * Math.PI * 220 / rate));
    float peak = 1e-6f;
    for (int i = 0; i < out.length; i++) {
      float dry = i < voice.length ? voice[i] : 0;
      // A second copy whose delay drifts makes it sound like two voices speaking as one
      double delay = rate * (0.014 + 0.004 * Math.sin(2 * Math.PI * 0.9 * i / rate));
      float twin = at(voice, i - delay);
      // Short echoes inside a metal shell
      a[i] = dry + (i >= combA ? 0.5f * a[i - combA] : 0);
      b[i] = dry + (i >= combB ? 0.4f * b[i - combB] : 0);
      // A slow hum through the voice
      float hum = dry * (float) Math.sin(2 * Math.PI * 55 * i / rate);
      low += bass * (dry - low);
      float mix = 0.55f * dry + 0.4f * twin + 0.3f * a[i] + 0.2f * b[i] + 0.3f * hum + 0.6f * low;
      out[i] = (float) Math.tanh(1.4 * mix);
      peak = Math.max(peak, Math.abs(out[i]));
    }
    for (int i = 0; i < out.length; i++) out[i] *= 0.9f / Math.max(peak, 0.05f);
    return out;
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
