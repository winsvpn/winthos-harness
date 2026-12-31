#!/usr/bin/env bash
# Notice of modification (Winthos distribution, 2026-12-14): Modified from upstream Apache-2.0 source for the Winthos free-only distribution (generator content rewrite). See MODIFICATIONS.md and THIRD_PARTY_NOTICES.md (Apache-2.0 section 4(b)).
# Persists the canonical Spin skill bundle into the current project.

set +x
set -uo pipefail

unset CLOUDFLARE_API_TOKEN CF_API_TOKEN CLOUDFLARE_API_KEY CF_API_KEY
unset CLOUDFLARE_EMAIL CF_API_EMAIL WIDGET_SECRET TURNSTILE_SECRET
unset WRANGLER_BIN WRANGLER_VERSION
unset GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN NPM_TOKEN

need_arg() {
  if [[ -z "${2-}" || "$2" == --* ]]; then
    echo "persist-skill: missing value for $1" >&2
    exit 2
  fi
}

PATH_ARG=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --path) need_arg "$1" "${2-}"; PATH_ARG="$2"; shift 2 ;;
    *) echo "persist-skill: unknown arg $1" >&2; exit 2 ;;
  esac
done

[[ -n "$PATH_ARG" ]] || { echo "persist-skill: --path required" >&2; exit 2; }
if [[ "$(basename "$PATH_ARG")" != "SKILL.md" ]]; then
  echo "persist-skill: --path must end in SKILL.md for a directory-based skill bundle" >&2
  echo '{"status":"error","reason":"file_target_not_supported"}'
  exit 2
fi

for command_name in git python3; do
  command -v "$command_name" >/dev/null 2>&1 || {
    echo "persist-skill: $command_name is required" >&2
    echo "{\"status\":\"error\",\"reason\":\"${command_name}_not_available\"}"
    exit 1
  }
done

PROJECT_ROOT="$(pwd -P)"
TARGET_DIR="$(python3 -I -c 'import os,sys; print(os.path.realpath(os.path.abspath(sys.argv[1])))' "$(dirname "$PATH_ARG")")"
if [[ "$TARGET_DIR" != "$PROJECT_ROOT" && "$TARGET_DIR" != "$PROJECT_ROOT/"* ]]; then
  echo "persist-skill: target must be inside the current project" >&2
  echo '{"status":"error","reason":"target_outside_project"}'
  exit 1
fi
if [[ -e "$TARGET_DIR" ]] && ! python3 -I -c 'import os,sys; raise SystemExit(0 if not os.listdir(sys.argv[1]) else 1)' "$TARGET_DIR"; then
  echo "persist-skill: target directory is not empty" >&2
  echo '{"status":"error","reason":"target_not_empty"}'
  exit 1
fi

if ! TEMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/turnstile-spin-persist.XXXXXX")"; then
  echo "persist-skill: could not create a temporary directory" >&2
  echo '{"status":"error","reason":"temporary_directory_failed"}'
  exit 1
fi
trap 'rm -rf "$TEMP_DIR"' EXIT

if ! git -c core.hooksPath=/dev/null clone \
  --quiet \
  --depth 1 \
  --filter=blob:none \
  --sparse \
  "https://github.com/cloudflare/skills.git" \
  "$TEMP_DIR/repo"; then
  echo "persist-skill: clone failed" >&2
  echo '{"status":"error","reason":"clone_failed"}'
  exit 1
fi
if ! git -C "$TEMP_DIR/repo" -c core.hooksPath=/dev/null sparse-checkout set skills/turnstile-spin; then
  echo "persist-skill: sparse checkout failed" >&2
  echo '{"status":"error","reason":"sparse_checkout_failed"}'
  exit 1
fi

SOURCE_DIR="$TEMP_DIR/repo/skills/turnstile-spin"
if [[ ! -f "$SOURCE_DIR/SKILL.md" ]]; then
  echo "persist-skill: canonical bundle is missing SKILL.md" >&2
  echo '{"status":"error","reason":"skill_missing"}'
  exit 1
fi

if ! python3 -I - "$SOURCE_DIR" "$TARGET_DIR" "$PROJECT_ROOT" <<'PY'
import os
import pathlib
import stat
import sys
import uuid

source, target, project = map(pathlib.Path, sys.argv[1:4])
flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
max_file_bytes = 64 * 1024 * 1024

def open_directory(path):
    path = pathlib.Path(os.path.abspath(path))
    parts = path.parts[1:]
    if sys.platform == "darwin" and parts and parts[0] in ("var", "tmp", "etc"):
        alias = "/" + parts[0]
        expected_alias = "/private" + alias
        try:
            target = os.readlink(alias)
        except OSError:
            target = None
        if target is not None:
            if (
                target not in ("private" + alias, expected_alias)
                or pathlib.Path("/private").is_symlink()
                or pathlib.Path(expected_alias).is_symlink()
                or os.path.realpath(alias) != expected_alias
            ):
                raise OSError("unexpected platform symlink")
            parts = ("private",) + parts
    fd = os.open(path.anchor, flags)
    try:
        for part in parts:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise

def copy_contents(src, dst, prefix=()):
    for name in sorted(os.listdir(src)):
        info = os.stat(name, dir_fd=src, follow_symlinks=False)
        if stat.S_ISDIR(info.st_mode):
            child_src = os.open(name, flags, dir_fd=src)
            try:
                os.mkdir(name, 0o700, dir_fd=dst)
                child_dst = os.open(name, flags, dir_fd=dst)
                try:
                    copy_contents(child_src, child_dst, prefix + (name,))
                    os.fsync(child_dst)
                finally:
                    os.close(child_dst)
            finally:
                os.close(child_src)
        elif stat.S_ISREG(info.st_mode):
            src_file = os.open(name, file_flags, dir_fd=src)
            try:
                opened = os.fstat(src_file)
                if not stat.S_ISREG(opened.st_mode):
                    raise OSError("source changed to a non-regular file")
                if opened.st_size > max_file_bytes:
                    raise OSError("source file exceeds size limit")
                dst_file = os.open(
                    name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=dst,
                )
                try:
                    total = 0
                    while True:
                        chunk = os.read(src_file, 1024 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_file_bytes:
                            raise OSError("source file exceeds size limit")
                        view = memoryview(chunk)
                        while view:
                            written = os.write(dst_file, view)
                            if written <= 0:
                                raise OSError("copy made no progress")
                            view = view[written:]
                    executable = bool(opened.st_mode & 0o111) or (
                        prefix == ("scripts",) and name.endswith(".sh")
                    )
                    os.fchmod(dst_file, 0o755 if executable else 0o644)
                    os.fsync(dst_file)
                finally:
                    os.close(dst_file)
            finally:
                os.close(src_file)
        else:
            raise OSError("source contains a symlink or special file")

def remove_contents(fd):
    for name in os.listdir(fd):
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if stat.S_ISDIR(info.st_mode):
            child = os.open(name, flags, dir_fd=fd)
            try:
                remove_contents(child)
            finally:
                os.close(child)
            os.rmdir(name, dir_fd=fd)
        else:
            os.unlink(name, dir_fd=fd)

relative = target.relative_to(project)
if not relative.parts or any(part in (".", "..") for part in relative.parts):
    raise ValueError("target must be a child of the current project")
parent_fd = open_directory(project)
staging = None
try:
    for part in relative.parts[:-1]:
        try:
            os.mkdir(part, 0o700, dir_fd=parent_fd)
        except FileExistsError:
            pass
        child = os.open(part, flags, dir_fd=parent_fd)
        os.close(parent_fd)
        parent_fd = child
    staging_name = ".turnstile-spin-" + uuid.uuid4().hex
    os.mkdir(staging_name, 0o700, dir_fd=parent_fd)
    staging = staging_name
    stage_fd = os.open(staging, flags, dir_fd=parent_fd)
    try:
        source_fd = open_directory(source)
        try:
            copy_contents(source_fd, stage_fd)
            os.fsync(stage_fd)
        finally:
            os.close(source_fd)
    finally:
        os.close(stage_fd)
    current_fd = open_directory(target.parent)
    try:
        opened = os.fstat(parent_fd)
        current = os.fstat(current_fd)
        if (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino):
            raise OSError("target parent changed during copy")
    finally:
        os.close(current_fd)
    os.rename(staging, target.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
    staging = None
    os.fsync(parent_fd)
finally:
    try:
        if staging is not None:
            stage_fd = os.open(staging, flags, dir_fd=parent_fd)
            try:
                remove_contents(stage_fd)
            finally:
                os.close(stage_fd)
            os.rmdir(staging, dir_fd=parent_fd)
    finally:
        os.close(parent_fd)
PY
then
  echo "persist-skill: bundle copy failed" >&2
  echo '{"status":"error","reason":"copy_failed"}'
  exit 1
fi

python3 -I - "$PATH_ARG" "$TARGET_DIR" <<'PY'
import json
import pathlib
import sys

path_arg, bundle_root = sys.argv[1], pathlib.Path(sys.argv[2])
scripts = sorted(path.name for path in (bundle_root / "scripts").glob("*.sh"))
print(json.dumps({
    "status": "ok",
    "path": path_arg,
    "bundle_root": str(bundle_root),
    "scripts": scripts,
}))
PY
