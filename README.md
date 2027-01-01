# Winthos Harness

Version: `0.2.139`

Winthos Harness is a cross-IDE capability router, deterministic plugin/skill compiler, digest-bound installer, and pre-tool security gate. It separates read-only packaged data and upstream source payloads from writable engine workspaces and runtime state.

## One product, four parts, two editions

```mermaid
flowchart TB
  subgraph full["Full edition: private, for its owner"]
    direction TB
    subgraph public["Public edition: this page"]
      direction LR
      plugins["1. Plugins<br>tools, router, safety gate"]
      own["2. Own skills<br>build, think, check, stay current"]
    end
    library["3. Library with finder<br>many skills of others, opened when one fits"]
    rules["4. Personal rules<br>how the AI works for its owner"]
  end
```

| Part | What it does | Public edition | Full edition |
|---|---|---|---|
| **Plugins** | Give your AI app tools for many fields, a router that finds the right one, and a safety gate. | yes | yes |
| **Own skills** | Texts that we wrote ourselves: make a product, solve a problem, think critically, audit in rounds, keep versions current. They come inside the plugins. | yes | yes |
| **Library with finder** | Many free skills of other people on your own computer. The AI searches there and opens one only when it fits. | no | yes |
| **Personal rules** | How the AI works for one person. That is why this edition is private. | no | yes |

- The public edition works alone. Nothing in it waits for the other two parts.
- **Few tokens:** your app lists only a handful of names. The router finds all the rest when a task needs it.

## New here? Type one plain sentence

After the [installation](#installation) you need no mode name and no special words (Codex needs one setting, see the end of this part). Say what you want to have, for example:

- `Make me a game like Mario Kart.`
- `Build the best booking app for my hair salon.`
- `Invent the best business model in Asia.`

The skill `product-maker` in the plugin `winthos-core` tells the AI how to work on such a wish:

1. **It first asks how you want to go on.** It can take its own recommendations, guide you step by step, do something in between, or work from your own plan. It also asks how much AI power to use. Every question has a few choices with a short pro and con. `1A 2B` is enough as an answer, or "you decide".
2. **It looks at the best.** The AI compares good products of the same kind: what people love, what they hate, and what is missing. It takes over ideas, never code, pictures, music, or names.
3. **It adds your idea and new ones**, and keeps only those that pass a small test.
4. **It builds in steps.** You can try something after each step. Before it spends money, publishes, or deletes something for good, it asks you.

A question, a repair, or a small task goes straight to work without all this. The skill is a guide for the AI and not a guarantee: how well it works depends on your app and its model, so try each step yourself.

**A problem instead of a product?** Just describe it: a choice, a conflict, a machine that keeps failing, too much to do, a plan that is late. Winthos tells the AI to use your facts, check the sums, look at more than one cause or option, and say how you see that the advice works. When quick advice did not help, or when a lot depends on the answer, the skill `problem-solver` adds ten thorough methods. They come from about 30 well-known books, such as "How to Solve It", "Getting to Yes" and "Toyota Production System". The methods are explained in our own words, and the skill names the books. It holds no text from them.

**An idea, an argument, or two things that should work together?** The skill `critical-thinking` adds ten short methods for that: do two things clash when both are on, is it the right question, what happens after that, is a comparison good, do the reasons carry the claim, what would the other side say, why is an old rule there, how can an action go wrong, who pays for it, and when is it enough.

**Something must be right?** Say for example `Audit this and keep going until nothing is left to fix.` The skill `agent-modes` tells the AI how: an auditor, best another model, writes down each finding with the exact code or setting that repairs it. The main AI proves which findings are true, repairs only those, tests, and gives the new version to a fresh auditor. It is clean when every true finding is repaired, the tests pass, and a fresh round finds nothing that counts. At a limit it stops and lists what is open. If you say only "audit this", it changes nothing and gives you the list. The same skill holds ultracode, teamwork, boost and swarm for apps that do not have them.

**It should go fast?** Steps that do not need each other run at the same time: several tool calls at once, long jobs in the background, helpers for big separate parts. Only steps that build on each other, or change the same file or thing, go one after another. One AI leads, checks each result and tests the whole. This is the default. The skill `agent-modes` has the rules, also for how many helpers your computer can carry.

**Old versions?** Say for example `Bring this project to the newest stable versions.` or `Is my graphics driver up to date?` The skill `stay-current` tells the AI how: look up the newest stable version live, name version and date, raise one step at a time with a test after each, and keep an older version only for a reason that it names. Before a driver, firmware or system update it makes a copy and a way back, and afterwards it checks that the new version really runs. This skill is not in the list of your app, to save tokens. The router of `winthos-core` finds it, or you begin with "Use stay-current:".

**Ultracode is always on in your app?** Then you do not get it twice. Ultracode is a switch, not a multiplier. The skill tells the AI to work inside the mode that is already on, to run one round after the other, to count rounds and helpers once, and to start no second loop. It is a text and not a lock: other plugins with loops of their own can still add work.

**Does it help?** We tried the texts on 2026-12-29 and 2026-12-30 with unseen questions. Other AI models wrote the questions, and a judge scored the answers without knowing which text was used:

| Model | Without | With the [compact text](chat/winthos-chat.txt) | With the start lines of the plugin |
|---|---:|---:|---:|
| Small open model (Qwen3.8-Flash), 50 questions about everyday problems | 80 | 84 | not tested |
| The same model, 50 questions with a hidden clash, health, law, money, small talk | 76 | 80 | 79 |
| The same model, 80 new questions, 24 of them about versions and updates, with the text of `0.2.135` | 70 | 78 | not tested |
| Claude Haiku 5.5, the 50 questions of the second row | 83 | 83 | not tested |

So a small model gets a little better, and a good one hardly changes. In the first row the small model also made a serious mistake in 44 instead of 66 of 100 scores, in the third row in 69 instead of 97 of 160. After the third test six small wordings were made shorter. The differences are small, chance can move them by about 4 points, and one AI model gave the points. Take them as a hint and not as a proof. The skills `problem-solver` and `critical-thinking` did not score higher than a short text. They are for people who want a thorough way. The start lines have changed since that test: they got a part about versions (`0.2.135`) and one about easy reading (`0.2.138`).

**In Codex** the AI sees only the names of skills unless you change one setting (checked with Codex `0.180.0`). This command shows it the descriptions too: `codex features disable omit_skill_descriptions`. Without it, begin your sentence with "Use product-maker:" or "Use problem-solver:". Other apps can also show the AI only the names when very many skills are installed. Then begin your sentence in the same way.

**A few lines at the start of every conversation.** In Claude Code, Qoder, ZCode, MiniMax Code, Antigravity and Muse Code, the plugin `winthos-core` gives the AI about 310 words when a conversation begins: check facts and sums, question assumptions, notice clashes, use the newest stable versions, do independent steps at the same time, one loop for each goal. In Muse Code you allow that once with `muse plugins approve winthos-core`. Codex, Cursor and OpenCode do not get these lines. To switch them off everywhere:

```sh
mkdir -p ~/.agents/winthos/state/hooks && touch ~/.agents/winthos/state/hooks/start-text.off
```

Delete that file to have them again.

## In a normal chat app: ChatGPT, Claude, Grok, Muse, Gemini

A chat app cannot load plugins, so there is a compact version in the folder [`chat`](chat):

| File | What it is |
|---|---|
| [`winthos-chat.txt`](chat/winthos-chat.txt) | **one text to paste once**, below 1,500 characters, so it fits free accounts too |
| [`winthos-chat/SKILL.md`](chat/winthos-chat/SKILL.md) | **one skill file** with more detail, for apps that take skill files |

| App | Where to put it (looked up on 2026-12-30) |
|---|---|
| **ChatGPT** | Settings, Personalization, Custom instructions. A project has instructions of its own, so paste the text there too. |
| **Claude** | Settings, Your Claude, Instructions. The skill file: Customize, Skills, Add, Upload skill. |
| **Grok** | Settings, Customize. A **Grok Bot** has no such field: write "Remember this for all our chats:" and paste the text. |
| **Muse** | Assistant icon, Identity, Soul. Muse may rewrite that text later, so look again after some weeks. |
| **Gemini** | Settings, Personal Intelligence, Instructions for Gemini. The skill file: Customize, Skills. |
| **Other apps** | Any field for custom instructions, or the first message of a chat. |

- **Check it once.** Save, open the field again, and look for the last line, "(End of Winthos)". When it is missing, the app cut the text.
- **Paste one text, not two.** When you already have long instructions of your own there, two texts can contradict each other. Keep the one that you like better, or take over single lines.
- The skill file opens only when a question fits. For every chat, use the pasted text.
- Menus and limits change, and we did not try the field in every app.

## Platform Support Matrix

**The plugins** (skills, safety gate, check for secrets, start text):

| System | State | Good to know |
|---|---|---|
| macOS 27 on Apple silicon (`arm64`) | Tested | Everything works here, also the control of the desktop. |
| Ubuntu 24.04 (`x86_64` and `arm64`) | Tested | Without the control of the desktop, which is only for macOS. |
| Windows 11 (`x64` and `arm64`), without WSL | Tested | It needs its own [way to install](#windows-11), else the safety gate does not run. There is no check before `git push`, no browser server and no control of the desktop on Windows. |
| Intel Macs, other Linux systems, Windows 10 | Not tested | They may work. We did not try. |

**The command line tools and the control of the desktop:**

| Component | Supported Platforms | Notes |
|---|---|---|
| Core CLI, capability router, compiler, release & validation tools (`winthos-harness`, `winthos-scan`, `winthos-build`, `winthos-check`, `winthos-install`, `winthos-daily-sync`, `winthos-cache-prune`, `winthos-skills`) | macOS `arm64`, Linux `x86_64` and `arm64` | Made for **Python 3.11 to 3.15** (stdlib only). The programs themselves check only the lower limit, so with a newer Python they start, but that is not tested. Winthos is tested on macOS 27 and Ubuntu 24.04: the release page on GitHub says which of these tests the version you see there has passed. Intel Macs and other Linux systems are not tested. Windows is not supported here. |
| Desktop Accessibility CUA (`winthos-computer-use-mcp`) & full local IDE wiring | **macOS arm64** | Uses macOS `AXUIElement` Accessibility APIs. Requires TCC Accessibility permission for the host app/terminal; adhoc-signed Mach-O binary (`xattr -dr com.apple.quarantine` if downloaded). Non-macOS hosts return explicit unsupported-platform errors for macOS-only CUA actions. |

## Installation

### Claude Code and Codex

```sh
claude plugin marketplace add winsvpn/winthos-harness
claude plugin install winthos-core@winthos-oss --scope user

codex plugin marketplace add winsvpn/winthos-harness
codex plugin add winthos-core@winthos-oss
```

### Other apps

The release page on GitHub has `winthos-harness-0.2.139-full.zip` and `SHA256SUMS`. The zip has one folder of plugins for each app below `trees/oss/`. Installing them in other apps than Claude Code and Codex is not tested for this release: follow the plugin documentation of that app.

### Windows 11

**Do not use the commands above on Windows.** They bring the hook files for macOS and Linux, and with them the safety gate does not run. The files for Windows lie beside them, with `.windows` in the name, and have to take their place first:

1. Install [Python](https://www.python.org/downloads/) 3.11 or newer and [Git](https://git-scm.com/downloads/win).
2. Download the zip from the release page and unpack it into a new folder `winthos` in your user folder, for example `C:\Users\me\winthos`. Do not put it directly on the drive, such as `C:\winthos`: there every other account of this computer can change the files. A much longer name can be too long for Windows.
3. Type this in a PowerShell window, not in one of an administrator:

```powershell
cd $HOME\winthos
Get-ChildItem trees\oss -Recurse -Force -File -Filter *.windows.json | ForEach-Object { Copy-Item $_.FullName ($_.FullName -replace '\.windows\.json$', '.json') }

claude plugin marketplace add "$HOME\winthos\trees\oss\claude"
claude plugin install winthos-core@winthos-oss --scope user

codex plugin marketplace add "$HOME\winthos\trees\oss\codex"
codex plugin add winthos-core@winthos-oss
```

Do step 2 and 3 again for each new version, and leave the folder where it is.

### The safety gate in automatic modes

When your app asks you before each step, the gate asks too. In a mode that does not ask, such as `auto` or `bypassPermissions`, it refuses what it knows as dangerous, for example reading a key or starting a hacking tool. Scripts, tests and git run. To change that, write one line into `~/.config/winthos/gate.json`:

| Line | What happens in these modes |
|---|---|
| `{"full_access": "stop"}` | The default, also without the file |
| `{"full_access": "warn"}` | Nothing is refused. You only get a message |
| `{"full_access": "strict"}` | Every script is refused too |

`SECURITY.md` says what each choice does not catch.

### The check for secrets

It needs the free program [gitleaks](https://github.com/gitleaks/gitleaks). Without it nothing is scanned. Claude Code and Codex then show you one message in each chat, the other apps show nothing.

| System | Command |
|---|---|
| macOS | `brew install gitleaks` |
| Windows 11 | `winget install Gitleaks.Gitleaks` |
| Ubuntu | take the file for your computer from the gitleaks release page |

### Command line tools

**You cannot install the command line tools from here yet, and you do not need them to use the plugins.** This release has no Python wheel. The public repository and the zip hold only the plugins, without `pyproject.toml` and without a Python package. The full source checkout is not public.

The rest of this file up to "Security & License" is for maintainers who have the full source checkout. These commands work only at its root, where `pyproject.toml` is:

```sh
# pip
python3 -m pip install .

# pipx
pipx install --python python3.15 .

# uv
uv tool install --python 3.15 .
```

All 8 console entry points are installed on `PATH`:

- `winthos-harness`: Automatic capability routing, IDE/hook/MCP status, and session-pinned tool search (`auto | local | off`).
- `winthos-skills`: Shared cross-IDE skill library sync, parity, and catalog lookup.
- `winthos-scan`: Discovery of host capabilities and source plugin payloads. It only reads the host apps and writes its result into the engine workspace.
- `winthos-build`: Deterministic Track A (`local`) and Track B (`oss`) plugin tree compiler.
- `winthos-check`: Zero-write integrity verifier for generated trees and registries.
- `winthos-install`: Compare-and-swap plan, install, rollback, and cache-prune wrapper. `plan` and `install` require a full source checkout with a passing `acceptance-report.json` and matching `tests/test_construction.py` (wheel workspaces support `rollback` and `prune-caches` only); `--track oss` additionally requires verified `A2-distribution` acceptance.
- `winthos-daily-sync`: Cross-IDE daily sync, deterministic rebuild, and verification orchestrator.
- `winthos-cache-prune`: Safe, digest-pinned stale plugin cache pruner with restore/purge.

## Read-Only Package Data vs. Writable Workspace State

This section is for maintainers too. Installed wheels keep package code and bundled defaults (`assets/`, `mcp/`, `authored/skills.json`, `shared-skills/`, `bin/`) strictly read-only inside `site-packages`. Commands never write into `site-packages`. The standalone wheel bundles 24 shared skills discoverable via `winthos-skills find`, while full Tier A `winthos-skills check` parity (11 skills) also requires the OSS plugin bundle (`winthos-security-scan`, `clarity-editor`, `agent-modes`, `product-maker`, `problem-solver`, `critical-thinking`) and any separately installed external ecosystem skills.

- **Engine Workspace (`--engine-dir` / `WINTHOS_ENGINE_DIR`)**: Writable workspace where `winthos-scan`, `winthos-build`, `winthos-install`, and `winthos-daily-sync` initialize metadata and emit `out/` artifacts. When `--engine-dir` points to a fresh directory, a command that writes seeds the required scripts, assets, MCP declarations, and authored manifests there. `winthos-check` and the other read-only calls create nothing. Only when you start one with `python3 -m`, Python itself can store its bytecode beside the module.
- **Runtime State (`--state-dir` / `WINTHOS_STATE_DIR`)**: Writable runtime state for settings, session catalogs, and ledgers. Resolution order: `--state-dir`, `WINTHOS_STATE_DIR`, `WINTHOS_HARNESS_STATE_DIR`, `$XDG_STATE_HOME/winthos`, then `~/.agents/winthos`.

Example external-CWD usage:

```sh
winthos-harness --state-dir "$HOME/.local/state/winthos" status
winthos-scan --engine-dir "$PWD/ws-engine"
winthos-build --engine-dir "$PWD/ws-engine"
winthos-check --engine-dir "$PWD/ws-engine"
```

## Release Pipeline & Owner Privacy Provisioning

This section is for maintainers with the full source checkout.

Public OSS bundle builds (`01-winthos-skill-engine/release/`) enforce zero owner-identifier and zero local-path leakage. Private owner identifier patterns are never stored in source; instead, release scrubbing and residue checks load them from an untracked local JSON file pointed to by `WINTHOS_OWNER_IDENTIFIERS` (default `~/.winthos-release/owner-identifiers.json`, schema `winthos-owner-identifiers/1`). CI and automated tests supply synthetic identifier fixtures.

For release verification of a built bundle:

```sh
WINTHOS_SCANCODE_RAW=/path/to/scancode-raw.json python3 -m winthos_harness.release.verify_release \
  --root /path/to/build_root \
  --engine-dir /path/to/build_root/engine \
  --bundle-dir /path/to/build_root/bundle
```

## Security & License

- Winthos-authored source code and assets are licensed under the **MIT License** (see `LICENSE`).
- Third-party vendored skills and plugins retain their original licenses and attribution. Most are permissive; some content is under the share-alike license CC-BY-SA-4.0 (see `NOTICE` and generated `THIRD_PARTY_NOTICES.md` in OSS bundles).
- See `SECURITY.md` for security reporting, trust boundaries, and hook/gate guarantees.
