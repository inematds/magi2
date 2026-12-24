# magi2 — AI video for ~6× less, with the right prompt

[![magi2](guia/assets/banner-en.jpg)](https://inematds.github.io/magi2/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

magi2 is a free kit for making video with MAGI-2, Sand.ai's video model that generates up to 30 seconds in 1080p
with speech, sound effects and music together. It is for content creators who want AI video without paying the price of
the most expensive models. The kit brings prompt tips gathered from the sources, 10 ready-made requests in Portuguese
and an engine that builds the prompt, checks the model's limits and shows the cost before you spend. To generate, you
need an account with an API that offers MAGI-2.

> **Status (30/11/2026):** the kit is ready, but **INEMA has not tested it yet**; the tests in Portuguese
> are waiting for API access. The numbers come from Sand.ai and from published tests (see [FONTES.md](FONTES.md) (in Portuguese)).

## 📖 User guide

Full guide (landing page + step by step): **https://inematds.github.io/magi2/guia/en/**

Build from scratch: **[PLAYBOOK.md](PLAYBOOK.md)** (in Portuguese) · How to write the prompt: **[PROMPTS.md](PROMPTS.md)** (in Portuguese)

## Ask your AI

Open Claude Code or Codex in a folder of yours and paste:

```text
Read https://github.com/inematds/magi2 (README, PROMPTS.md, FONTES.md and the modelos/ folder).
My video idea: "<one sentence>". My files: <photos, videos, voice>.
1. Tell me, in plain language, whether MAGI-2 works for this idea or whether it is one of the cases where it fails.
2. If it works, write the request in YAML in the format of the templates, with the lines already written in the language of the video.
3. Run "python3 magi2.py pedido" and show me the prompt and the cost.
Do not send anything to the API before I say yes.
```

---

## Based on

- **[Sand.ai blog](https://sand.ai/blog/magi-2/)**: spec sheet, acknowledged limits and the findings on automatic directing and other languages.
- **7-level guide and two test videos** comparing it with Seedance 2.5 (content sponsored by Higgsfield; one generation per test).
- **[higgsfree PR #30](https://github.com/l-portet/higgsfree/pull/30)**: MAGI-2 fields and price on kie.ai (marked as unverified).

## How much it costs

The guide and the kit are free. You pay for the subscription to the AI that writes the request (Claude or ChatGPT) and, separately, for each video generated on kie.ai, charged per second: ~US$ 0.088, a third-party price read on Nov 30, 2026. An 8 s video comes to ≈ US$ 0.70. Check the price on the official site.

- **🧠 AI:** Claude Code or Codex reads the kit, tells you whether the idea works and writes the request with the spoken lines. This uses up your plan's limit.
- **⚙️ Software, no AI:** Builds the request, checks the limits, calculates the cost, makes the contact sheet and joins clips. It runs on your computer, without using any AI.
- **🔌 External service:** kie.ai generates the video and charges per second, in credits. Each new attempt is charged again. The program only sends with the `--sim` option.

## What’s in the kit

This kit helps you write a good video request for MAGI-2, with spoken lines in Portuguese, and see the estimated cost before spending credits. Here’s what you get:

**The main pieces**

- **[Request and cost check](magi2.py)**: builds the request text, blocks anything that goes past the model's limits and shows the estimated cost, without sending anything.
- **[Sending with your confirmation](magi2.py)**: sends the request to kie.ai only after your yes, waits for it to be ready and downloads the video. Requires a key and credits.
- **[Review sheet](magi2.py)**: puts 6 frames of the video into one image, so you can see whether the face and the text hold up. The sound you check by ear.
- **[Clip stitching](magi2.py)**: joins two or more short clips into a single video and adjusts the size of all of them to match the first.
- **[10 ready-made requests](modelos/)**: give you examples to adapt: ad, talking character, dialogue, video editing, brand opener and others.
- **[Prompt tips (in Portuguese)](PROMPTS.md)**: explain how to write scenes, spoken lines, voices and camera, and in which cases it's better not to use the model.
- **[Character and setting recipe (in Portuguese)](modelos/folha-personagem.md)**: gives you two texts for creating, in your image generator, the references that help keep the same face and place.

**What comes with it**

- **[Playbook (in Portuguese)](PLAYBOOK.md)**: shows the path from an empty folder to your first video, step by step, and what to do when something goes wrong.
- **[Model fact sheet and sources (in Portuguese)](FONTES.md)**: brings together limits, prices read on 11/30/2026, where to access the model and results of third-party tests, with the sources.
- **[Program tests](tests/test_magi2.py)**: check whether the program and the 10 requests work, with no internet and without spending. They don't assess the quality of the videos.

## The process, from start to finish

Who does it: 🧠 you · ⚙️ script · 🤖 Claude Code/Codex

1. 🧠 **Put the idea in one sentence** and set aside photos, videos and voice, if any.
2. 🤖 **Write the request** (`meu-pedido.yaml`) from a template in `modelos/` and the rules in [PROMPTS.md](PROMPTS.md) (in Portuguese).
3. ⚙️ **Check without spending:** `python3 magi2.py pedido meu-pedido.yaml` shows the prompt, the call, the cost and the warnings.
4. 🧠 **Upload the references** to public URLs (the API does not read files from your computer).
5. 🧠 + ⚙️ **Send:** `python3 magi2.py enviar meu-pedido.yaml --sim` sends, waits and downloads the MP4.
6. ⚙️ + 🧠 **Review:** `python3 magi2.py revisar meu-pedido.mp4` makes the frame sheet; listen to the audio yourself with headphones.
7. ⚙️ **Join** short clips (real faces): `python3 magi2.py emendar final.mp4 a.mp4 b.mp4`.

## Technical installation

### Prerequisites
- Python 3.10+ (tested on 3.12.3) with PyYAML (`python3 -m pip install --user pyyaml`).
- ffmpeg/ffprobe (tested on 6.1.1), for `revisar` and `emendar`.
- To send: an API key from a service that offers MAGI-2. Today the engine talks to **kie.ai** (`KIE_API_KEY`).
  The official **Sand.ai** route (`--via sand`) is prepared, but refuses to send until someone fills in the endpoint (PLAYBOOK, step 9).

### Install
```bash
git clone https://github.com/inematds/magi2 && cd magi2
python3 -m unittest discover -s tests      # 29 testes, sem rede e sem chave
python3 magi2.py pedido modelos/01-motion-graphics.yaml
```

### Commands
| Command | What it does | Costs money? |
|---|---|---|
| `magi2.py montar <pedido.yaml>` | prints the prompt assembled in blocks | no |
| `magi2.py pedido <pedido.yaml>` | validates, shows the call and the cost | no |
| `magi2.py enviar <pedido.yaml>` | same as `pedido` and warns that nothing was sent | no |
| `magi2.py enviar <pedido.yaml> --sim` | sends, waits up to 30 min, downloads and reviews | **yes** |
| `magi2.py status <task_id>` | checks a submitted task | no |
| `magi2.py revisar <video.mp4>` | sheet of 6 frames from start to finish | no |
| `magi2.py emendar <saida.mp4> <a.mp4> <b.mp4>...` | joins clips at 25 fps, with audio | no |

### The request (YAML)
Fields: `modo` (`texto` · `imagem` · `referencia`), `via`, `duracao` (4–30), `proporcao`, `audio`, `referencias`
(`imagens`/`videos`/`audios`, each with `url` and `funcao`), `quadros` (`primeiro`, `ultimo`), `cena`, `formato`,
`camera`, `vozes`, `acao` (list with `t`, `texto` and `fala: {quem, diz}`), `audio_desc`, `travas`, `prompt_livre`,
`rosto_real`. Full examples in [`modelos/`](modelos/).

### What the tests cover
The 10 templates validate and build; block order; spoken lines in quotes with the name; end-of-speech lock; reference
numbering; limits on duration, aspect ratio and references; public URL; forbidden mix of frames and references;
warnings (too many spoken lines, voice without description, long real-face clip); cost; `enviar` without `--sim` does not touch the network; sending with a fake
API (createTask → recordInfo → download → taskId logging); Sand route refusing; missing key; `emendar` and
`revisar` with test videos generated by ffmpeg, including a clip without audio and one of a different size; local or private URL blocked; nonexistent route refused.

### Files
| File | What it is for |
|---|---|
| `magi2.py` | the engine |
| `modelos/` | 10 ready-made requests + character sheet recipe |
| `tests/test_magi2.py` | the test suite |
| `PROMPTS.md` | the prompt tips |
| `FONTES.md` | spec sheet, prices, access routes and third-party results, each with its source |
| `PLAYBOOK.md` | from an empty folder to the first video |
| `FALHAS.md` | one line per fixed failure |

## Responsible use
Use only your own face and voice, or ones you have permission to use. Do not generate video that passes itself off as another person.

Free projects and courses: https://inema.club

## License
MIT
