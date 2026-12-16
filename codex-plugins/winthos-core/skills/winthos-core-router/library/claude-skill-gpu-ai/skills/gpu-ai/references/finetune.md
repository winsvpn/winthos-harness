# Fine-tuning — extended reference

Worked examples and edge cases for `gpu fine-tune`. The safety rules are **not**
here: before any billable command, follow the **Money guardrails** in the skill
body. This file only adds flag detail and worked examples on top of the body's
fine-tune safe flow.

A fine-tuning job trains a LoRA/QLoRA adapter on a curated base model. It bills
GPU hours for as long as it runs, and it runs unattended — which makes
`--max-budget` and a cancel plan part of doing it properly.

## 1. Pick the base model

```bash
# The model catalog
gpu models list -o json

# One model's record — accepts a canonical id or any alias
gpu models get qwen2.5-7b-instruct -o json
```

`--model` must be a **curated tunable base id** — the tunable set is an
operator-maintained allowlist and is deliberately small (e.g.
`qwen2.5-7b-instruct`). A base that is not on the allowlist is rejected with a
`422` problem+json whose `detail` says the model is not tunable. Do not invent
Hugging Face paths: pass the customer-facing base id, not the upstream repo
name.

## 2. Prepare the dataset

The trainer takes a **JSONL chat dataset**. Either upload a local file as part
of job creation with `--dataset`, or pass the id of an already-uploaded file
with `--training-file` — one or the other, not both.

```bash
# Sanity-check the file locally before paying to discover it is malformed:
wc -l ./train.jsonl                                   # row count
head -1 ./train.jsonl | jq .                          # each line must be valid JSON
jq -e -s 'all(has("messages"))' ./train.jsonl >/dev/null && echo "chat rows OK"
```

## 3. Price the run

A job needs a GPU that clears the base model's minimum VRAM, so price that
class of machine — that is the rate the GPU hours are billed at:

```bash
gpu pricing --gpu-type h100_sxm -o json                       # $/hr for the class you expect
gpu pricing -o json | jq 'map(select(.available)) | sort_by(.price_per_hour)'
```

At the billable step, confirm per the **Money guardrails** in the skill body,
and present the `--max-budget` cap you intend to set alongside the rate.

## 4. Create the job

```bash
gpu fine-tune create \
  --model qwen2.5-7b-instruct \   # curated tunable base id — required
  --dataset ./train.jsonl \       # local JSONL, uploaded before the job is created
  --method qlora \                # lora | qlora (default qlora — 4-bit, cheaper, less VRAM)
  --max-budget 25 \               # HARD cap on GPU-hour spend in USD; 0 = no cap
  -o json
```

Hyperparameter variants:

```bash
# Reuse a file you already uploaded (no re-upload, no second copy)
gpu fine-tune create --model qwen2.5-7b-instruct --training-file file-abc123 -o json

# Larger-capacity adapter: higher rank costs more VRAM and more time
gpu fine-tune create \
  --model qwen2.5-7b-instruct --dataset ./train.jsonl \
  --lora-r 32 \                   # LoRA rank (default 16) — capacity of the adapter
  --lora-alpha 64 \               # LoRA alpha (default 32) — usually ~2x rank
  --lora-dropout 0.1 \            # LoRA dropout (default 0.05)
  --max-budget 25 \
  -o json

# Hint at a GPU preference (a hint, not a pin)
gpu fine-tune create --model qwen2.5-7b-instruct --dataset ./train.jsonl \
  --gpu-preference h100_sxm --max-budget 25 -o json

# Block in-process until the job reaches a terminal status (up to 2 hours)
gpu fine-tune create --model qwen2.5-7b-instruct --dataset ./train.jsonl \
  --max-budget 25 --wait-timeout 2h -o json
```

`--wait-timeout` defaults to `0`, so **`create` returns immediately** and the
job keeps running server-side. Returning from the command is not the job
finishing — and it is not the billing stopping either.

## 5. Monitor the job

```bash
# Current status, tuning method, and (once succeeded) the downloadable file count
gpu fine-tune get ftjob-abc123 -o json

# Status transitions plus training progress (step / loss / learning-rate)
gpu fine-tune events ftjob-abc123

# Page forward from a known event id instead of re-reading the tail
gpu fine-tune events ftjob-abc123 --after ftevent-xyz --limit 100

# Your jobs, most recent first — the "what is still running" check
gpu fine-tune list -o json
gpu fine-tune list --limit 50 --after ftjob-abc123      # cursor pagination
```

Terminal statuses are `succeeded`, `failed`, and `cancelled`. Poll `get` every
~30–60s for a long run rather than tight-looping, and use `events` to show the
user real progress (loss curve) instead of an opaque "still running".

## 6. Download the adapter

```bash
# Into the current directory
gpu fine-tune download ftjob-abc123

# Into a specific directory
gpu fine-tune download ftjob-abc123 --out ./adapters/ftjob-abc123
```

Only `succeeded` jobs have artifacts. You get the LoRA adapter —
`adapter_model.safetensors` + `adapter_config.json` — which is loaded *on top
of* the base model to serve the tuned variant; it is not a standalone model.
Download URLs are short-lived and freshly signed per call, so re-run the
command rather than reusing a URL you saved.

## 7. Cancel

```bash
gpu fine-tune cancel ftjob-abc123
```

Cancelling stops the job **and its GPU billing** — this is the emergency brake
for a run that is going nowhere or overrunning what the user agreed to.
Cancelling an already-terminal job is a no-op, so it is safe to call
defensively. The returned job has status `cancelled`.

## Edge cases

- **`422` "model is not tunable"** — the base id is not on the curated
  allowlist. Re-read the catalog; do not substitute an upstream Hugging Face
  path.
- **Malformed dataset** — a JSONL problem usually surfaces as a `failed` job
  after the upload, which means GPU time may already have been spent. Validate
  locally first (step 2).
- **`--max-budget` reached** — the cap is a spend ceiling, not a quality
  target: a job that hits it stops without a usable adapter. Treat a
  budget-terminated run as a re-confirm event per the **Money guardrails** in
  the skill body, not something to silently re-launch with a bigger number.
- **`--max-budget 0`** — no cap at all. Only use it when the user explicitly
  asked for an uncapped run, and say so when you present the command.
- **A job left running at session end** — an unattended fine-tune is still
  accruing GPU hours. Report it (`gpu fine-tune list -o json`) and give the
  user the exact `gpu fine-tune cancel <job-id>` line.
- **`lora` vs `qlora`** — `qlora` (the default) quantizes the base to 4-bit:
  cheaper and it fits smaller GPUs. Prefer it unless the user asked for full
  16-bit LoRA.
- **Any 4xx** — the API returns RFC 7807 problem+json; the human-readable
  reason is in `detail`. Read it before retrying anything.
- **Environment discipline** — a job created against `demo` is invisible to
  production and vice versa. Keep the `demo` prefix consistent across every
  command in a session.
