# Troubleshooting — symptom → cause → fix

Diagnostic entries for the failure modes that actually happen when driving the
`gpu` CLI. This file is diagnostics only — the safety rules live in the skill
body's **Money guardrails** section, and nothing here replaces them. Where an
entry says to re-confirm, re-confirm with the user per the **Money guardrails**
in the skill body.

---

## 1. `instances create` timed out

**Symptom.** `gpu instances create` returns without printing a booted instance.
Instead you get a timeout message carrying an `operation_id` (and usually the
instance id).

**Cause.** Creation is asynchronous. The CLI polls the operation FSM for you
(`--wait-timeout`, default 5m) and prints the operation id when that deadline
elapses. A cold image pull or slow-boot capacity (~3–5 minutes on non-instant
rows) routinely takes longer than the default window. **The timeout is the
CLI's patience running out, not the launch failing** — the instance usually
still comes up.

**Fix.** Poll, do not re-create.

```bash
gpu instances get <instance-id> -o json    # until status is running
gpu operations get <operation-id> -o json  # or watch the operation directly
```

Check roughly every 15 seconds and tell the user you are waiting. If you would
rather block, re-read the operation with a deadline:

```bash
gpu operations get <operation-id> --wait-timeout 10m -o json
```

**Never re-run `gpu instances create` after a timeout.** The first attempt is
very likely still provisioning, and a duplicate create means **two instances on
the meter — double billing** for a machine the user asked for once. The same
rule applies to `gpu deploy`, which is an instance under the hood.

---

## 2. An operation is stuck (or looks stuck)

**Symptom.** `gpu operations get <operation-id>` keeps returning a non-terminal
state across several reads.

**Cause.** Distinguish "slow" from "settled". The `state` field moves
`pending` → `running` → one of `succeeded` / `failed` / `cancelled`. Only those
last three are terminal. A `pending`/`running` operation whose `updated_at`
keeps advancing is working; one where nothing changes for many minutes is
waiting on upstream capacity or a large first-time image pull.

**Fix.** Read the whole object, not just the state.

```bash
gpu operations get <operation-id> -o json
```

| Field | What to do with it |
|---|---|
| `state` | `pending`/`running` = keep waiting; `succeeded`/`failed`/`cancelled` = stop polling |
| `resource_id` | the instance id, once placement happened — use it to inspect the resource directly |
| `error.code` / `error.detail` | on `failed`, this is the actual reason — read it before doing anything else |
| `updated_at` | advancing = progress; frozen for many minutes = genuinely stalled |

When to stop and report instead of retrying:

- **`state: failed`** — report `error.code` and `error.detail` to the user. Do
  not launch a replacement on your own; a failed create may have partially
  provisioned, so a fresh attempt is a fresh spend decision that needs a fresh
  confirmation per the **Money guardrails** in the skill body.
- **Frozen for more than ~10–15 minutes** — report the operation id, the state,
  and how long it has been stuck, and let the user decide. Silently retrying is
  how a stalled launch becomes two billed launches.
- **`state: cancelled`** — something else cancelled it. Say so; do not
  re-submit as if nothing happened.

A `gpu operations get` with `--wait-timeout 0` (the default) always exits 0
whatever the state — a plain status read never fails your script, so a zero exit
code is *not* evidence the operation succeeded. Check `state` yourself.

---

## 3. `not authenticated`

**Symptom.** Any command — commonly the `gpu instances list` auth probe — fails
with `not authenticated`, `401`, or `403`.

**Cause.** No credentials, or credentials for the wrong environment. The CLI
requires auth for essentially everything, including read-only discovery like
`gpu pricing` and `gpu gpu-types list`, so this blocks you before you can quote
a single price.

**Fix.** **Stop and hand the problem to the user.** There are exactly two ways
in, and one of them you cannot do:

1. The user runs `gpu login` — an RFC 8628 device flow that opens a browser and
   requires a human to approve a code. **Never attempt this yourself:** it
   blocks on a browser you cannot see, and it needs interactive approval. For
   demo, the user needs `gpu login --login-base https://demo.gpu.ai`.
2. Or the user sets `GPUAI_API_KEY` to a `gpuai_live_...` key from the
   dashboard's API-keys page.

Then re-run the probe to confirm before continuing:

```bash
gpu instances list -o json
```

A `403` where a `401` was expected usually means the key authenticated fine but
lacks the scope for that command (e.g. `gpu templates list` needs
`instances:read`; `gpu models list` needs `serverless:read`). Report the scope
the command needs rather than trying other commands until one works.

---

## 4. A 4xx with an opaque-looking body

**Symptom.** A command fails with a `4xx` and a JSON body that is not the
result you expected.

**Cause.** The API returns **RFC 7807 problem+json**. The machine-readable code
and the human-readable explanation are separate fields, and the useful one is
`detail`.

**Fix.** Read `detail` before changing anything.

```bash
gpu instances create -t h100_sxm --count 1 -o json | jq '{title, detail, status}'
```

Common ones and what `detail` is telling you:

| Status | Meaning |
|---|---|
| `422 environment_unavailable` | the machine cannot run the requested launch environment — pick another GPU type or environment; it will never silently substitute one |
| `422 disk_unavailable` | that machine cannot take a custom disk size — launch at the default or pick different capacity |
| `422` "model is not tunable" | the fine-tune base id is not on the curated allowlist |
| `409 price-changed` | the cheapest capacity moved above your cap; the body carries `current_price_per_hour` |
| `409` (offering pin) | the exact `--offering-id` you pinned is gone — it fails rather than substituting a pricier machine |

A `409 price-changed` is a **new price**, which makes it a new spend decision:
re-price and re-confirm with the user per the **Money guardrails** in the skill
body rather than re-running with a bigger number yourself.

---

## 5. Phantom instances — you mixed environments

**Symptom.** An instance you just created does not appear in
`gpu instances list`. Or `gpu instances get <id>` 404s on an id you are holding.
Or an SSH key you registered is invisible to a launch.

**Cause.** Production (`api.gpu.ai`) and demo (`api.demo.gpu.ai`) are entirely
separate worlds with separate resources. The hidden `demo` prefix switches
environments per invocation — so `gpu instances create ...` followed by
`gpu demo instances list` genuinely shows nothing, and vice versa. Resources,
ids, and SSH keys do not cross over.

**Fix.** Pick one environment at the start of the session and use the same
prefix on **every** command.

```bash
gpu demo instances list -o json     # demo, all session long
gpu instances list -o json          # production, all session long
```

If you have already mixed them, check both before concluding anything is lost:

```bash
gpu instances list -o json
gpu demo instances list -o json
```

This matters for money, not just tidiness: an instance orphaned in the
environment you stopped looking at keeps billing. If you find one, report it
with its hourly cost and the exact terminate command — using the right prefix
for the environment it actually lives in.
