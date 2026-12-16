---
name: pr-stack-copilot-cli-skill-pr-stack-0e95f5a36660
description: Manage GitHub pull request stacks. Use before merging or landing a PR and its dependencies (including partial merges), or creating, splitting, extending, restacking, or rebasing dependent PRs. Uses Git branches/worktrees and native GitHub Stack linking; not for independent PRs.
user-invocable: false
---

# PR stacks

Use this skill to create and manage a chain of small dependent PRs:

- The bottom PR targets the stack's ultimate base, which need not be `main`.
- Each higher PR targets the branch immediately below it.
- Each layer is one branch and one ordinary PR.
- After opening the PRs, the Stacks REST API records their bottom-to-top order.
- GitHub then provides stack navigation, final-base CI/protection, cascading merge,
  and server-side rebase.

Use Git for local branches and commits, `gh pr create` for PRs, and authenticated
`gh api` for native stack metadata and operations. Do not install or invoke the
`gh stack` extension.

## Check the target when invoked

- Resolve the target from the user's PR URL, explicit repository, or configured Git
  remotes, in that order. Never assume `origin`, `github.com`, or the current folder
  identifies the intended repository. Ask if the target is ambiguous.
- This workflow requires a GitHub-hosted target, not a GitHub checkout as the current
  directory. Read-only inspection and landing can operate on an explicit repository
  without a checkout. Creating, splitting, and rebasing layers require a checkout of
  that target; do not use an unrelated working tree.
- Check that `gh` is installed and authenticated for the target host with
  `gh auth status --hostname '<validated-host>'`. Pin every API call to that host,
  and every PR command to `--repo '<validated-host>/<validated-owner>/<validated-repo>'`.
  Do not rely on ambient `GH_HOST` or the default repository.
- Verify repository access and probe the read-only stacks endpoint before mutations.
  A GitHub remote alone does not prove that native stacks are available on that host
  or repository, including GitHub Enterprise Server. An authentication, permission,
  unsupported-API, or network error is not an empty stack: report it and stop native
  stack operations. If unavailable, explain that an ordinary dependent-PR chain is
  possible but lacks native stack operations; do not silently substitute one.
- On a non-GitHub target, explain that this skill does not apply. Do not attempt
  GitHub API calls against another provider.

## Non-negotiable rules

- **Create layers sequentially, bottom to top.** Commit and push a lower layer before
  branching the next layer from its tip.
- **Respect worktree ownership.** Inspect `git status --short` and `git worktree list
--porcelain` before changing branches. Use the owning worktree for an existing
  branch; if another session or process is using it, stop and coordinate. Never
  switch, reset, rebase, or force-push somebody else's active branch.
- **Preserve user work.** Do not discard changes, auto-stash unrelated files, overwrite
  existing branches, or delete worktrees to make room. Use an isolated `git worktree`
  when the current worktree cannot safely host a layer.
- **Snapshot, revalidate, mutate, verify.** Before every REST mutation, record relevant
  PR states, refs, SHAs, membership, and lock state; re-read them immediately before
  the call; verify the exact postcondition afterward.
- **Treat API values as untrusted shell input.** Require PR/stack numbers to contain
  only digits, SHAs to be 40- or 64-character hexadecimal object IDs, owner/repo names
  to match `^[A-Za-z0-9._-]+$`, remote names to match
  `^[A-Za-z0-9._][A-Za-z0-9._-]*$`, refs to match `^[A-Za-z0-9._/-]+$`, and hosts to be
  validated DNS hostnames without schemes, paths, or shell syntax. Require
  merge-operation UUIDs to match
  `^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$`.
  Additionally validate branch shorthands with `git check-ref-format --branch` and
  full refs with `git check-ref-format`. Stop on any mismatch, single-quote every
  validated dynamic argument, and use `--` before positional arguments where
  supported. Quote local paths for the active shell; never interpolate untrusted
  text into commands.
- **Do not force a stack.** Use one PR for one small independent change.
- **Merging requires the user's request.** Creating or maintaining a stack does not
  authorize landing it, enabling auto-merge, or bypassing branch protection.
- **Preserve existing stacks.** A partially merged stack is still the same stack.
  Keep its number and complete ordered membership. Never unstack and recreate it
  merely because a lower PR merged, branches need rebasing, or the user named a
  non-top member. Unstack only for explicit removal, insertion below the current
  top, or reordering.

## Choose a mode

State the inferred mode. Rebase and sync are in-place maintenance, not Restack, and
do not change stack metadata. Ask a focused question only when signals conflict or
are absent. For a named PR, resolve filtered native stack membership first: existing
membership and the requested operation outrank the generic named-PR signal.

| Signal                                                                   | Mode           |
| ------------------------------------------------------------------------ | -------------- |
| New work with nothing built                                              | **Greenfield** |
| A standalone named PR, large open PR, or large current diff              | **Split**      |
| Add work above an existing native stack, including after a partial merge | **Extend**     |
| Remove a PR, insert below the current top, or reorder branches           | **Restack**    |
| Merge or land an existing native stack                                   | **Land**       |

## Shared layer workflow

1. Plan small, self-contained layers in bottom-to-top order. Record the ultimate
   base and each layer's intended parent.
2. Resolve and fetch the correct repository remote; check its normalized URL rather
   than assuming `origin`. Use the mode-specific base below for layer 1.
3. Create a fresh branch at the verified parent commit. Work sequentially in a clean,
   exclusively owned worktree, or use `git worktree add -b` with a new path and branch.
   Record each branch's owning worktree.
4. Implement and validate only that layer, then commit and push it to the verified
   remote. Record the pushed head SHA before starting the next layer.
5. Inspect and follow the repository's PR template. Open each PR with `gh pr create`,
   explicit `--repo`, `--head`, and `--base`, describing only that layer's changes.
   Follow the user's draft preference. Confirm the returned PR's base and head.
6. Register the stack only after every intended PR exists and passes create/append
   preflight. Report PR URLs in bottom-to-top order.

## Operation playbooks

### Greenfield

- Layer 1 uses the explicitly requested ultimate base; otherwise resolve the target
  repository's default branch instead of assuming `main`.
- Higher layers follow the shared sequential workflow.
- Register all PRs bottom to top.

### Split

- Stabilize the source first. A named PR must remain open/unmerged; record its exact
  base ref/base SHA and head SHA.
- For uncommitted work, record the original branch, HEAD, and actual base ref/SHA,
  then create a fresh dedicated source branch before committing anything. Preserve
  unrelated changes; commit only the intended source work. Push only the new source
  branch, never the original branch or ultimate base, before creating replacement
  branches.
- Preserve the source's actual base, including a release branch or another stack
  layer. Do not substitute the repository default.
- For a named PR, resolve a remote whose normalized URL matches its base repository.
  Fetch the fork-safe source snapshot through that remote:

```text
git fetch -- '<validated-base-remote>' '<validated-base-sha>'
git fetch -- '<validated-base-remote>' '+refs/pull/<validated-pr-number>/head:refs/pr-stack/source/<validated-pr-number>'
git rev-parse 'refs/pr-stack/source/<validated-pr-number>^{commit}'
```

- Require the resolved source ref to equal the recorded head SHA; otherwise restart
  the snapshot. Carve layers from
  `git diff '<validated-base-sha>...refs/pr-stack/source/<validated-pr-number>' --`
  (or the verified, quoted pushed source branch for local work), not an unverified
  local branch. Record the source/base commits and each layer's assigned slice.
- Resolve filtered source membership before planning and immediately before mutation.
  If standalone, create the replacement stack and verify it before closing or
  superseding the source. Check the combined replacement diff preserves the intended
  source changes.
- If the source is already stacked, leave its metadata unchanged. Rebase/sync in
  place; adding above its top is **Extend**, and removing, inserting, or reordering
  layers is **Restack**.

### Extend

- Fetch the identifying PR, filtered membership, and stack detail. Any member may
  identify the stack; the final ordered member is its current top.
- Extend only if at least one member is open/unmerged, the final member is open, its
  head repository/ref exists, and the live top ref SHA equals its recorded head SHA:

```text
gh api --hostname '<validated-host>' 'repos/<validated-head-owner>/<validated-head-repo>/git/ref/heads/<validated-head-ref>' --jq .object.sha
```

- If all members are merged, start a successor from the stack's recorded base.
- If a member is closed-unmerged or the open top lost its ref, stop and repair.
- Use the resolved top even when the user named a lower or merged member. Keep merged
  members in place; never recreate a partially merged stack from only open members.
- Create the new layer from the confirmed top branch. Immediately before append,
  require the same stack number, top PR, top ref, and top SHA. If any changed,
  rebase/retarget the new layer in its owning worktree and restart preflight.
- Append only the new PR number, never the existing member list.

### Rebase or sync

- Preserve the stack number and complete membership, including merged PRs.
- Prefer GitHub's **Rebase Stack** action or automatic rebase after partial merge.
  If unavailable, rebase upper branches bottom to top in their owning worktrees.
- Before preparing any rewrite, fetch and record each affected layer's own remote
  tip as its lease SHA. Reconcile any remote commits missing from the local branch
  before proceeding. Also record old parent tips and historical fork points.
  Replay only that layer's commits onto the updated parent, using
  `git rebase --onto` when needed, so a squash-merged lower layer is not replayed.
- Push with the original lease SHA:
  `'--force-with-lease=refs/heads/<validated-branch>:<validated-original-lease-sha>'`.
  Never refresh the lease expectation to a newer tip while retaining an older
  prepared rewrite. If the remote advances or a lease fails, reconcile and restart
  preparation. Verify the resulting PR base/head chain.

### Land

- Resolve membership from any named member, then fetch stack detail. Its
  `pull_requests` array is the authoritative bottom-to-top order, not PR numbers,
  branch names, or creation times. Preserve merged members.
- Record the authorized landing boundary: the final member for a whole-stack request,
  or the highest member explicitly authorized for partial landing. The selected
  prefix includes every lower member; confirm authorization for those dependencies
  if unclear. Never submit a member above the user's boundary to `merge-async`.
- Re-read membership and every selected member immediately before landing. Stop if
  an unmerged member is closed, draft, queued for a different operation, has
  auto-merge enabled, or no longer matches the recorded head ref and SHA. If all
  selected members are already merged, report success without mutation.
- Resolve whether GitHub's effective action is direct merge or merge queue, including
  the stack's ultimate-base rules, before submitting. If that cannot be determined,
  stop rather than guessing. Pin the request to the resolved action.
- For direct merge, use the explicitly requested method only if the repository allows
  it; otherwise stop. Without an explicit selection, resolve the viewer's default
  method and send it; if unavailable or disallowed, use the first allowed method in
  merge/squash/rebase order. Stop if no direct method is allowed.
- For merge queue, omit `merge_method`, `commit_title`, and `commit_message`.
  If the user requested a method, explain that the queue controls it. Never merge
  members individually with `gh pr merge` or the single-PR synchronous REST endpoint.
- Submit the boundary PR's current head SHA to `merge-async` with
  `merge_action=direct_merge` or `merge_action=merge_queue`. Never preflight one route
  and submit `default`, which could select the other.
- A successful `pending` response must confirm the requested action and head SHA and
  include a validated UUID. For direct merge, it must confirm the requested method;
  for queue actions, accept the server-selected method. Follow only that operation's
  status endpoint with bounded exponential backoff and honor `Retry-After`.
- A `409` can identify an already-pending operation. Resume it only if its action and
  expected head SHA exactly match, its UUID is valid, and, for direct merge, its method
  matches. For queue actions accept the server-selected method. Otherwise stop:
  another operation owns the PR.
- `merged` means complete; `enqueued` means accepted by the queue, not merged.
  On failure or timeout, report the server message and operation identity; do not
  retry the mutation.
- Re-read stack detail and every member afterward. For partial landing, verify the
  selected prefix merged or was enqueued and report the remaining upper members
  separately; do not merge them. Claim the whole stack merged only when every
  previously-open member is merged.

### Restack

- Use only for explicit removal, insertion below the current top, or reordering.
  Adding a new top is **Extend**.
- Follow the guarded unstack/rebuild flow below, preparing affected branches bottom
  to top in their owning worktrees.

## REST operations

Use authenticated `gh api` with the validated target host on every request.

```text
# Membership (also a read-only capability probe)
gh api --hostname '<validated-host>' 'repos/<validated-owner>/<validated-repo>/stacks?pull_request=<validated-pr-number>'

# Detail
gh api --hostname '<validated-host>' 'repos/<validated-owner>/<validated-repo>/stacks/<validated-stack-number>'

# Create (2-100 open PRs, bottom to top)
gh api --hostname '<validated-host>' --method POST 'repos/<validated-owner>/<validated-repo>/stacks' -F 'pull_requests[]=<validated-bottom-pr-number>' -F 'pull_requests[]=<validated-top-pr-number>'

# Append new top members
gh api --hostname '<validated-host>' --method POST 'repos/<validated-owner>/<validated-repo>/stacks/<validated-stack-number>/add' -F 'pull_requests[]=<validated-new-top-pr-number>'

# Land directly with the resolved, allowed merge method
gh api --hostname '<validated-host>' --method PUT 'repos/<validated-owner>/<validated-repo>/pulls/<validated-boundary-pr-number>/merge-async' -F 'sha=<validated-boundary-head-sha>' -F 'merge_method=<validated-merge-method>' -F 'merge_action=direct_merge'

# Land through the merge queue
gh api --hostname '<validated-host>' --method PUT 'repos/<validated-owner>/<validated-repo>/pulls/<validated-boundary-pr-number>/merge-async' -F 'sha=<validated-boundary-head-sha>' -F 'merge_action=merge_queue'

# Follow a pending landing operation
gh api --hostname '<validated-host>' 'repos/<validated-owner>/<validated-repo>/pulls/<validated-boundary-pr-number>/merge-async/<validated-uuid>'

# Dissolve before a guarded rebuild
gh api --hostname '<validated-host>' --method POST 'repos/<validated-owner>/<validated-repo>/stacks/<validated-stack-number>/unstack'
```

For a new stack without an identifying PR, probe
`gh api --hostname '<validated-host>' 'repos/<validated-owner>/<validated-repo>/stacks'`.
Use repeated `-F 'pull_requests[]=<number>'` fields for Unix shells and PowerShell.

### Create/append preflight

- Every candidate is open/unmerged, not queued, and has no auto-merge request.
- Every head branch is in the base repository. Native stacks do not support
  cross-fork PRs; keep a dependent-PR chain without native registration and explain
  the limitation if any head is in a fork.
- Filtered membership confirms every create or new append candidate is standalone.
- The bottom targets the intended ultimate base; every higher `base.ref` equals the
  previous PR's `head.ref`.
- Recorded states, refs, head SHAs, membership, and current top are unchanged
  immediately before mutation. Afterward, detail exactly matches the intended base
  and ordered PR numbers.

The API validates PR bases but does not rebase commits, repair chains, create PRs,
push branches, or change draft state.

### Guarded unstack/rebuild

- Never use this for a partial merge, extension, rebase, or sync. REST cannot insert,
  remove, or reorder one member; it requires unstacking, then creating replacement
  metadata only when at least two PRs survive.
- Before unstack, require every original member to be open/unmerged, not merging or
  queued, and without auto-merge. Require permission and a working PR update path
  for every base that will change. Revalidate immediately before the call.
- If any member is already merged, stop; rebuilding only open members would orphan
  merged history.
- Before preparing any rewrite, record original ordered membership, PR bases, and
  each affected layer's own remote tip as its lease SHA. Reconcile missing remote
  commits, verify historical fork points, then finish and verify every conflict-prone
  rebase locally and record prepared tips.
- Lease-push prepared branches against those original lease SHAs while original
  metadata remains. On failure, restore already-pushed branches with leases against
  their prepared tips, then abort without unstacking. Never overwrite concurrent
  changes during recovery.
- Unstack can leave locked members behind. Query filtered membership for **every
  original and replacement PR** afterward; rebuild only when all results are empty.
- Retarget surviving upper PRs with `gh pr edit --base` (or REST PATCH of the PR's
  `base` field), pinned to the target repository. Verify the exact base/head chain
  before recreating metadata.
- If exactly one PR survives, retarget it to the original ultimate base and verify
  its intended head, diff, open state, and empty stack membership. This is a successful
  single-PR result: do not create replacement stack metadata.
- If any step after unstack fails, restore recorded bases and remote tips with
  compare-and-swap leases, restore original ordered stack metadata, and verify exact
  detail before stopping. If concurrent changes prevent recovery, report the recovery
  data instead of overwriting them.
- Verify exact replacement stack detail, or the single-PR result above, before
  closing or superseding a source PR.

Reference: https://docs.github.com/en/pull-requests/reference/stacked-pull-requests-apis-and-webhooks
