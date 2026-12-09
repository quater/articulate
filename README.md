# articulate

Explainer videos and presentations in one house style, made by an AI agent from your documents or a short brief, on any subject: policies and procedures, processes, strategy and change, products, finance, HR, training, compliance or technology.

You hand over the material (Word, PDF, PowerPoint, markdown, HTML, or a few sentences in chat). The agent (GitHub Copilot in agent mode, or Claude Code) writes the scenes, draws the pictures in code and builds everything from one scene list:

- **an explainer video** (`<project>.mp4`, named after the project folder): narrated, with calm animation that reveals each picture in step with the voice, plus subtitles
- **a slide deck** (`<project>.pdf`, `<project>.html`, PowerPoint on request), with speaker notes
- **a document version** (`article.md`), the pictures as PNG and SVG, and icons on request
- **a storyboard** that shows which part of the source each scene comes from, for review, and **a recording sheet** if you want to narrate in your own voice

## Setup (once per machine)

> **Requirement: Windows with WSL2 running Ubuntu or Debian.** This is currently the only supported setup: it is the one articulate is built and tested on. Other set-ups (native Linux, macOS, other WSL distributions) may work, but aren't supported.

All tools (Python, ffmpeg, librsvg, Marp, Chromium, Piper, espeak-ng, pandoc, poppler) come from [flake.nix](flake.nix) through the Nix package manager, so the only thing you install inside WSL is Nix. Everything runs locally; nothing leaves your machine.

1. **Install WSL2 with Ubuntu** (or Debian). In PowerShell: `wsl --install -d Ubuntu`, then restart if asked and create your Linux user. Do every step below inside WSL, and keep the repository in the Linux file system (`~/...`), not under `/mnt/c`.
2. **Install Nix:** `sh <(curl --proto '=https' --tlsv1.2 -L https://nixos.org/nix/install) --no-daemon`, then open a new terminal. (`--daemon` for a multi-user install also works; any recent Nix will do. `./art` turns on flakes by itself.)
3. **Clone** this repository inside WSL and open it in VS Code through the **WSL** extension: run `code .` in the WSL terminal.
4. **Allow the agent to run `./art`** in the terminal when Copilot asks, or approve each command.

The first build downloads the tools (a few minutes, about 2 GB in the Nix store) and the default voice (about 110 MB, into `voices/`; if Hugging Face is blocked, from a GitHub mirror). After that, a one-minute video builds in one to two minutes.

**On a corporate network** that inspects HTTPS, WSL must trust the company's root certificate, as for any other developer tool there: put it in `/usr/local/share/ca-certificates/` and run `sudo update-ca-certificates` before installing Nix. Otherwise downloads fail with certificate errors.

## Making an explainer

1. **Open a Copilot chat** in VS Code, in **agent mode** (or start Claude Code in the repository folder).
2. **Attach or name the document** that holds the content, and say what you want, who it is for and how long. For example:
   - *"Make a one-minute explainer video and a deck from travel-policy.docx for all staff."*
   - *"Turn this PowerPoint into a 90-second explainer for new joiners: strategy-2027.pptx."*
   - *"Explain our onboarding process step by step. Use a metaphor for this one."* (Without such a request, the agent explains everything in real terms and never switches to a metaphor by itself.)
   - *"Make it in the house style."* (Otherwise the default style, ART, is used. See [Styles](#styles).)
3. **Approve the outline.** The agent proposes the scenes (titles, captions, narration, and where each fact comes from in your document) and waits for your go-ahead. If you asked for a metaphor, it checks that with you too.
4. **Get the files.** The agent builds, checks its own output and tells you where everything is: `projects/<name>/out/`.
5. **Ask for changes in plain words**, as often as you like: *"Scene 3 is too fast." "Make the stamp bigger." "Use a German voice." "Use my voice." "Switch to the house style." "Add PowerPoint." "We need a passport icon for the intranet page."*

Your explainers live in `projects/`, which git ignores: they stay on your machine and are never pushed (the one exception is the showcase [make-an-explainer-video](projects/make-an-explainer-video/)). Share the files in `out/` however you normally share documents.

The workflows are skills in [.github/skills/](.github/skills/) (also linked as `.claude/skills/`), and [AGENTS.md](AGENTS.md) is the project instruction file for both agents. In Copilot chat, `/skills` lists them.

## Styles

A style is the look: colours, font, logo and brand rules. It lives in its own folder under [styles/](styles/), and the same scene list renders in any style. Two styles are included: [house](styles/house/style.yaml), the original navy/teal look, and [art](styles/art/GUIDE.md), Australian Retirement Trust (colours, Merriweather headings, Noto Sans text, the logo and ART's writing rules, taken from the ART Brand Portal). [styles/DEFAULT](styles/DEFAULT) names the style new projects use (currently `art`), and a project can pick another with `style: <name>` in its `scenes.yaml`.

### Adding a style (for example your organisation's brand)

Easiest: give the agent the brand guidelines (PDF, PowerPoint template or web page) and say *"Add a style called art from these brand guidelines."* It follows the `explainer-style` skill. By hand:

1. `./art style new <name>` creates `styles/<name>/` from [templates/style/](templates/style/).
2. **`style.yaml`:** map the brand colours onto the colour **roles** (primary, positive, the one accent, background, text colours). Shades are derived automatically, so a few colours are enough. Set the brand font, optionally a separate heading font (`font.headings`, used for video titles and deck headings) and a logo for the deck.
3. **Fonts:** put the font files in `styles/<name>/fonts/` only if the font licence allows sharing them with everyone who can read the repository. Otherwise put them in `styles/<name>/fonts/local/` (git ignores it) and say in `GUIDE.md` where colleagues get them. Without the files, Inter is used.
4. **`GUIDE.md`:** the brand's rules in plain words (tone of voice, spelling, logo use, what to avoid). The agent reads it for every project in that style, and it overrides the house [STYLE-GUIDE](style/STYLE-GUIDE.md) where they conflict.
5. `./art style preview <name>` draws a palette sheet and the whole object catalogue in the new style, and writes the prompts for other AI tools ([style/prompts/](style/prompts/)) with the style's colours, all in `.build/style-<name>/`. Adjust until it looks right.
6. To make it the default for new projects, put its name in [styles/DEFAULT](styles/DEFAULT). Commit the folder so colleagues get it too.

The pictures and icons keep the house drawing style (flat shapes, one accent): how they are designed is in [STYLE-GUIDE §4](style/STYLE-GUIDE.md#4-visual-language), with the rules for new objects and icons in §4.8 and §4.9. They are drawn in the house colours and recoloured into the style when they are rendered, so a style changes their colours and type, the deck theme and the on-screen text, but not the shapes (line width, corners, flat or outline icons).

## Choosing another voice

The default narrator is `en_GB-cori-high` (British English, female). Any other [Piper voice](https://rhasspy.github.io/piper-samples/) works too:

1. **Listen** on the [Piper samples page](https://rhasspy.github.io/piper-samples/): pick the language, a voice and a quality (high sounds best, medium is fine, low is noticeably duller).
2. **Note its name** as `<language>_<REGION>-<voice>-<quality>`, for example `en_GB-alan-medium` or `en_US-ryan-high`.
3. **Use it:** ask the agent (*"use the voice en_GB-alan-medium"*) or set it in the project's `scenes.yaml`:
   ```yaml
   voice:
     model: en_GB-alan-medium
   ```
   The next build downloads it into `voices/` (60–110 MB, once per machine). To fetch it beforehand: `./art voices en_GB-alan-medium`.
4. **Check the licence** of the voice (its `MODEL_CARD` on [rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices)) before using it in published material: some voices are trained on data that rules out commercial use.

Voices are never committed: `voices/` is ignored by git, and each machine downloads what its projects use. Details, including how to add a voice by hand when downloads are blocked: [VOICE.md](VOICE.md#built-in-voices).

## Narration in your own voice

The default narration is a neural text-to-speech voice (Piper, British English). Other languages and voices are one setting away: ask for them. To use your own voice, there are two routes. Both stay on your machine: recordings and personal voices are in folders git ignores (`projects/` and `voices/personal/`), so they are never committed or pushed. Details, and what is done to the sound: [VOICE.md](VOICE.md).

### Route 1: record the narration of one explainer (no training)

1. After a build, open `projects/<name>/out/RECORDING_SHEET.md`. It lists every line and its file name (`today_0`, `today_1`, ...).
2. Record each line as its own file (Windows Sound Recorder, a phone or any recorder; `.m4a`, `.wav`, `.mp3` and other common formats work). Use one quiet room and the same microphone position for every line.
3. Put the files in `projects/<name>/recordings/` (drag them onto that folder in VS Code) and ask the agent to **rebuild**.

Silence is trimmed and loudness evened out, and the animation re-times to your pace. Lines you haven't recorded keep the synthetic voice, so you can record in stages.

### Route 2: train a text-to-speech voice that sounds like you

Once trained, your voice narrates any explainer without new recordings: *"use my voice"*. You record a reading script once (about 30–60 minutes of speech), and training fine-tunes an existing Piper voice on it. Training needs a computer with an **NVIDIA graphics card** (on a processor alone it takes days) and runs for a few hours. You can ask the agent to do steps 1, 3, 4 and 6 for you.

1. **Get a reading script:** `./art my-voice script <yourname>` writes `voices/personal/<yourname>/script.txt`, a numbered list of sentences taken from your projects and the examples. To read from your own material instead, add documents: `./art my-voice script <yourname> handbook.docx policy.pdf`. A few hundred sentences make a good voice.
2. **Record each line** as its own file named after its number: `0001.m4a`, `0002.m4a`, ... in `voices/personal/<yourname>/recordings/`. Same tips as above: one quiet room, one microphone in one position, natural even reading. You can record in several sessions.
3. **Prepare the training set:** `./art my-voice prepare <yourname>`. It converts the recordings to the format Piper trains on (`dataset/wavs/` and `metadata.csv`) and reports how many minutes you have and which lines are missing.
4. **Write the training script:** `./art my-voice train <yourname>` (add `--lang de` or another espeak-ng language code for a voice in another language; the default is `en-gb`).
5. **Train:** on a Linux machine with an NVIDIA graphics card (WSL with GPU support, or a cloud machine), run `bash voices/personal/<yourname>/train.sh` **outside** the Nix shell. It installs Piper's training code ([piper1-gpl](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/TRAINING.md)), downloads a voice to start from, trains, and exports `voices/personal/<yourname>.onnx`. Training on another machine? Copy the `voices/personal/<yourname>/` folder there, run it, and bring back the `.onnx` and `.onnx.json` with `./art my-voice add <yourname> <file>.onnx`. If training stops, `CKPT=<path to last.ckpt> bash train.sh` resumes it.
6. **Use it:** set `voice: {model: <yourname>}` in a project's `scenes.yaml` (or ask the agent to use your voice) and rebuild. `./art my-voice list` shows your voices.

Zero-shot voice cloning from a 10-second sample (Chatterbox, Zonos, OpenVoice and others) is an alternative that needs a small engine extension. [VOICE.md](VOICE.md) compares the options and their licences. If colleagues hear a synthetic version of your voice, say so.

## What's in the repository

| Path | What it is |
|---|---|
| [articulate/](articulate/) and [art](art) | The engine: drawing kit, object library, narration, video, deck and document outputs. Run as `./art <command>` |
| [style/](style/) | The style guide that applies to every style: [STYLE-GUIDE.md](style/STYLE-GUIDE.md), the object [catalogue](style/reference/catalogue.png), drawing functions ([KIT.md](style/KIT.md)), reference pictures, Marp theme, prompts for other AI tools |
| [styles/](styles/) | The styles (colours, font, logo, brand rules): `house`, `art` and any you add. [styles/DEFAULT](styles/DEFAULT) picks the default |
| [.github/skills/](.github/skills/) and [AGENTS.md](AGENTS.md) | Instructions and workflows for the agent |
| [templates/](templates/) | What a new project and a new style start from |
| [examples/](examples/) | Three worked examples the agent learns from: a policy, and one technical topic shown directly and as a metaphor. Sources only. Render one with `./art build examples/policy` |
| [fonts/](fonts/) | Inter (SIL Open Font License) |
| [flake.nix](flake.nix) | The toolchain |
| `projects/` | Your own explainers (git-ignored) |
| `voices/` | Downloaded voices; your own in `voices/personal/` (all git-ignored) |

## Under the hood

Each scene's picture is an SVG drawn from the object library ([articulate/objects.py](articulate/objects.py), [articulate/artkit.py](articulate/artkit.py)) and grouped into `layer()` steps. The engine renders every layer to its own image. It generates the narration sentence by sentence first, then reveals each layer when the narration reaches the sentence named in the scene's `build:` list. Scenes are joined with 400 ms cross-fades. Automatic checks catch pictures that are cut off, too small, too orange or too wordy, so an agent that can't see images still gets feedback. About 80 objects cover people, places, money, rules, time, travel and wellbeing, and the agent designs new ones in the same style when needed. Commands, for reference: [AGENTS.md](AGENTS.md#engine-commands-you-run-these-the-user-doesnt).
