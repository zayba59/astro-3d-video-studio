"""Score and optionally narrate one Turkish zodiac reel, one scene at a time."""
import base64
import json
import os
import subprocess
import time
import urllib.error
import urllib.request
import wave

import numpy as np


RATE = 24000
TAU = np.pi * 2
LEAD = round(0.12 * RATE)
URL = "https://texttospeech.googleapis.com/v1/text:synthesize"


def _speech(line, key, seconds):
    spec = {
        "input": {"text": line},
        "voice": {"languageCode": "tr-TR", "name": os.getenv("VOICE") or "tr-TR-Wavenet-A"},
        "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": RATE,
                        "speakingRate": 1.0},
    }
    req = urllib.request.Request(URL, json.dumps(spec).encode(),
                                 {"Content-Type": "application/json", "X-Goog-Api-Key": key})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=35) as res:
                audio = base64.b64decode(json.load(res)["audioContent"])
            break
        except urllib.error.HTTPError as err:
            if err.code not in (408, 429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"Google Cloud TTS isteği başarısız (HTTP {err.code})") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise RuntimeError("Google Cloud TTS bağlantısı kurulamadı") from None
        time.sleep(2 ** attempt)

    def convert(filters):
        raw = subprocess.check_output(
            ["ffmpeg", "-nostdin", "-loglevel", "error", "-i", "pipe:0", "-af", filters,
             "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
            input=audio,
        )
        return np.frombuffer(raw, "<f4")

    filters = "highpass=f=75,acompressor=threshold=0.1:ratio=2.4:attack=8:release=115"
    pcm = convert(filters)
    speed = len(pcm) / ((seconds - 0.36) * RATE)
    if speed > 1:
        pcm = convert(f"{filters},atempo={speed:.6f}")
    if len(pcm) < RATE * 0.15 or not np.isfinite(pcm).all() or np.max(abs(pcm)) < 1e-5:
        raise RuntimeError("Google Cloud TTS geçerli ses döndürmedi")
    if len(pcm) + LEAD > round(seconds * RATE):
        raise RuntimeError("Ses sahneye sığmadı. Metni kısaltın.")
    return pcm * min(0.80 / np.max(abs(pcm)), 0.15 / np.sqrt(np.mean(pcm ** 2)))


def _pan(stereo, mono, pan=0):
    stereo[:, 0] += mono * np.sqrt(1 - pan)
    stereo[:, 1] += mono * np.sqrt(1 + pan)


def _music(index, count, seconds):
    """Overlapping, softly detuned pads, mallets, low downbeats and air sweeps."""
    rng = np.random.default_rng(137 + index)
    n = round(seconds * RATE)
    tail = round(1.2 * RATE)
    t = np.arange(n + tail, dtype=np.float32) / RATE
    root = 110 * 2 ** ((index % 5 - 2) / 12)
    chords = [(0, 12, 15, 19, 26), (-4, 12, 15, 20, 27),
              (3, 10, 15, 19, 22), (-2, 12, 17, 22, 26)]
    carry = np.zeros((tail, 2), np.float32)
    for j in range(count):
        last = j == count - 1
        chord = chords[0 if last else (j + index // 5) % 4]
        hz = [root * 2 ** (semitone / 12) for semitone in chord]
        score = np.zeros((n + tail, 2), np.float32)
        score[:tail] = carry

        # Equal-power overlap between adjacent bars. The low register stays centered.
        env = np.sin(np.clip(t / 1.2, 0, 1) * np.pi / 2)
        env *= np.cos(np.clip((t - seconds) / 1.2, 0, 1) * np.pi / 2)
        if last:
            env *= np.clip((seconds - t) / 1.7, 0, 1)
        for k, freq in enumerate(hz):
            phase = TAU * freq * t + rng.uniform(0, TAU)
            body = np.sin(phase) + 0.19 * np.sin(2 * phase)
            if k:
                body += 0.54 * np.sin(phase * 1.0028)
            _pan(score, body * env * (0.059 if k == 0 else 0.026),
                 (0, -0.46, 0.48, -0.22, 0.24)[k])

        # Short sub-bass impact, then occasional muted pulses.
        for beat in ([0] if last else [0, 3, 4, 6]):
            offset = round(n * beat / 8)
            u = t[:RATE // 2]
            pulse = np.sin(TAU * (hz[0] / 2 * u + 1.7 * (1 - np.exp(-37 * u))))
            pulse *= np.exp(-13 * u) * (0.19 if beat == 0 else 0.062)
            _pan(score[offset:offset + len(u)], pulse)

        # Slightly inharmonic upper partials imitate a glass bell.
        pattern = [4, 3, 2, 3] if j % 2 == 0 else [3, 1, 4, 2]
        for beat, note in zip(([0, 1, 2] if last else [0, 2, 5, 7]), pattern):
            offset = round(n * beat / 8)
            u = t[:len(t) - offset]
            phase = TAU * hz[note] * 2 * u
            bell = np.sin(phase) + np.exp(-3 * u) * (
                0.37 * np.sin(phase * 2.007) + 0.13 * np.sin(phase * 3.92))
            bell *= np.minimum(u * 170, 1) * np.exp(-2.45 * u)
            _pan(score[offset:], bell * (0.092 if beat == 0 else 0.042),
                 rng.uniform(-0.52, 0.52))

        if not last:
            # Noise passed through two moving averages, with a swept stereo position.
            m = int(RATE * 0.66)
            u = t[:m]
            noise = rng.standard_normal(m).astype(np.float32)
            wind = np.convolve(noise, np.ones(6) / 6, "same") - np.convolve(
                noise, np.ones(43) / 43, "same")
            wind *= 0.053 * np.exp(-((u - 0.45) / 0.14) ** 2)
            _pan(score[n - RATE // 2:n - RATE // 2 + m], wind, (u - 0.35) * 1.8)
        carry = score[n:].copy()
        if last:
            score[:n] *= np.clip((seconds - t[:n]) / 0.65, 0, 1)[:, None]
        if not j:
            score[:144] *= np.linspace(0, 1, 144)[:, None]
        yield score[:n]


def make_audio(lines, seconds, index, path):
    """Write 24 kHz stereo WAV. Return speech lengths for per-scene caption timing."""
    key = os.environ.get("GOOGLE_TTS_KEY", "").strip()
    durations = []
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, RATE, 0, "NONE", ""))
        for line, bed in zip(lines, _music(index, len(lines), seconds)):
            if key:
                voice = _speech(line, key, seconds)
                durations.append(len(voice) / RATE)
                # Duck ahead of the first syllable, then release into the transition.
                t = np.arange(len(bed), dtype=np.float32)
                duck = np.minimum(t / LEAD, 1) * np.clip(
                    1 - (t - LEAD - len(voice)) / (0.36 * RATE), 0, 1)
                bed *= (0.70 - 0.38 * duck[:, None])
                bed[LEAD:LEAD + len(voice)] += voice[:, None]
            else:
                durations.append(seconds - 0.35)
                bed *= 1.72
            out.writeframes(np.rint(31000 * np.tanh(bed)).astype("<i2").tobytes())
    return durations
