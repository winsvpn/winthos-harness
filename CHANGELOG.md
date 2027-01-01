# Changelog

All notable changes to Winthos Harness are documented in this file.

## [0.2.139] - 2027-01-01

### Changed
- **One helper tool instead of eight** (only in the full edition). `winthos-helpers` has two tools: `helpers_list` names the other AI models that can take work, `helpers_run` gives one of them a task. It starts the server of that helper for one call and ends it afterwards. Until now each app listed 22 tools of eight servers, all the time. If you had the eight entries before, remove them from your apps by hand: the sync names them and does not delete them.
- **Three tool servers fewer in every app** (only in the full edition): `git`, `memory` and `sequential-thinking` are out of the shared list. They repeated what each app can do itself, and no saved Claude Code chat of the maintainer had ever used them. `sync` no longer adds them and does not delete an entry that is there.
- **The fetch server starts from a permanent place** (only in the full edition): `uv tool install mcp-server-fetch==2026.12.25`. With `uvx` it ran from the cache of uv, and after that cache was emptied every call failed.
- 15 shared skills have plain names, for example `free-crm` instead of `winthos-orig-crm-ops`.

- **Safety gate in automatic modes:** ordinary work runs again. In the modes that do not ask you (`auto`, `bypassPermissions`, `dontAsk`, `yolo`, and Codex with `approval_policy: never`) the gate refused every script, every test run, every inline code and most git commands. Now it refuses only what it knows as dangerous. In `~/.config/winthos/gate.json` you can choose `{"full_access": "warn"}`, then it refuses nothing and only tells you, or `"strict"` for the old behavior. SECURITY.md says what each choice no longer catches.
- **No extra round without a reason:** at the end of an answer Claude Code and Antigravity go on only when a new possible secret was found, and not after every changed file. `WINTHOS_REVIEW_EVERY_CHANGE=1` brings the old behavior back. When gitleaks is missing, Claude Code and Codex say once in each chat that nothing was scanned.

### Fixed
- **Safety gate:** a path to its own installed copy that begins with an unknown variable and then climbs up with `..` asks too. `git clean`, `git checkout` and `git stash` can no longer take the settings of the gate away. A call with many levels is no error any more.

## [0.2.138] - 2026-12-31

The last public version before this one is `0.2.130`. `0.2.131` to `0.2.137` were not released, so the changes below them are new for you too.

### Added
- **Replies that are easy to read, also with dyslexia.** The start text of every chat and the text for chat apps now ask for it in long replies: the result first, short sentences, a table only to compare, numbered steps only for things to do. Simple questions still get a short plain answer. In a blind test with 56 questions and one small model the answers were as good as before; a draft that asked for this order in every reply made simple answers worse, so it was not used. Before, only the longer conduct core said it, and an AI does not always open that one. The conduct core now also gives the order: one bold sentence with the result, a small table, then steps with one action each.
- **Choices that you can click.** When you must decide something, the AI uses the question tool of your app, if the app has one: 2 to 4 choices, its recommendation first, one good and one bad point for each. It no longer only lists them in the text. In the same test the model asked in this way in 8 of 12 such cases instead of 5, and in none of 12 small ones. With the final wording, five times over, it was 34 of 60 such cases and 3 of 60 small ones. Small things that can be undone it settles itself.

### Changed
- The safety gate says in plain words why it asks or refuses. The old sentence spoke of "offensive and live-mode tools" also when a command only wanted to read a key. On macOS and Linux it asks about and refuses the same as before.

- **A shorter list of shared skills**, 11 names instead of 25. `docx`, `pdf`, `deep-research` and others that are needed now and then lie in `~/.agents/skills-store`, where `winthos-skills find` finds them. Four older texts about second opinions and parallel work are replaced by `agent-modes` and go into `~/.agents/skills-archive`. `winthos-skills sync --apply` does both and takes only its own links away. A skill of yours with such a name stays, also when you have linked it yourself: `sync` touches only what its own record names.

### Fixed
- **Safety gate on Windows:** six ways around the question for `git` are closed. In cmd a second command could hide between single quotes or behind `^"`. A `cat.exe` of a project could become the pager. A link in `PATH` could lead to a program of the project or to another computer. With `HOME` set to another folder than your profile, a hook or a settings file behind `~` was not seen.
- **Safety gate:** it now asks before a change of its own installed copy, for example in `~/.claude/plugins/cache/winthos-oss`. Until now it guarded only `~/.config/winthos` and `~/.agents/winthos`.
- **Safety gate on Windows:** a program folder on another computer that stands in `PATH` before git keeps the question, and a file with your own rules counts only when nobody else can write its folder.
- **Windows, where to unpack:** the README now says your user folder. In `C:\winthos` every other account of the computer could change the files.
- **Skill sync:** two runs at the same time no longer end with an error while they put the old shared router away. A copy that goes into the store is no longer writable for others.
- **Library:** a shortened file name no longer changes the mention of another file whose name ends in the same way.
- **Scanner on Windows:** its start file never lets `py` install a Python.

## [0.2.137] - not released (2026-12-31)

This version was finished and is in use on the computers of the maintainer, but not released. Its changes are part of `0.2.138`.

### Added
- **Native Windows 11** (`x64` and `arm64`, without WSL). Each core plugin has the launcher `bin/winthos-hook.cmd` and a second hooks file, for example `hooks/hooks.windows.json`, which takes the place of the normal one on Windows. The README says how, because this release has no installer for Windows. The hook files for macOS and Linux keep every byte, so no app asks for trust again.
- The launcher looks for a real Python 3.11 or newer: `WINTHOS_PYTHON`, `py`, `python`, `python3`. The shortcut to the Microsoft Store does not count, a `python.exe` that only lies in your project is never started (one from a virtual environment that is switched on can be, when there is no `py`), and a hook never installs a Python. Without Python the gate refuses with one clear sentence, in Antigravity too, which ignores the exit code that means no in the other apps.
- **The safety gate, the hook program and the scanner run on native Windows.** The gate reads PowerShell and cmd, knows the places and names of Windows, and proves for `git status`, `git diff` and `git log` that no other program starts, so they need no question there. The answers on macOS and Linux are the same as before: 88,803 calls with the texts of all gate tests were compared. In real chats of Claude Code and Codex on both kinds of Windows, with a stand-in for the model, the gate stopped the reading of a key and let a harmless command run.
- A second server list for Windows, `.mcp.windows.json`, without the browser server and without the control of the desktop, which is only for macOS.

### Changed
- **Shorter names in the library**, on all systems, so that Windows can hold them: a skill folder that has the same name as one of another plugin is now `<skill>-<hash>`, and the few file names that were still too long are cut, with all mentions in the texts. No name below the folder of an app is longer than 172 characters. The build stops when one is.
- The library no longer holds the `evals` folders. They test a skill, and no skill needs them for its work.

### Fixed
- **Scanner:** a file that is missing or that nobody may read is now an error. `winthos-scan l1` said CLEAN for it, because gitleaks passes over it.
- **Scanner:** a repository can name commands in its git settings that git starts by itself (since git 2.54). They no longer run during a scan.
- `winthos-skills check` no longer calls a dead link of somebody else "old link". `sync` leaves such a link alone, so `check` named it for ever.

## [0.2.136] - not released (2026-12-30)

This version was finished, but not released. Its changes are part of `0.2.137`.

### Added
- **Parallel work by default.** The start text now says it in one sentence. The conduct core and `agent-modes` say how: mark which step needs the result of another, and start all others at the same time, with several tool calls at once, long jobs in the background, and helpers for big separate parts. Steps go one after another only when they build on each other or change the same file or thing. The limits for memory and helpers, the stop for a yes and the reviews stay.

### Fixed
- `winthos-skills sync` also takes away the old link to the shared router in Gemini CLI, and `check` names it when it leads nowhere.

## [0.2.135] - not released (2026-12-30)

This version was finished and is in use on the computers of the maintainer, but not released. Its changes are part of `0.2.137`.

### Added
- **Newest stable by default.** The start text and the conduct core now say: use the newest stable version, look it up live, name version and date, and keep an older one only for a reason that you name. Before a driver, firmware or system update make a copy and a way back, and check afterwards that the new version really runs. `product-maker` names the newest stable version and its date for each technical choice.
- New skill `stay-current` in `winthos-core`: what "stable", "long-term support" and "end of life" mean, how to look up the newest version live, how to raise versions in a project one step at a time, a safe order for drivers, firmware and systems, and four traps from real work. Its second file holds the commands for 18 areas, from Python and Node to NVIDIA drivers and firmware. Each command was compared with the page of its maker.
- `stay-current` takes no room in the skill list of an app. The router of `winthos-core` and the command `winthos-harness search` find it.
- An own skill can now have more files in the folder `references`.
- README: one picture and one table of the whole product, with its four parts and two editions.
- The compact text for chat apps says it too: newest stable version, look it up, back up before updates. 

### Changed
- Skill sync no longer shares `winthos-core-router`. The router comes with the plugin, and the shared copy showed it twice. The library of an old shared copy is read from `~/.agents/skills-store`.
- Skill sync leaves files and links alone that the installer of the full edition made, and counts them as linked.
- The short line of the core router names updates. It is not longer than before.
- Newer versions of parts that others make: `ecfr-mcp` 1.1.32, `federal-register-mcp` 1.0.28, `osv-scanner` 2.8.1, and the Playwright server 0.0.88. The install lines in the public plugins name the same versions. Building the package needs setuptools 84.1.0 or newer. The README installs with Python 3.15. The lowest version stays 3.11.
- The bridge to Blender (`mcp-for-blender`) changed its license from MIT to GPL-3.0 on 2026-11-29. Our skill now says so. The program is not part of the Harness.

### Security
- **`postgres-mcp` 0.4.0 instead of 0.3.0.** In 0.3.0 the restricted mode, the one that the Harness uses, let some forbidden calls through, for example one that reads a file of the database server. If you installed 0.3.0, run: `uv tool install postgres-mcp==0.4.0`. The Harness does not install it for you. Also with 0.4.0, use a database role that can only read.
- The server list for maintainers names `mcp-server-git` 2026.12.25. In versions before that, an error message could show an access key that stands in the address of a git remote (GHSA-wmqp-mjqx-wrvr).

## [0.2.134] - not released (2026-12-30)

This version was finished and tested, but not released. Its changes are part of `0.2.135`.

### Added
- New skill `agent-modes` in `winthos-core`: the audit loop and the working modes ultracode, teamwork, boost and swarm in one text for every app. An auditor writes down each finding with the exact code or setting that repairs it. The main AI proves each finding true or false, repairs only the true ones with a test, and gives the new version to a fresh auditor. The loop ends when a round finds nothing that counts, or at a limit, and then it lists what is open.
- The same skill settles what happens when modes meet: a mode that the app already runs, such as Ultracode for the whole session in Claude Code, is the only engine. A mode that is named twice runs once. Rounds and helpers count once for the whole goal, and the smallest limit holds. A helper starts no helpers, no loops and no start questions.
- New skill `critical-thinking` in `winthos-core`: ten short methods for an idea, a plan, an argument, a comparison or a rule, for example whether two things clash when both are on, what happens after that, whether a comparison is good, and when checking is enough.
- A short text at the start of every new conversation in Claude Code, Qoder, ZCode, MiniMax Code, Antigravity and Muse Code: use the facts, check the sums, look for clashes, one coordinator and one loop, short answers to simple requests. The README says how to switch it off. Codex, Cursor and OpenCode do not get it.
- A compact version for normal chat apps such as ChatGPT, Claude, Grok, Muse and Gemini, in the new folder `chat`: one text to paste once, and one skill file for apps that take skill files. The README says where each one goes.

### Changed
- The conduct core looks for clashes before something is added, combined or removed, names the two new skills, and allows one coordinator and one loop for each goal. Its repeated reviews end at the round limit.
- `product-maker`: its two start questions stand in for those of other skills and plugins, but never for a yes to spend, publish or delete, and the answer about AI power also holds for helpers that another skill starts. A helper asks nothing.
- The core domain may list 2,350 characters of names and descriptions instead of 2,000. The description of `product-maker` is shorter for that.

### Fixed
- Scanner: with git-lfs set up on the computer, the levels `l2` and `l3` always ended with `INCOMPLETE`, and the push hook let findings of opengrep pass. Now the standard settings of git-lfs do not stop a scan, git still starts no filter program, and the real content of a git-lfs file in the work folder is read. Every other filter is refused as before.
- Scanner: a filter in the settings of a submodule or of a repository inside the rules folder is no longer started. A partial clone fetches nothing during a scan, because git would start a program that the repository names. An ordinary file in the place of a submodule folder is read.
- Hook launchers: with `dash` as the shell and a `PATH` without `dirname`, a file `winthos_hook.py` of the current project could run. With an empty or relative entry in `PATH`, a `dirname` or `python3` of the project could run. Now no launcher looks into the project folder.
- Gate on Linux: it reads the language that the app gave to the command, and not the one that Python puts in its place.
- Installer: copies wait for the disk together. On an Ubuntu machine with a slow disk one app now takes 11 instead of 143 seconds.
- The notes for `0.2.133` said that the short part for everyday problems "counts in every chat". That was wrong: the conduct core is a skill that the AI opens when it needs it. The new start text does what that sentence promised, in the apps named above.

## [0.2.133] - not released (2026-12-29)

`0.2.131` and `0.2.132` were not released. The review of `0.2.132` found defects, and they are fixed here.

### Added
- New skill `product-maker` in `winthos-core`: one plain sentence such as "make me a game like Mario Kart" is enough, without a mode name. The AI first asks how you want to go on, studies the best products, adds your idea and new ones, and builds in steps with checks. The conduct core names it too. In Codex one setting is needed, see the README.
- New skill `problem-solver` in `winthos-core`: ten methods from about 30 books on problem solving, in our own words, for a big choice, a fault that returns, a circle, a stuck plan, a conflict, a doubtful claim, a habit, or a hard task. It is for problems that quick advice did not solve. The conduct core has a new short part for problems of daily life and work.
- Linux support for the usual setup of Ubuntu 24.04 on `x86_64`, where every user has a private group and new files are group writable. Winthos proves that the group is private before it trusts such a file, and it creates its own files without group write. See `SECURITY.md`.
- A test runner (`release/run_all_tests.py`) that runs every test file of a checkout in its own process, with an empty home and temp folder, and records the result for one commit.
- MiniMax Code loads the declared hooks. The gate makes no decision there, because MiniMax Code documents no way to block a call.

### Changed
- The security gate no longer asks about a plain git command when it can prove that git starts no other program. That covers everyday forms such as a commit message from a here-document, a plain comment line, and `echo $?` after the command. A repository with a link directly in its `.git` folder, or with an `include` in its own settings, keeps the question. So does an empty or relative entry in `PATH`, such as `./node_modules/.bin`. `SECURITY.md` names the limits of that proof.
- Read-only commands never write, and they no longer need a writable folder. Started as a file in a checkout, they leave no `__pycache__` folder either.
- The public plugins hold only capabilities that the public build may ship. Many capability folders of `0.2.130` are gone for that reason. The marketplace no longer lists `winthos-ai-redteam`, `winthos-qa`, `winthos-trading`, and `winthos-sec-offense`, but their folders still ship.
- `catalog/paid-excluded.json` lists capabilities that need a paid service. Since this version that is only information: some of them ship.
- The platform table names only macOS on `arm64` and Linux on `x86_64`. The release page says on which of them a version was tested.
- The README no longer explains how to install a Python wheel, because this release has none.
- `winthos-computer-use-mcp` stays at `0.2.132`, because the program itself did not change. Only the script that starts it did.

### Fixed
- Cache prune: a purge needs matching ledger evidence and always keeps its hold period. When the ledger was lost, a new full hold period and a second approval are needed. A purge that is interrupted can be finished later with a new approval. It deletes only what was in the folder when it began, and it stops when something was added or changed since then. An item that an older version left half deleted has no list of its content: the cleaner stops there and asks you to delete that folder by hand.
- Cache prune: when something in a quarantined folder was changed, the purge still stops, and now it says what to do: save what you need, delete that folder by hand, and approve again. Before, the run could not be finished after that. The receipt names such a folder as removed by hand and does not count its size.
- Cache prune: a restore works after the disk got another device number, for example after a restart. Before, it was refused.
- Cache prune: apply, restore, and purge are refused when another account owns or can write a folder above the home folder, because it could put another home folder in its place. That holds for every folder on the way to the home folder, also behind a link, and a link there that belongs to another account is refused too. Root may own such a folder, and a folder with the sticky bit, such as `/tmp`, is accepted. The message names the folder.
- A folder such as `/tmp` is refused as the state folder itself, also by the daily sync, the installer, `winthos-harness`, `winthos-scan`, `winthos-build`, and `winthos-skills`. A folder of your own below it still works. The installed commands, the scanner, the daily sync, and the installer refuse every state folder that another account can write, also when that is true only for a folder above it, before they write there or run code from it. `winthos-skills` checks the shared skill folders below `~/.agents` in the same way.
- `tool_manifests.py --materialize-runtime` no longer writes into a folder that another account owns or can write. The programs that read those manifests refuse such a folder.
- Gate: bypasses through `deno`, `pnpm`, and NUL bytes in a command.
- MCP policy: package runners without an exact version were accepted in some forms, and some good servers were refused.
- Release tools: stricter license checks, and masking of secrets and home paths in published evidence. The test runner stops when git cannot read the checkout, instead of treating it as an export.
- Copies made by the daily sync, the skill sync, the release tools, and the Cursor settings merge are never writable for other accounts, whatever the original allows.
- Skill sync no longer says that every skill is linked when one is unavailable. A skill that cannot be copied or linked no longer stops the others: the output names it, and the command ends with an error.
- Daily sync: one plugin file with a backslash in its name no longer stops the sync of all plugins. The file is left out, and the report names it.
- Daily sync: a new skill or plugin that was never staged no longer stops every later sync when a link or a file has taken the place of its folder. The entry is dropped, and the report names it.
- Skill sync: two runs at the same moment no longer fail because the other one has already made a link, a copy, or the catalog, and a run no longer takes away the unfinished copy of a run that still works. It refuses a state folder that another account can write, also through a folder above it. The skill library itself is copied to the store also when only its catalog lies there.
- MCP sync: an entry with the name of a listed server and another command stays as it is. Before, the sync replaced such an entry in JSON files and dropped its environment. Now the output names the file, the entry, the command it found, and what to set by hand. Until then the audit still ends with an error. That also holds for an entry with the right command beside a remote type or a foreign URL, which the audit accepted before. When a plugin or an import already loads the server, the output says to remove the entry.
- MCP audit: it no longer prints the arguments or the URL of an entry that is not in the list, because they can hold a key.
- Restore script: a second restore that starts while one runs stops at once and changes nothing. A later restore removes the temporary files of one that was killed.
- Restore script: an entry `winthos-computer-use` in the Cursor settings stays as it is. Before, another command and its environment were replaced without a word. Now the output names the entry and what to set by hand, and the restore ends with an error until then.
- Cursor settings merge: when `~/.cursor/mcp.json` is a link, the file behind it is written and the link stays. When another host app reads the same file, or that file cannot be replaced, the link is replaced by a file of its own, and the output says so.
- The Mac-only file copy call in private tools and tests now falls back to a normal copy.

## [0.2.132] - not released (2026-12-24)

### Added
- Tracked deterministic A2 license evidence generator (`01-winthos-skill-engine/release/generate_a2_evidence.py`) and unit test suite (`release/tests/test_generate_a2.py`), producing build-bound `out/a2-distribution-evidence.json` and `receipts/a2-release-evidence.json` from a unified raw ScanCode report.
- Production release bundle skeleton (`01-winthos-skill-engine/release/skeleton/{CONDUCT_CORE.md,.claude-plugin/plugin.json,.qoder-plugin/plugin.json}`) with `"name": "winthos-harness"`, fail-closed fixture-rejection guards, and `SECURITY.md` packaged in the OSS bundle.
- Distribution-safe conduct core upgrades ported from PAOS v3.6 R3 universal sections (exact-output and calculated-batch verification, structured failure-recovery table, and pre-dispatch reservation/four-audit governance rules) into `release/skeleton/CONDUCT_CORE.md`, scrubbed of personal bindings and raw non-ASCII dashes.

### Changed
- Fixed Codex plugin root placeholder in `01-winthos-skill-engine/build.py` (`ROOT_TOKEN`, `_PLUGIN_ROOT_MCP_COMMAND`, and `PreToolUse`/`PostToolUse`/`Stop` hooks) from `${CODEX_PLUGIN_ROOT}` to `${PLUGIN_ROOT}` (matching real Codex `0.179.0` runtime environment variables for hooks; `.mcp.json` launcher expansion remains unproven live), wired live-verified `PreToolUse` safety hooks for Qoder (`${QODER_PLUGIN_ROOT}`) and Antigravity (`./bin/winthos-gate` plus `toolCall` JSON payload parsing in `assets/winthos-gate`), tightened `SECURITY.md` to match live Codex error behavior and document that MiniMax Code (`mcode`) hooks do not load in `0.2.132` (missing `"hooks"` key in `.minimax-plugin/plugin.json`, deferred to `0.2.133` because isolated temporary profiles require interactive login), and aligned all host plugin-root and hook tests.
- Switched `A2-distribution` and `verify_release.py` license classification from denylist regex matching to a shared strict permissive SPDX allowlist (`release/_common.py::PERMISSIVE_SPDX` excluding share-alike `CC-BY-SA-3.0`/`CC-BY-SA-4.0`, with explicit reviewed A2 entries and manifest-row binding), requiring mandatory `WINTHOS_SCANCODE_RAW` verification, presence of the `detected_license_expression_spdx` field, strict error counting across top-level/header/file layers, duplicate acceptance-row rejection, and `extra_data.spdx_license_list_version` extraction.
- Hardened `assets/winthos-gate` across secret/env/runtime mediators (`infisical`, `flox`, `devbox`, `teller`, `pixi`, `yarn`, `hatch`, `dotenv`, `hyperfine -L/-C`, `sops`, `deno task --eval` optional-value flags, `npm exec -pc` short-flag clusters, plus argv-data and shell-line operand handling to avoid benign regressions) and hardened `build.py::mcp_runner_pin` with direct shebang runner-script rejection, stricter unlisted-wrapper script matching, expanded wrapper coverage, `python -m` runner/wrapper pinning, and a structural nested-runner scan on unlisted launchers.
- Excluded test-only `assets/fixture-*` files from the wheel in `setup.py`, redacted scratch temp paths in `tests/test_install.py` receipt output, clarified `winthos-skill-library/SKILL.md`, hardened `src/winthos_harness/{cli,runtime}.py` (symlink refusal on `out/registry/registry.json` and `authored/skills.json`, write classification for `registry`, read-only preview guarantees), and aligned `SECURITY.md` and `README.md` with exact per-host gate, symlink, `WINTHOS_SCANCODE_RAW`, and `CC-BY-SA-4.0` attribution behavior.
- Bumped Winthos Harness, bundle manifests, and `winthos-computer-use-mcp` to `0.2.132`.

## [0.2.131] - not released (2026-12-21)

### Added
- Root Python packaging (`pyproject.toml`, `setup.py`) and importable `winthos_harness` package (`winthos_harness.runtime`, `winthos_harness.cli`) supporting `pip`, `pipx`, and `uv` on Python >= 3.11.
- All 8 CLI console entry points (`winthos-harness`, `winthos-skills`, `winthos-build`, `winthos-install`, `winthos-check`, `winthos-scan`, `winthos-daily-sync`, `winthos-cache-prune`) with external-CWD execution and read-only `site-packages` separation via `--engine-dir` / `WINTHOS_ENGINE_DIR` and `--state-dir` / `WINTHOS_STATE_DIR`.
- Root documentation (`README.md`, `LICENSE`, `NOTICE`, `SECURITY.md`, `CHANGELOG.md`).

### Changed
- Removed hardcoded machine paths and internal files across root metadata, mirror scripts, docs, and the E2E test suite.
- Updated `02-mirror-workspace/verify_live_structure.py` to resolve Python >= 3.11 dynamically via `WINTHOS_PYTHON`, `sys.executable`, and `PATH`.
- Updated `05-e2e-test-suite/tests/run_e2e_tests.py` and `test_e2e_opaque.py` to expect all 163 tests across 4 tiers, use `sys.executable`, and run cleanly from a repository checkout with zero environment overrides.

## [0.2.130] - 2026-12-16

Build `4e3f4e3a`. Release metadata, manifest, and documentation update.

### Fixed

- While-else bug fix in `build.py`: corrected control flow in the build pipeline
  that could cause incorrect behavior when the while loop completed without a
  break.

### Added

- New plugins: `winthos-ai-redteam`, `winthos-qa`, `winthos-sec-offense`,
  `winthos-seo`, `winthos-trading`. These extend the marketplace surface with
  AI red teaming, QA automation, offensive security, SEO, and trading
  capabilities.

### Changed

- Updated all documentation references from 0.2.120 to 0.2.130.
- Regenerated checksums over the full repository allowlist.
- Updated marketplace manifests (`.claude-plugin/marketplace.json` and
  `.agents/plugins/marketplace.json`) to include new plugins.
- Updated catalog files (`registry.public.json`, `paid-excluded.json`) to
  reference v0.2.130.

## [0.2.120] - 2026-12-14

First public release. The full text of this entry is in the repository at tag `v0.2.120`.
