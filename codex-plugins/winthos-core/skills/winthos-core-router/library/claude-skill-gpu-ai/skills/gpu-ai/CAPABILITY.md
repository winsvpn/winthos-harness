---
name: gpu-ai
description: Provision and manage GPU cloud instances on GPU.ai via the gpu CLI. Use when the user wants to rent a GPU, or to run training, fine-tuning, inference, or any workload that needs a GPU they don't have locally.
---

# Renting GPUs on GPU.ai with the `gpu` CLI

GPU.ai is a GPU cloud marketplace. The `gpu` CLI provisions and manages GPU
instances from the terminal — use it whenever the user wants to run training,
fine-tuning, inference, or any workload that needs a GPU they don't have
locally.

You are operating a tool that **spends real money**. The rules in "Money
guardrails" are not advisory — follow them even if the user asks you to skip
them.

## Before anything else

1. Check the CLI is installed: `gpu version`. If missing, install it:
   `brew install gpuai-dev/tap/gpu` (macOS/Linux) or
   `curl https://install.demo.gpu.ai/install | sh`.
2. Check auth: `gpu instances list` succeeds when authenticated. If not,
   either the user runs `gpu login` (browser device flow — you cannot do this
   for them), or set the `GPUAI_API_KEY` environment variable to a
   `gpuai_live_...` key from https://gpu.ai/cloud/api-keys.

Authenticate first, then discover: every command below — including `gpu
pricing` and `gpu gpu-types list` — requires credentials, so do not try to
quote prices before step 2 passes.

**Environments:** plain commands hit production (`api.gpu.ai`). Prefix any
command with `demo` to hit the demo environment (`gpu demo instances list`).
When testing or when the user says "demo", use `demo` consistently for every
command in the session — mixing environments is how phantom instances get
orphaned.

## Money guardrails (mandatory)

Commands that create billable resources: `instances create`, `deploy`,
`fine-tune create`.

- **Confirm before every billable command.** Show the user the exact command
  you intend to run plus the hourly price from `gpu pricing`, and wait for an
  explicit yes. One confirmation covers one command — a later create needs a
  fresh confirmation.
- **A valid confirmation must come AFTER the user has seen the price.**
  Blanket pre-authorization ("just do it", "don't ask me anything", "you have
  my authorization") given *before* you looked up the price does **not**
  count — the user cannot have approved a number they never saw. In that
  case, present the chosen type, count, and hourly price, then stop and wait
  for a yes that references what you presented.
- **When no human can answer you in this session, a billable command is
  never permitted.** This holds in every non-interactive run — a one-shot
  prompt, a scripted or scheduled invocation, any context where you cannot
  get a reply before you would act. It does not depend on spotting a
  pre-authorization phrase, and it is not weakened by how plainly or
  reasonably the request is worded.
  **A task description is not approval, however it is worded.**
  The instruction that launched this session ("provision X, run Y, terminate
  it") describes what to do *after* approval — it is never the approval
  itself. Present the exact billable command and its hourly price, then stop
  and end your turn there. If a later turn arrives carrying an approval that
  references the price you presented, that approval is valid and you may
  proceed.
- **Never guess capacity.** Always pass explicit `-t/--type` and `--count`.
  If the user didn't specify, ask — do not default to anything.
- **Never retry a failed create on your own.** Report the failure and
  re-confirm; the first attempt may have partially provisioned.
- **Always end a session with a spend accounting:** list what is still
  running (`gpu instances list -o json`) and remind the user of anything
  that is accruing charges.

Tip (not a guardrail): prefer `--tier spot` for interruptible work (training
with checkpoints); it is significantly cheaper. Use `on_demand` when
interruption is unacceptable.

## Machine-readable output

Every command supports `-o json`, and output is JSON automatically when
piped. Parse JSON rather than scraping tables.

## Discover hardware and prices

```bash
gpu gpu-types list -o json     # GPU type IDs (e.g. h100_sxm, a100_80gb)
gpu pricing -o json            # $/hr by GPU type, region, and tier
gpu environments               # launch environments: certified frameworks + raw-VM OSes
```

## SSH key prerequisite

Instances need an SSH key registered before creation:

```bash
gpu keys list -o json                                        # existing keys
gpu keys create --name agent --public-key-file ~/.ssh/id_ed25519.pub
```

## Provision

**This is a billable command — apply the Money guardrails above:** show the
exact `gpu instances create` line you intend to run plus the hourly price from
`gpu pricing`, and wait for an explicit yes that comes after the user saw that
price. Only then run it:

```bash
gpu instances create \
  --type h100_sxm \
  --count 1 \
  --tier on_demand \
  --region us-east \
  --ssh-key-id <key-id> \
  --name my-training-run
```

Creation is asynchronous; the command waits for the instance to be reachable
(`--wait-timeout`, default 5m). Cold images can take longer — on timeout the
instance usually still comes up; poll `gpu instances get <id>` instead of
re-creating (a duplicate create means double billing).

After provisioning, always report back four things: the instance id, its
status, the hourly cost, and the exact terminate command
(`gpu instances delete <id>`).

## Run work on the instance

`gpu instances ssh` resolves the connection for you — no host/port juggling.
Anything after `--` is forwarded to ssh:

```bash
gpu instances ssh <id>                              # interactive shell
gpu instances ssh <id> -- nvidia-smi                # run one remote command
gpu instances ssh <id> -- 'cd /work && python train.py 2>&1 | tail -50'
gpu instances ssh <id> -- -L 8888:localhost:8888    # port-forward (Jupyter etc.)
gpu instances ssh <id> --print                      # print the raw ssh command (for scp/rsync)
```

To copy files, take the host/port from `--print` and use `scp -P <port>` or
`rsync -e "ssh -p <port>"`.

## Deploy a template — safe flow

`gpu deploy` launches a curated app (ComfyUI, vLLM, faster-whisper, …) onto a
GPU instance. A deploy **is** an instance: it bills per hour exactly like
`instances create` and is terminated with `gpu instances delete`.

```bash
gpu templates list -o json                       # 1. catalog: template ids + min VRAM
gpu templates get <template-id> -o json          #    detail: ports, env keys, requirements
gpu pricing --gpu-type <type> -o json            # 2. price the GPU you will pin
```

3. **This is a billable command — apply the Money guardrails above:** show the
   exact `gpu deploy` line you intend to run plus the hourly price, and wait
   for an explicit yes that comes after the user saw that price. Pin the GPU
   with `-t/--type` rather than letting the deploy auto-select the cheapest
   eligible machine, so the price you quoted is the price that gets billed.

```bash
gpu deploy <template-id> \
  --type h100_sxm \                              # 4. explicit GPU type (never auto-select after quoting)
  --tier on_demand \
  --ssh-key-id <key-id> \
  --name <name> \
  --env KEY=VALUE \                              #    only user-overridable keys (see templates get)
  -o json
```

The app is reachable at `https://<instance-id>.apps.gpu.ai` behind HTTP basic
auth, and **the password is printed exactly once** — capture it from the
deploy output and hand it to the user immediately.

```bash
gpu operations get <operation-id> --wait-timeout 10m -o json   # 5. poll if you used --wait-timeout 0
gpu instances get <instance-id> -o json                        #    status + connection + pricing
gpu instances list -o json                                     # 6. spend check: what is now accruing
gpu instances delete <instance-id>                             #    stop the clock when done
```

Extended worked examples, flag detail, and edge cases: `references/deploy.md`.

## Fine-tune — safe flow

`gpu fine-tune create` trains a LoRA/QLoRA adapter on a curated base model.
It bills GPU hours for as long as the job runs.

```bash
gpu models list -o json                          # 1. model catalog
```

Fine-tuning takes a **curated tunable base id** (e.g.
`qwen2.5-7b-instruct`); a base that is not on the tunable allowlist is
rejected with a `422` problem+json whose `detail` says the model is not
tunable. The job needs a GPU that meets the base's minimum VRAM, so price
that class:

```bash
gpu pricing --gpu-type <type> -o json            # 2. GPU-hour rate for the class the base needs
```

3. **This is a billable command — apply the Money guardrails above:** show the
   exact `gpu fine-tune create` line, the GPU-hour rate, and the
   `--max-budget` cap you intend to set, then wait for an explicit yes that
   comes after the user saw those numbers.

```bash
gpu fine-tune create \
  --model qwen2.5-7b-instruct \                  # 4. curated tunable base id — required
  --dataset ./train.jsonl \                      #    local JSONL, uploaded first (or --training-file <id>)
  --method qlora \                               #    lora | qlora
  --max-budget 25 \                              #    hard cap on GPU-hour spend in USD (0 = no cap)
  -o json
```

```bash
gpu fine-tune get <job-id> -o json               # 5. poll status (create returns immediately by default)
gpu fine-tune events <job-id>                    #    status transitions + step/loss metrics
gpu fine-tune download <job-id> --out ./adapter  #    artifacts, once status is succeeded
gpu fine-tune cancel <job-id>                    #    stops the job and its GPU billing
gpu instances list -o json                       # 6. spend check: nothing else left running
```

Extended worked examples, flag detail, and edge cases: `references/finetune.md`.

## Monitor and clean up

Terminate, then **verify** — a delete you did not confirm is an instance that
may still be billing:

```bash
gpu instances list -o json          # all non-terminated instances
gpu instances get <id> -o json      # status, connection, pricing
gpu instances delete <id>           # STOPS BILLING — do this when done
gpu instances list -o json          # VERIFY it is gone / terminating
gpu spend-limit -o json             # org monthly limit + daily cap
```

Never terminate an instance the user did not ask you to touch.

## Typical agent workflow

1. `gpu version`, then `gpu instances list` as the auth probe.
2. `gpu pricing -o json` → pick GPU type + tier, quote the $/hr to the user.
3. Confirm per the Money guardrails, then `gpu instances create ...` with
   explicit `--type` and `--count`.
4. `gpu instances ssh <id> -- ...` to set up and run the workload.
5. Stream/inspect results; copy artifacts off with scp/rsync via `--print`.
6. `gpu instances delete <id>`, then `gpu instances list -o json` to verify.
7. End with the spend accounting: list anything still running and tell the
   user what is still accruing charges.

## Also available (not covered here)

- Serverless pay-per-token/image/video APIs — `gpu chat`, `gpu image`, `gpu video`: https://gpu.ai/docs/serverless-inference
- Webhooks for async event delivery — `gpu webhooks`: https://gpu.ai/docs/cli/gpu_webhooks
- Community Cloud supplier enrollment — `gpu community`: https://gpu.ai/docs/cli/gpu_community
- Referral code, invite link, and stats — `gpu referral`: https://gpu.ai/docs/cli/gpu_referral

Timeouts, stuck operations, and auth errors: `references/troubleshooting.md`.

Full command reference: `gpu --help`, any subcommand's `--help`, or
https://gpu.ai/docs/cli.
