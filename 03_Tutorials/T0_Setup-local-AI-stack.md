# T0 – Set up OpenCode and choose your model route (before the first session, ~45 min)

**Hannover:** before Monday 15 February 2027 · **DAT355:** before lecture 1 (13 January 2027)

By the end you have **OpenCode** – a free, open-source coding agent like Claude Code – running on
your laptop and talking to a language model, plus the course kit installed.

## The big picture

![Ways to get a model](img/model-routes.png)

OpenCode is the **harness**: it runs the loop, the tools and the permissions on your laptop. The
**model** comes from one of two places. You pick one; switching later changes one line of config.

| Route | Where the model runs | Choose it if | You need |
| --- | --- | --- | --- |
| **A – Local** | On your laptop (Ollama) | You have 16 GB RAM or more | Ollama + 15–20 GB disk |
| **B – Cloud** | OpenRouter, or OpenCode's own free models | Your laptop is too weak for A | Nothing for OpenCode's free models; a free OpenRouter account and key for more choice |

Try **A first, then B.** A course GPU server at HVL (route C in the figure) is not open at the
start of the course; the teacher will tell you if it opens.

## 0. Get the course material: fork and clone (10 min)

All course material is in one GitHub repository. You work in **your own fork** of it: you can push
your work there, and you cannot push to the course repository.

1. Open https://github.com/adrianrutle/mdse-ai-course, press **Fork**, and create the fork under
   your own GitHub account. (Pairs: one of you forks and adds the other as a collaborator under
   *Settings → Collaborators*.)
2. Clone **your fork** and connect it to the course repository, so that you can get updates:

```
git clone https://github.com/<your-github-name>/mdse-ai-course.git
cd mdse-ai-course
git remote add upstream https://github.com/adrianrutle/mdse-ai-course.git
```

**Getting updates from the teacher** (corrections, new files): press *Sync fork* on your fork's
GitHub page and then `git pull`, or in the terminal `git pull upstream main`. Your own work lives in
folders the course repository never has (such as `10_Harness-kit/football/`), so updates do not
collide with it.

## 1. What you need on every route (15 min)

| Item | Check |
| --- | --- |
| Python 3.11 or newer | `python3 --version` |
| Java 17 or newer (for Alloy, from L3) | `java -version` |
| Git | `git --version` |

Install the course kit in a Python environment:

```
cd 10_Harness-kit
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest tests -q                               # expect: 7 passed
```

Install OpenCode:

```
curl -fsSL https://opencode.ai/v2/install | bash        # macOS/Linux; Windows: see opencode.ai
# close and reopen the terminal, then:
opencode --version
```

If the terminal says `command not found: opencode`, the install folder is not on your PATH. Find it
(`ls ~/.opencode/bin`) and add it, e.g. on macOS (zsh):
`echo 'export PATH="$HOME/.opencode/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc`.

## 2A. Route A – a model on your laptop (20 min)

1. Install Ollama from https://ollama.com/download – or **update** it if you have had it for a while
   (an old version cannot pull gpt-oss: *“requires a newer version of Ollama”*). Check that it runs:
   `curl http://127.0.0.1:11434` should answer *Ollama is running*.
2. Pull the model that fits your memory:

   | Your RAM | Model | Command |
   | --- | --- | --- |
   | 16 GB | gpt-oss:20b | `ollama pull gpt-oss:20b` – close other apps while you work; if it is very slow, use route B |
   | 24 GB or more | qwen3-coder:30b | `ollama pull qwen3-coder:30b` |
   | 8 GB | too small for a useful agent – use route B | |

3. Give the model a large enough memory for an agent (the *context window*). Quit Ollama, then:
   ```
   OLLAMA_CONTEXT_LENGTH=65536 ollama serve
   ```
   (or set **Context length** to 64k in the Ollama app's settings).
   Check it after the model has answered once in OpenCode: `ollama ps` – the CONTEXT column should
   say 32768 or more, not 4096.
4. Start OpenCode with Ollama wired up: `ollama launch opencode`. Or start `opencode` and pick
   your model with `/models` – OpenCode finds Ollama models by itself.

## 2B. Route B – a cloud model (10 min)

**Quickest, no account:** start `opencode`, type `/models` and pick one of the models under
**Free**. Check their limits and terms on opencode.ai before you rely on them.

**More choice – OpenRouter:**

1. Make an account at https://openrouter.ai and create an API key.
2. Put it in your environment (add the line to `~/.zshrc` or `~/.bashrc`):
   ```
   export OPENROUTER_API_KEY=<your key>
   ```
   Or start `opencode` and run `/connect`, choose OpenRouter and paste the key.
3. In OpenCode, `/models` and pick a model **with tool support**. Free models end in `:free`; they
   have daily limits and change over time.

Free cloud models may log what you send. Use them for course work only – no private data.

## 3. Smoke test (5 min)

Make a new folder with a few files, and start OpenCode there:

```
mkdir ~/oc-smoke && cd ~/oc-smoke
echo "hello" > a.txt; echo "a slightly longer line of text" > b.txt; seq 1 1000 > c.txt
opencode
```

Ask:

> List the files in this folder and tell me which one is the largest.

OpenCode should ask permission to run a command, run it, and answer `c.txt`. If it answers without
running anything, it guessed – see *If it goes wrong*.

## 4. Alloy (before L3)

Download the Alloy 6.2 JAR from https://alloytools.org, save it e.g. as `~/tools/alloy.jar`, and add
to `~/.zshrc` or `~/.bashrc`:
```
export ALLOY_JAR=~/tools/alloy.jar
```

## If it goes wrong

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `command not found: opencode` | Install folder not on PATH | See section 1 |
| `connection refused` | Ollama is not running | Start the Ollama app, or `ollama serve`; check with `curl http://127.0.0.1:11434` |
| `pull model manifest: 412` | Ollama is too old for the model | Update Ollama from ollama.com/download (or `brew upgrade ollama`) |
| A model you pulled is missing in `/models` | OpenCode was started before the pull | Restart OpenCode |
| The model never runs a tool | Context too small, or the model has no tool support | Raise the context (step 2A.3); `ollama show <model>` should list *tools*; try another model |
| Very slow answers | The model runs on the CPU, or memory is full | Close other apps, use a smaller model, or route B |
| 401 / unauthorized | Key missing or wrong | Check `echo $OPENROUTER_API_KEY`; restart OpenCode after setting it |
| `pip install` fails on `besser` or `bocl` | Python too old | Use Python 3.11 or newer, and make a new `.venv` |

## Done when

- [ ] You have forked the course repository and cloned your fork
- [ ] `python -m pytest tests -q` in the kit shows 7 passed
- [ ] OpenCode answered the smoke-test question **by running a command**
- [ ] You know your route (A or B) and the model name you use
- [ ] `echo $ALLOY_JAR` prints the path to the jar
