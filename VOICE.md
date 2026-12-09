# Narration and voice

How the narration audio is made, how to use your own voice, and what the engine does to the sound. The agent handles all of this; this page is so you know what happens and what to ask for.

## Where each line comes from

Narration is made **one sentence at a time** (each line under `narration:` in `scenes.yaml`). For every line the engine uses the first of these that exists:

1. **Your recording**: `projects/<name>/recordings/<scene-id>_<n>.<ext>`
2. **Piper**, a neural text-to-speech voice: your own trained voice `voices/personal/<model>.onnx` if there is one by that name, else `voices/<model>.onnx`, downloaded automatically on the first build (from Hugging Face, or from the [sherpa-onnx GitHub mirror](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models) when Hugging Face is blocked)
3. **espeak-ng**, a robotic fallback that always works offline

Lines can mix sources, so you can record in stages: unrecorded lines keep the synthetic voice.

## Built-in voices

Set in `scenes.yaml`:

```yaml
voice:
  model: en_GB-cori-high    # any Piper voice: en_US-lessac-medium, de_DE-thorsten-high, fr_FR-siwis-medium, ...
  pace: 1.1                 # 1.0 normal; higher is slower
pronounce:                  # words the voice gets wrong, spelled as they should sound
  SaaS: sass
```

A single line can also be given as `{text: "what is shown", say: "what is spoken"}`.

### Adding another voice

- **Listen and choose** on the [Piper samples page](https://rhasspy.github.io/piper-samples/). The name is `<language>_<REGION>-<voice>-<quality>` (`en_GB-alan-medium`, `en_US-ryan-high`, `de_DE-thorsten-high`). Quality sets the file size and clarity: low/medium about 63 MB, high about 110 MB. Some voices have several speakers (vctk, libritts); articulate uses the first.
- **Use it** with `voice: {model: <name>}` in `scenes.yaml`. The first build downloads `voices/<name>.onnx` and `voices/<name>.onnx.json` from Hugging Face, or from the [sherpa-onnx GitHub mirror](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models) when Hugging Face is blocked. `./art voices <name>` downloads it without building.
- **Newer voices** may be on the mirror before the samples page has them (for example `en_GB-dii-high`, `en_GB-miro-high`, `en_GB-southern_english_male-medium`): download one and build a short scene to hear it.
- **By hand**, when both downloads are blocked: on another network, get the two files `<name>.onnx` and `<name>.onnx.json` from [rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices/tree/main) (folders `<language>/<language>_<REGION>/<voice>/<quality>/`), or unpack `vits-piper-<name>.tar.bz2` from the mirror, and copy both files into `voices/`. The build uses them as they are.
- **Licence:** each voice has a `MODEL_CARD` next to its files on rhasspy/piper-voices naming the dataset and its licence. Check it before publishing; some datasets rule out commercial use.
- **Not committed:** voices are 60–110 MB and `voices/` is ignored by git; each machine downloads the voices its projects use. If a download fails, the build carries on with the robotic espeak-ng voice and says so.

## Recording your own voice

1. **Script.** Every project has `out/RECORDING_SHEET.md` listing each line and its file name (`rule_0`, `rule_1`, ...).
2. **Record.** One file per line. On Windows, the built-in **Sound Recorder** app is enough (it saves `.m4a`); a phone works too. Accepted formats: `.wav .m4a .mp3 .flac .ogg .aac .webm`. Rename each file to its name from the sheet, e.g. `rule_0.m4a`.
3. **Put the files** in `projects/<name>/recordings/` (create the folder if needed).
   - **WSL:** drag the files from Windows Explorer onto that folder in VS Code (connected to WSL), or open `\\wsl$\Ubuntu\home\<linux-user>\articulate\projects\<name>\recordings` in Explorer.
4. **Ask the agent to rebuild** ("I've recorded scene 2, rebuild"). It runs `./art video <name>` and reports how many lines still use the synthetic voice.

If a line's wording changes later, re-record it or delete its file; otherwise the old recording keeps playing.

**Tips for recordings that sound like one take:** one quiet room, one session, the same microphone in the same position for every line (a headset microphone beats a laptop's), the same distance and energy. Pauses before and after each take don't matter.

**Git:** recordings stay on your machine: `projects/` is ignored by git.

## What the engine does to the sound

Every line, recorded or synthetic, goes through the same chain (`CLEAN` in [articulate/voice.py](articulate/voice.py)):

| Step | Setting | Effect |
|---|---|---|
| Trim start | silence below −45 dB removed, 0.05 s kept | no dead air when you were slow to start |
| Trim end | silence below −45 dB removed, 0.1 s kept | no dead air when you were slow to stop |
| High-pass filter | 80 Hz | removes rumble: desk knocks, traffic, handling noise |
| Loudness normalisation | −16 LUFS, true peak −1.5 dB | every line equally loud (broadcast/online standard) |
| Resample | 48 kHz mono | one format for mixing |

Then the lines are placed on the timeline with fixed spacing:

| Gap | Length | Set in |
|---|---|---|
| Start of each scene (title fades in) | 0.6 s, plus `lead:` if set | `LEAD`, [articulate/voice.py](articulate/voice.py) |
| Between sentences | 0.35 s | `GAP`, [articulate/voice.py](articulate/voice.py) |
| After a scene's last sentence | 1.0 s, plus `hold:` if set | `TAIL`, [articulate/video.py](articulate/video.py) |
| Between scenes | 0.4 s cross-fade | `XFADE`, [articulate/video.py](articulate/video.py) |

The animation is timed from the actual length of each line, so pictures re-time to your pace. The final mix is AAC at 160 kbit/s in `out/<project>.mp4`.

### Not done (yet)

- **No noise reduction.** Hiss, fans and room echo stay in a recording.
- **Gaps are pure silence.** With a slightly noisy recording, the background switches on and off with each line, which can give away separate takes. A quiet room avoids this.
- **No tone matching** between takes from different days or microphone positions.
- **Pauses are global**: per scene you can add `lead:` (a longer pause before the first line, e.g. on the opening scene) and `hold:` (a longer pause before moving on), but not change a single gap between two sentences.

Possible additions, if needed: light noise reduction per line, a bed of your own room tone under the gaps, and short fades at the edges of each line (all ffmpeg, which the project already uses).

## A synthetic voice that sounds like you

**Fine-tune Piper on your voice (built in: `./art my-voice`).** Start from an existing Piper voice and train it on 30–60 minutes of clean recordings read from a script. Takes a few hours on an NVIDIA graphics card (very slow on a CPU). Step by step: [README, "Route 2"](README.md#route-2-train-a-text-to-speech-voice-that-sounds-like-you). Everything is in `voices/personal/<name>/`, which git ignores:

| File | Made by | What it is |
|---|---|---|
| `script.txt` | `./art my-voice script <name> [FILE ...]` | numbered sentences to read (`0001\|...`) |
| `recordings/0001.m4a` ... | you | one recording per line |
| `dataset/wavs/*.wav`, `dataset/metadata.csv` | `./art my-voice prepare <name>` | mono 22.05 kHz 16-bit, high-passed at 60 Hz, silence trimmed, loudness −20 LUFS |
| `train.sh` | `./art my-voice train <name> [--lang en-gb] [--epochs 2000]` | installs [piper1-gpl](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/TRAINING.md) training in a venv, fine-tunes from the `en_US-lessac-medium` checkpoint, exports the voice. `EPOCHS`, `BATCH` and `CKPT` (resume) can be set as environment variables |
| `../<name>.onnx`, `../<name>.onnx.json` | `train.sh`, or `./art my-voice add <name> FILE.onnx` | the finished voice; use it with `voice: {model: <name>}` |

`train.sh` runs outside the Nix shell, on Linux with an NVIDIA GPU and CUDA (WSL2 with GPU support or a cloud machine); Piper's training guide suggests 2000 epochs for under about 5 hours of audio. A personal voice takes precedence over a downloaded voice of the same name, and nothing under `voices/` is committed.

**Alternative, not built in: zero-shot voice cloning** (a short sample, no training; as of mid-2026, a fast-moving field). Often more natural intonation, but needs a graphics card for reasonable speed, a large PyTorch install, and a small extension to `voice.py` (about half a day); occasionally a line comes out wrong and has to be regenerated.

| Tool | Sample | Model weights licence |
|---|---|---|
| Chatterbox (Resemble AI) | ~10 s | MIT, commercial use fine |
| Zonos (Zyphra) | ~10–30 s | Apache 2.0, commercial use fine |
| OpenVoice v2 | a few seconds | MIT |
| GPT-SoVITS | ~1 min, optional fine-tune | MIT |
| XTTS-v2 (Coqui) | ~6–30 s | non-commercial |
| F5-TTS | ~10 s | non-commercial weights |

For work videos, check the **weights** licence, not just the code licence. If colleagues hear a synthetic version of your voice, say so (for example in the video description).
