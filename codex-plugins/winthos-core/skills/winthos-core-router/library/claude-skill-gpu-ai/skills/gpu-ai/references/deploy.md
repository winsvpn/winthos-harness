# Deploying application templates — extended reference

Worked examples and edge cases for `gpu deploy`. The safety rules are **not**
here: before any billable command, follow the **Money guardrails** in the skill
body. This file only adds flag detail and worked examples on top of the body's
deploy safe flow.

A template deploy **is an instance**. It reuses the same async operation FSM as
`gpu instances create`, bills per hour from the moment it boots, and is torn
down with `gpu instances delete`.

## 1. Find the template

```bash
# The operator-curated catalog: id, display name, category, kind, min VRAM, status
gpu templates list -o json

# Just the ids
gpu templates list -o json | jq -r '.[].id'

# Full record for one template before you commit to it
gpu templates get comfyui -o json
```

`gpu templates get` is what tells you whether a deploy will actually work:

- **`min_vram_gb` / minimum GPU count** — the floor the GPU you pick must clear.
- **published ports** — the primary port (marked with a trailing `*` in table
  view) is the one exposed at the app URL.
- **user-overridable env keys** — the *only* keys `--env` accepts. Anything else
  is rejected; do not guess key names.
- **container disk** — how much image space the template needs.

Current catalog ids include `comfyui`, `automatic1111`, `vllm`,
`faster-whisper`, and `axolotl-finetuning`. Read the catalog rather than
hardcoding this list — it is operator-curated and changes.

## 2. Price the machine you intend to pin

`gpu deploy` auto-selects the cheapest eligible GPU when `--type` is omitted.
That is convenient but it means the price you quoted may not be the price that
gets billed. Pin the type and price that exact type:

```bash
# Price grid for one GPU type; each row's price covers the whole configuration
gpu pricing --gpu-type h100_sxm -o json

# Only in-stock rows, cheapest first
gpu pricing --gpu-type h100_sxm -o json | jq 'map(select(.available)) | sort_by(.price_per_hour)'

# Only capacity that boots in about a minute (deploys wait on boot + app start)
gpu pricing --gpu-type h100_sxm --instant-boot -o json
```

At the billable step, confirm per the **Money guardrails** in the skill body.

## 3. Deploy

```bash
gpu deploy comfyui \
  --type h100_sxm \            # pin the GPU type — empty auto-selects the cheapest eligible machine
  --tier on_demand \           # on_demand | spot (default on_demand); spot can be interrupted
  --region us-east \           # optional; empty = any region
  --ssh-key-id key-abc123 \    # SSH key to inject; repeat the flag for more than one key
  --name comfy-box \           # optional instance name, for your own bookkeeping
  --wait-timeout 10m \         # how long to poll the operation (default 10m); 0 = submit and print operation_id
  -o json
```

More worked variants:

```bash
# vLLM serving a specific model, with a gated-model token.
# --env only accepts keys the template declares as user-overridable.
gpu deploy vllm \
  --type h100_sxm \
  --env MODEL=meta-llama/Llama-3.1-8B-Instruct \
  --env HF_TOKEN=hf_xxx \      # secret env is redacted from logs and metadata
  -o json

# Zero-config speech-to-text (web UI + an audio API).
gpu deploy faster-whisper --type a100_80gb --tier on_demand --ssh-key-id key-abc123 -o json

# Stable Diffusion WebUI with extra webui arguments passed through one env key
gpu deploy automatic1111 --type rtx_4090 --env A1111_ARGS="--enable-insecure-extension-access" -o json

# Submit without blocking: prints the operation_id for a caller that polls itself
gpu deploy comfyui --type h100_sxm --wait-timeout 0 -o json
```

### The app URL and its one-time password

On success the deploy prints the instance plus the app's HTTPS URL — the app is
reachable at `https://<instance-id>.apps.gpu.ai` behind HTTP basic auth. **The
basic-auth username and password are surfaced exactly once** (they come back on
the operation's terminal `result` as `app_url`, `app_basic_auth_user`,
`app_basic_auth_pass`). Capture them from that output and hand them to the user
in the same turn. They cannot be retrieved later — a lost password means
redeploying, which means paying for a second instance.

## 4. Poll the operation

Needed when you used `--wait-timeout 0`, or when the default deadline elapsed
before the app came up.

```bash
# One-shot read: prints current state and exits 0 whatever the state is
gpu operations get <operation-id> -o json

# Block until terminal, then gate the next step (non-zero exit on failed/cancelled)
gpu operations get <operation-id> --wait-timeout 10m -o json && echo "app ready"
```

Fields worth reading on the JSON:

| Field | Meaning |
|---|---|
| `state` | `pending` → `running` → `succeeded` \| `failed` \| `cancelled` |
| `resource_id` | the instance id, once placement has happened |
| `error.code` / `error.detail` | why a `failed` operation failed |
| `result` | the one-time app URL + basic-auth credentials on success |

**What a stuck operation looks like:** `state` stays `pending` or `running`
across several reads with `updated_at` not advancing. That is a slow boot or a
slow first-time image pull, not a dead deploy. Keep polling (every ~15s) and
report the wait to the user. Do **not** submit a second `gpu deploy` — the
first one is very likely still coming up, and a duplicate deploy is a second
instance on the meter.

## 5. Verify the deploy

```bash
gpu instances get <instance-id> -o json    # status, Connection block, hourly pricing
gpu instances list -o json                 # everything currently on the meter
gpu instances ssh <instance-id> -- nvidia-smi   # the GPU is really attached
curl -sSf -u '<user>:<pass>' https://<instance-id>.apps.gpu.ai/ >/dev/null && echo "app answering"
```

Report the instance id, its status, the hourly cost, and the exact terminate
command back to the user.

## 6. Tear down

```bash
# Terminate; polls the terminate operation for up to 60s by default
gpu instances delete <instance-id>

# Fire-and-forget, then poll the operation yourself
gpu instances delete <instance-id> --wait-timeout 0 -o json

# VERIFY: the instance is gone or terminating
gpu instances list -o json
```

Deleting the instance is what stops the hourly charge — closing the app tab,
stopping the container, or losing the app password does not.

## Edge cases

- **`422 environment_unavailable` / `disk_unavailable`** — the machine cannot
  honor what was asked for. The API never silently substitutes a different
  machine; pick another GPU type instead.
- **`409 price-changed`** — the cheapest capacity moved above the cap you set.
  The problem+json carries `current_price_per_hour`. Re-price and re-confirm
  per the **Money guardrails** in the skill body; do not just re-run with a
  higher number on your own.
- **Rejected `--env` key** — the template only accepts the env keys listed by
  `gpu templates get`. Re-read the catalog entry rather than guessing.
- **`--tier spot`** — cheaper, but the instance can be reclaimed mid-session. A
  long-lived served app (ComfyUI, vLLM endpoint) usually wants `on_demand`.
- **Any 4xx** — the API returns RFC 7807 problem+json; the human-readable
  reason is in `detail`. Read it before retrying anything.
- **Environment discipline** — a `demo` deploy is invisible to production and
  vice versa. Keep the `demo` prefix consistent across every command in a
  session, or you will hunt for an instance that exists in the other
  environment.
