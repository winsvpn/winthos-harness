#!/usr/bin/env -S python3 -I -B
"""Winthos hook dispatcher logic. CONSTRUCTION artifact: emitted into each host's core tree.

Deterministic local checks only. Never calls a model, never reaches the network, never installs.
Exit contract for scanner wrappers: 0 CLEAN, 3 FINDINGS, 2 zero rules, other ERROR.
Hook stdout must be the host's expected JSON; the hook's own exit code stays 0 so a scanner
problem does not break the host session. Findings are reported through the host's JSON contract
and a local receipt.
"""
import contextlib
import fcntl
import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse

HOST = sys.argv[1] if len(sys.argv) > 1 else "unknown"
EVENT = sys.argv[2] if len(sys.argv) > 2 else "unknown"
_ROOT_ARGUMENT = sys.argv[3].strip() if len(sys.argv) > 3 else ""
ROOT = (
    pathlib.Path(_ROOT_ARGUMENT)
    if _ROOT_ARGUMENT and pathlib.Path(_ROOT_ARGUMENT).is_absolute()
    else pathlib.Path("missing-plugin-root")
)

# mcode caps a handler at 10s inside a 15s shared budget; leave margin (Opus R3-05, Sol I2).
SCANNER_TIMEOUT = 7 if HOST == "mcode" else 20
MAX_KEPT_REPORTS = 64
MAX_EVENTS_BYTES = 1024 * 1024
MAX_EVENTS_KEEP_BYTES = 512 * 1024
WRITE_TOOLS = {
    "edit", "write", "multiedit", "notebookedit", "apply_patch", "searchreplace",
    "create_file", "write_file", "edit_file", "append_file", "str_replace_editor", "file_edit",
    "write_to_file", "replace_file_content", "multi_replace_file_content",
    "move_file", "copy_file", "rename_file",
}
NESTED_INPUT_KEYS = ("arguments", "Arguments", "params", "parameters", "args", "input")
PATH_FIELD_KEYS = (
    "file_path", "filePath", "path", "Path",
    "TargetFile", "target_file", "AbsolutePath", "absolute_path",
    "notebook_path", "notebookPath",
    "destination", "destination_path", "destinationPath", "dest", "dest_path", "destPath",
    "new_path", "newPath", "to_path", "toPath", "move_to", "moveTo",
    "uri", "Uri", "file_url", "fileUrl",
)


MAX_PAYLOAD_BYTES = 32 * 1024 * 1024
MAX_STATE_BYTES = 32 * 1024 * 1024
MAX_TRACKED_PATHS = 4096
MAX_TRACKED_PATH_BYTES = 512 * 1024
MAX_MANIFEST_BINARY_BYTES = 512 * 1024 * 1024
PAYLOAD_DROPPED_KEY = "__winthos_payload_dropped__"
PAYLOAD_DROPPED = {PAYLOAD_DROPPED_KEY: True}
_ENVELOPE_STRING_KEY_RE = re.compile(
    r'"(session_id|sessionId|conversation_id|conversationId|cwd)"\s*:\s*("(?:[^"\\]|\\.)*")'
)


def _dropped_payload(reason, prefix_text=""):
    out = {PAYLOAD_DROPPED_KEY: True, "__winthos_drop_reason__": reason}
    if prefix_text:
        for match in _ENVELOPE_STRING_KEY_RE.finditer(prefix_text[:65536]):
            key = match.group(1)
            if key in out:
                continue
            try:
                val = json.loads(match.group(2))
            except Exception:
                continue
            if isinstance(val, str) and val and len(val) <= 4096:
                out[key] = val
    return out


def read_payload(max_bytes=None):
    limit = MAX_PAYLOAD_BYTES if max_bytes is None else int(max_bytes)
    try:
        stream = getattr(sys.stdin, "buffer", None)
        if stream is not None:
            raw_bytes = stream.read(limit + 1)
            if len(raw_bytes) > limit:
                print("Winthos hook: payload exceeds size limit; treating as empty event",
                      file=sys.stderr)
                return _dropped_payload("oversized", raw_bytes[:65536].decode("utf-8", "replace"))
            raw = raw_bytes.decode("utf-8")
        else:
            raw = sys.stdin.read(limit + 1)
            if len(raw) > limit:
                print("Winthos hook: payload exceeds size limit; treating as empty event",
                      file=sys.stderr)
                return _dropped_payload("oversized", raw[:65536])
    except Exception as exc:
        print("Winthos hook: stdin unreadable (" + type(exc).__name__
              + "); treating as empty event", file=sys.stderr)
        return _dropped_payload("stdin_unreadable")
    if not raw.strip():
        return {}
    try:
        obj = json.loads(raw)
    except Exception:
        print("Winthos hook: non-empty hook payload is not valid JSON; treating as empty event",
              file=sys.stderr)
        return _dropped_payload("invalid_json", raw[:65536])
    if not isinstance(obj, dict):
        print("Winthos hook: hook payload is not a JSON object; treating as empty event",
              file=sys.stderr)
        return _dropped_payload("non_object")
    return obj


RUNTIME = None
WORKSPACE = None
HAS_SESSION = False
STATE_ERROR = False


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8", "surrogateescape")
    ).hexdigest()


def _is_clean_nonroot_abs(path):
    raw = os.fspath(path)
    if not raw or any(seg in (".", "..") for seg in raw.replace("\\", "/").split("/") if seg):
        return False
    normed = pathlib.Path(os.path.abspath(raw))
    return pathlib.Path(raw).is_absolute() and normed != normed.parent


def _tool_workspace_root(workspace):
    workspace = pathlib.Path(workspace).resolve(strict=True)
    root = workspace
    for ancestor in (workspace, *workspace.parents):
        if ancestor == ancestor.parent:
            break
        if os.path.lexists(ancestor / ".git"):
            root = ancestor
    return root


def _is_platform_convenience_symlink(anc):
    s = str(anc)
    if sys.platform != "darwin" or s not in ("/var", "/tmp", "/etc"):
        return False
    expected = "/private" + s
    try:
        return (
            os.readlink(s) in ("private" + s, expected)
            and not pathlib.Path("/private").is_symlink()
            and not pathlib.Path(expected).is_symlink()
            and os.path.realpath(s) == expected
        )
    except OSError:
        return False


def _has_symlink_ancestor(path):
    if path.is_symlink():
        return True
    cur = path
    while cur != cur.parent:
        if cur.is_symlink() and not _is_platform_convenience_symlink(cur):
            return True
        cur = cur.parent
    return False


def _has_writable_ancestor(path):
    cur = path
    while True:
        try:
            st = cur.stat()
        except OSError:
            return True
        if st.st_uid not in (0, os.geteuid()):
            return True
        if stat.S_ISDIR(st.st_mode) and not (st.st_mode & stat.S_ISVTX):
            if st.st_mode & 0o002:
                return True
            if (st.st_mode & 0o020) and not (
                sys.platform == "darwin"
                and cur == pathlib.Path("/Applications")
                and st.st_uid == 0
                and st.st_gid == 80
                and cur != path
            ):
                return True
        if cur == cur.parent:
            return False
        cur = cur.parent


def _existing_target_or_ancestor(path):
    cur = path
    while cur != cur.parent and not os.path.lexists(cur):
        cur = cur.parent
    return cur


def _open_payload_nofollow(path):
    """Open a payload through pinned directory descriptors, rejecting symlink parents."""
    raw = os.fsdecode(os.fspath(path))
    if not raw or "\x00" in raw or any(
        part in (".", "..") for part in raw.replace("\\", "/").split("/") if part
    ):
        raise OSError("payload path contains dot segments or is empty")
    candidate = pathlib.Path(os.path.abspath(raw))
    components = candidate.parts[1:]
    if not components:
        raise OSError("payload path must name a file")
    if sys.platform == "darwin" and components[0] in ("var", "tmp", "etc"):
        alias = "/" + components[0]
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
                raise OSError(f"unexpected platform symlink target: {alias}")
            components = ("private",) + components
    directory_flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    file_flags = (
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    descriptor = os.open(candidate.anchor, directory_flags)
    try:
        for component in components[:-1]:
            child = os.open(component, directory_flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return os.open(components[-1], file_flags, dir_fd=descriptor)
    finally:
        os.close(descriptor)


def _read_regular_nofollow_text(path, limit=65536):
    fd = _open_payload_nofollow(path)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
            raise OSError("file is not a bounded regular file")
        chunks = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise OSError("file exceeds size limit")
            chunks.append(chunk)
        return b"".join(chunks).decode("utf-8")
    finally:
        os.close(fd)


def _trusted_home():
    if "HOME" in os.environ and not os.environ.get("HOME", "").strip():
        return None
    try:
        home = pathlib.Path.home()
    except (RuntimeError, OSError):
        return None
    if not _is_clean_nonroot_abs(home) or _has_symlink_ancestor(home):
        return None
    return pathlib.Path(os.path.abspath(os.fspath(home)))


def private_directory(path):
    if not _is_clean_nonroot_abs(path) or _has_symlink_ancestor(path):
        raise ValueError("invalid state directory")
    # Anchor at the nearest existing ancestor, then create each missing component
    # relative to a validated parent dirfd so no intermediate symlink is followed.
    anchor = path
    missing = []
    while not os.path.lexists(anchor):
        missing.append(anchor.name)
        anchor = anchor.parent
    flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    try:
        descriptor = _open_directory_nofollow(anchor)
    except OSError as exc:
        raise ValueError("invalid state directory") from exc
    try:
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise ValueError("invalid state directory")
        for name in reversed(missing):
            try:
                os.mkdir(name, 0o700, dir_fd=descriptor)
            except FileExistsError:
                pass
            except OSError as exc:
                raise ValueError("invalid state directory") from exc
            try:
                next_descriptor = os.open(name, flags, dir_fd=descriptor)
            except OSError as exc:
                raise ValueError("invalid state directory") from exc
            os.close(descriptor)
            descriptor = next_descriptor
            if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
                raise ValueError("invalid state directory")
            os.fchmod(descriptor, 0o700)
        if not missing:
            os.fchmod(descriptor, 0o700)
    finally:
        os.close(descriptor)


HOST_PLUGIN_DATA_ENV = {
    "claude": "CLAUDE_PLUGIN_DATA",
    "qoder": "QODER_PLUGIN_DATA",
    "antigravity": "PLUGIN_DATA",
}


def state_dir():
    explicit = os.environ.get("WINTHOS_STATE_DIR")
    if explicit and explicit.strip():
        cand = pathlib.Path(explicit.strip())
        if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
            raise ValueError("invalid state directory")
        if _has_writable_ancestor(_existing_target_or_ancestor(cand)):
            raise ValueError("untrusted writable state directory")
        return cand
    env_key = HOST_PLUGIN_DATA_ENV.get(HOST)
    if env_key:
        plugin_data = os.environ.get(env_key)
        if plugin_data and plugin_data.strip():
            cand = pathlib.Path(plugin_data.strip())
            if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
                raise ValueError("invalid state directory")
            if _has_writable_ancestor(_existing_target_or_ancestor(cand)):
                raise ValueError("untrusted writable state directory")
            return cand
    home = _trusted_home()
    if home is None:
        raise ValueError("untrusted HOME for state directory")
    cand = home / ".agents" / "winthos" / "state" / "hooks"
    if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
        raise ValueError("state directory cannot traverse a symlink")
    if _has_writable_ancestor(_existing_target_or_ancestor(cand)):
        raise ValueError("untrusted writable state directory")
    return cand


def _parse_mapping(val, depth=0):
    if isinstance(val, dict):
        return val
    if isinstance(val, str) and depth < 2:
        s = val.strip()
        if s:
            try:
                parsed = json.loads(s)
            except (ValueError, TypeError):
                return None
            if isinstance(parsed, dict):
                return parsed
            if isinstance(parsed, str):
                return _parse_mapping(parsed, depth + 1)
    return None


def _tool_leaf(raw_name):
    leaf = (raw_name or "").strip().lower()
    if leaf.startswith("mcp__") and "__" in leaf[5:]:
        leaf = leaf.split("__", 2)[2]
    for sep in (":", "/", "."):
        if sep in leaf:
            leaf = leaf.rsplit(sep, 1)[-1]
    return leaf


def _effective_tool_names(payload):
    raw = str(payload.get("tool_name") or payload.get("toolName") or payload.get("tool") or "").strip()
    raw_lower = raw.lower()
    leaf = _tool_leaf(raw_lower)
    names = {n for n in (raw_lower, leaf) if n}
    if leaf in ("call_mcp_tool", "mcp_call"):
        raw_ti = payload.get("tool_input") if payload.get("tool_input") not in (None, "", {}) else payload.get("toolInput")
        ti = _parse_mapping(raw_ti) or {}
        candidates = [ti, payload]
        for nk in ("params", "parameters"):
            sub_ti = _parse_mapping(ti.get(nk))
            if sub_ti:
                candidates.append(sub_ti)
            sub_top = _parse_mapping(payload.get(nk))
            if sub_top:
                candidates.append(sub_top)
        found_explicit = False
        for mapping in candidates:
            for ik in ("ToolName", "tool_name", "toolName", "tool"):
                iv = mapping.get(ik)
                if isinstance(iv, str) and iv.strip() and _tool_leaf(iv) not in ("call_mcp_tool", "mcp_call"):
                    names.add(iv.strip().lower())
                    names.add(_tool_leaf(iv))
                    found_explicit = True
        if not found_explicit:
            for mapping in candidates:
                iv = mapping.get("name")
                if isinstance(iv, str) and iv.strip() and _tool_leaf(iv) not in ("call_mcp_tool", "mcp_call"):
                    names.add(iv.strip().lower())
                    names.add(_tool_leaf(iv))
    return raw_lower, names


def configure(payload):
    global RUNTIME, WORKSPACE, HAS_SESSION, STATE_ERROR
    STATE_ERROR = False
    raw_cwd = payload.get("cwd")
    ws = None
    if isinstance(raw_cwd, str) and raw_cwd.strip():
        try:
            cand_ws = pathlib.Path(raw_cwd.strip()).resolve(strict=True)
            if cand_ws.is_dir() and cand_ws != cand_ws.parent:
                ws = cand_ws
        except (OSError, RuntimeError, ValueError):
            ws = None
    if ws is None:
        try:
            ws = pathlib.Path(os.getcwd()).resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            ws = None
    if ws is None or not ws.is_dir() or ws == ws.parent:
        raise ValueError("workspace must be a non-root directory")
    WORKSPACE = ws
    session = next((payload[k] for k in ("session_id", "sessionId", "conversation_id", "conversationId")
                    if isinstance(payload.get(k), str) and payload[k]), None)
    HAS_SESSION = session is not None
    RUNTIME = None
    try:
        base = state_dir()
        if not _is_clean_nonroot_abs(base) or _has_symlink_ancestor(base):
            raise ValueError("state directory cannot be a symlink or relative")
        resolved_base = base.resolve()
        resolved_root = ROOT.resolve()
        if resolved_base == resolved_root or resolved_root in resolved_base.parents:
            raise ValueError("runtime state must be outside the release")
        if resolved_base == WORKSPACE or WORKSPACE in resolved_base.parents:
            raise ValueError("runtime state must be outside the workspace")
        private_directory(base)
        runtime_candidate = base / digest([HOST, str(WORKSPACE), session])
        private_directory(runtime_candidate)
        RUNTIME = runtime_candidate
    except (OSError, ValueError) as exc:
        RUNTIME = None
        HAS_SESSION = False
        _record_state_error(exc)


def _record_state_error(exc):
    global STATE_ERROR
    STATE_ERROR = True
    print("Winthos state ERROR: " + type(exc).__name__, file=sys.stderr)


def _state_error_payload():
    if HOST != "claude":
        return {}
    return {
        "decision": "block",
        "reason": "Winthos trusted runtime state is unavailable, so this write cannot be scanned and receipted fail-closed. Repair the Winthos state directory, then retry the write.",
    }


def _emit_state_error_and_exit():
    print("Winthos L1: ERROR; trusted runtime state unavailable", file=sys.stderr)
    emit(_state_error_payload())
    return 0


def private_open(path, flags):
    nonblock = getattr(os, "O_NONBLOCK", 0)
    base_flags = (flags & ~os.O_CREAT) | os.O_NOFOLLOW | os.O_CLOEXEC | nonblock
    if (flags & os.O_CREAT) and not (flags & os.O_EXCL):
        fd = None
        for _ in range(16):
            try:
                fd = os.open(path, base_flags, 0o600)
                break
            except FileNotFoundError:
                try:
                    fd = os.open(path, base_flags | os.O_CREAT | os.O_EXCL, 0o600)
                    break
                except (FileExistsError, FileNotFoundError):
                    continue
        if fd is None:
            fd = os.open(path, base_flags, 0o600)
    else:
        fd = os.open(path, flags | os.O_NOFOLLOW | os.O_CLOEXEC | nonblock, 0o600)
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode):
        os.close(fd)
        raise ValueError("state entry must be a regular file")
    if st.st_uid not in (0, os.geteuid()) or (st.st_mode & 0o022):
        os.close(fd)
        raise ValueError("state entry has untrusted owner or writable mode")
    os.fchmod(fd, 0o600)
    return fd


def _acquire_locked_file(path):
    euid = os.geteuid()
    for _ in range(16):
        fd = private_open(path, os.O_RDWR | os.O_CREAT)
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_uid not in (0, euid) or (st.st_mode & 0o022):
                raise ValueError("state lock has untrusted owner or writable mode")
            fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                path_st = os.lstat(path)
            except FileNotFoundError:
                fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)
                continue
            if not stat.S_ISREG(path_st.st_mode) or (st.st_dev, st.st_ino) != (path_st.st_dev, path_st.st_ino):
                fcntl.flock(fd, fcntl.LOCK_UN)
                os.close(fd)
                continue
            return fd
        except BaseException:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass
            os.close(fd)
            raise
    raise OSError("unable to stabilize state lock")


def _fsync_dir(dir_path):
    flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    dir_fd = os.open(dir_path, flags)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def _bound_events_fd(fd):
    """Compact the receipt log to its most recent complete lines once it exceeds the cap."""
    try:
        size = os.fstat(fd).st_size
        if size <= MAX_EVENTS_BYTES:
            return
        os.lseek(fd, max(0, size - MAX_EVENTS_KEEP_BYTES), os.SEEK_SET)
        chunks = []
        remaining = MAX_EVENTS_KEEP_BYTES
        while remaining > 0:
            chunk = os.read(fd, min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        tail = b"".join(chunks)
        nl = tail.find(b"\n")
        tail = tail[nl + 1:] if nl != -1 else b""
        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        if tail:
            view = memoryview(tail)
            written = 0
            while written < len(view):
                n = os.write(fd, view[written:])
                if n <= 0:
                    break
                written += n
    except OSError:
        pass


def marker(kind, **fields):
    if RUNTIME is None:
        return
    row = {"host": HOST, "event": EVENT, "kind": kind, **fields}
    try:
        fd = _acquire_locked_file(RUNTIME / "events.jsonl")
        try:
            _bound_events_fd(fd)
            with os.fdopen(fd, "a") as f:
                fd = None  # the file object owns the descriptor from here on
                f.write(json.dumps(row, sort_keys=True) + "\n")
                f.flush()
                os.fsync(f.fileno())
        except BaseException:
            if fd is not None:
                try:
                    fcntl.flock(fd, fcntl.LOCK_UN)
                except OSError:
                    pass
                os.close(fd)
            raise
        _fsync_dir(RUNTIME)
    except (OSError, ValueError) as exc:
        print("Winthos receipt ERROR: " + type(exc).__name__, file=sys.stderr)


@contextlib.contextmanager
def locked_state():
    fd = _acquire_locked_file(RUNTIME / "state.lock")
    with os.fdopen(fd, "r+") as lock:
        path = RUNTIME / "state.json"
        state = {}
        if os.path.lexists(path):
            with os.fdopen(private_open(path, os.O_RDONLY), "rb") as handle:
                if os.fstat(handle.fileno()).st_size > MAX_STATE_BYTES:
                    raise ValueError("session state exceeds size limit")
                raw = handle.read(MAX_STATE_BYTES + 1)
                if len(raw) > MAX_STATE_BYTES:
                    raise ValueError("session state exceeds size limit")
                state = json.loads(raw.decode("utf-8"))
            if not isinstance(state, dict):
                raise ValueError("invalid session state")
        before = json.dumps(state, sort_keys=True)
        yield state
        serialized = json.dumps(state, sort_keys=True)
        if serialized == before:
            return
        fd, tmp = tempfile.mkstemp(prefix="state-", dir=RUNTIME)
        try:
            with os.fdopen(fd, "w") as handle:
                handle.write(serialized)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, path)
            _fsync_dir(RUNTIME)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)


def _unquote_diff_header(hdr):
    if not (hdr.startswith('"') and hdr.endswith('"') and len(hdr) >= 2):
        return hdr
    inner = hdr[1:-1]
    out = bytearray()
    idx = 0
    escapes = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}
    while idx < len(inner):
        ch = inner[idx]
        if ch == "\\" and idx + 1 < len(inner):
            nxt = inner[idx + 1]
            if nxt in "01234567":
                oct_digits = nxt
                step = 2
                while step <= 3 and idx + step < len(inner) and inner[idx + step] in "01234567":
                    oct_digits += inner[idx + step]
                    step += 1
                out.append(int(oct_digits, 8) & 0xFF)
                idx += 1 + len(oct_digits)
                continue
            if nxt in escapes:
                out.append(escapes[nxt])
                idx += 2
                continue
            out.extend(nxt.encode("utf-8", "surrogateescape"))
            idx += 2
            continue
        out.extend(ch.encode("utf-8", "surrogateescape"))
        idx += 1
    return out.decode("utf-8", "surrogateescape")


def _decode_file_uri(value):
    if not isinstance(value, str):
        return value
    stripped = value.strip()
    if not stripped.lower().startswith("file:"):
        return value
    try:
        parsed = urllib.parse.urlsplit(stripped)
    except ValueError:
        return value
    if parsed.scheme.lower() != "file":
        return value
    if parsed.netloc and parsed.netloc.lower() not in ("", "localhost"):
        raise ValueError("remote file URI unsupported")
    decoded = parsed.path or ""
    for _ in range(8):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    else:
        if urllib.parse.unquote(decoded) != decoded:
            marker("path_decode_bound")
            raise ValueError("excessive file URI percent-encoding")
    if not decoded:
        raise ValueError("empty file URI path")
    return decoded


def resolve_workspace_file(value):
    decoded = _decode_file_uri(value)
    path = pathlib.Path(decoded)
    path = (WORKSPACE / path).resolve() if not path.is_absolute() else path.resolve()
    if path == WORKSPACE or WORKSPACE not in path.parents:
        raise ValueError("path outside workspace")
    return path


def _changed_paths_info(payload):
    """Resolve every changed path, including multi-file patches. Never follow outside the workspace."""
    found = []
    raw_ti = payload.get("tool_input") if payload.get("tool_input") not in (None, "", {}) else payload.get("toolInput")
    ti = _parse_mapping(raw_ti) or {}
    mappings = [payload, ti]
    for base_map in (ti, payload):
        for nk in NESTED_INPUT_KEYS:
            nested = _parse_mapping(base_map.get(nk))
            if nested is not None:
                mappings.append(nested)
                for nk2 in NESTED_INPUT_KEYS:
                    nested2 = _parse_mapping(nested.get(nk2))
                    if nested2 is not None:
                        mappings.append(nested2)
    for m_obj in mappings:
        for key in PATH_FIELD_KEYS:
            v = m_obj.get(key)
            if isinstance(v, str) and v:
                found.append(v)
        for key in ("edits", "files", "paths"):
            v = m_obj.get(key)
            if isinstance(v, list):
                for item in v:
                    if isinstance(item, str) and item:
                        found.append(item)
                    elif isinstance(item, dict):
                        for k2 in PATH_FIELD_KEYS:
                            if isinstance(item.get(k2), str) and item[k2]:
                                found.append(item[k2])
    patches = []
    if isinstance(raw_ti, str) and raw_ti.strip() and _parse_mapping(raw_ti) is None:
        patches.append(raw_ti)
    for m_obj in mappings:
        for p_key in ("patch", "input"):
            pv = m_obj.get(p_key)
            if isinstance(pv, str) and pv:
                patches.append(pv)
    for patch in patches:
        for m in re.findall(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", patch, re.MULTILINE):
            cleaned = m.rstrip("\r").strip()
            if cleaned:
                found.append(cleaned)
        for m in re.findall(r"^(?:---|\+\+\+) ([^\t\r\n]+)", patch, re.MULTILINE):
            hdr = m.rstrip("\r").strip()
            if not hdr or hdr == "/dev/null" or hdr == '"/dev/null"':
                continue
            if hdr.startswith('"') and hdr.endswith('"') and len(hdr) > 2:
                hdr = _unquote_diff_header(hdr)
            if hdr.startswith(("a/", "b/")) and len(hdr) > 2:
                found.append(hdr[2:])
                if os.path.lexists(WORKSPACE / hdr):
                    found.append(hdr)
            else:
                found.append(hdr)
    out = []
    rejected = 0
    for p in found:
        try:
            rp = resolve_workspace_file(p)
        except (OSError, ValueError, RuntimeError):
            marker("path_escape_rejected")
            rejected += 1
            continue
        if (rp.is_file() and not rp.is_symlink()) or not os.path.lexists(rp):
            out.append(str(rp))
        else:
            marker("non_regular_path_rejected")
            rejected += 1
    if rejected and HAS_SESSION and RUNTIME is not None:
        try:
            with locked_state() as state:
                state["coverage_incomplete"] = int(state.get("coverage_incomplete", 0) or 0) + 1
        except Exception as exc:
            _record_state_error(exc)
    return sorted(set(out)), bool(found)


def changed_paths(payload):
    paths, _ = _changed_paths_info(payload)
    return paths


class _HookDeadline(BaseException):
    pass


def _hook_deadline_handler(signum, frame):
    raise _HookDeadline("complete hook deadline exceeded")


def run_scanner(command, timeout, *, cwd=None, env=None, diagnostics=False):
    proc = None
    prior_mask = None
    try:
        if HOST == "mcode" and hasattr(signal, "pthread_sigmask"):
            prior_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGALRM})
        try:
            proc = subprocess.Popen(
                command,
                stdout=2 if diagnostics else subprocess.DEVNULL,
                stderr=2 if diagnostics else subprocess.DEVNULL,
                start_new_session=True, cwd=cwd, env=env,
            )
        finally:
            if prior_mask is not None:
                signal.pthread_sigmask(signal.SIG_SETMASK, prior_mask)
        return proc.wait(timeout=timeout)
    except BaseException:
        if proc is not None:
            cleanup_mask = None
            if HOST == "mcode" and hasattr(signal, "pthread_sigmask"):
                cleanup_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGALRM})
            try:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except (ProcessLookupError, PermissionError):
                    pass
                try:
                    proc.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    pass
                finally:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except (ProcessLookupError, PermissionError):
                        pass
                try:
                    proc.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    pass
            finally:
                if cleanup_mask is not None:
                    signal.pthread_sigmask(signal.SIG_SETMASK, cleanup_mask)
        raise


def _stream_sha256(path, max_bytes=64 * 1024 * 1024, *, dir_fd=None):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags, dir_fd=dir_fd)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError("non-regular file")
        mode = "100755" if st.st_mode & 0o111 else "100644"
        if max_bytes is not None and st.st_size > max_bytes:
            return f"oversize:{st.st_size}:{st.st_mtime_ns}", mode
        h = hashlib.sha256()
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if max_bytes is not None and total > max_bytes:
                return f"oversize:{total}:{st.st_mtime_ns}", mode
            h.update(chunk)
        return h.hexdigest(), mode
    finally:
        os.close(fd)


def _workspace_file_sha256(path, max_bytes=64 * 1024 * 1024):
    if WORKSPACE is None or not WORKSPACE.is_absolute():
        raise ValueError("workspace unavailable")
    relative = pathlib.Path(path).relative_to(WORKSPACE)
    if not relative.parts or any(part in ("", ".", "..") for part in relative.parts):
        raise ValueError("invalid workspace path")
    components = WORKSPACE.parts[1:] + relative.parts[:-1]
    if sys.platform == "darwin" and components and components[0] in ("var", "tmp", "etc"):
        alias = "/" + components[0]
        try:
            target = os.readlink(alias)
        except OSError:
            target = None
        if target in ("private" + alias, "/private" + alias):
            components = ("private",) + components
    flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    descriptor = os.open(WORKSPACE.anchor, flags)
    try:
        for component in components:
            next_descriptor = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_descriptor
        return _stream_sha256(relative.parts[-1], max_bytes, dir_fd=descriptor)
    finally:
        os.close(descriptor)


def _safe_path_executable(tool):
    found = shutil.which(tool)
    if not found:
        return None
    cand = pathlib.Path(found)
    if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand.parent) or _has_writable_ancestor(cand.parent):
        return None
    try:
        resolved = cand.resolve(strict=True)
        if not _is_clean_nonroot_abs(resolved) or _has_symlink_ancestor(resolved.parent) or _has_writable_ancestor(resolved):
            return None
        ws_root = WORKSPACE
        if ws_root is None:
            with contextlib.suppress(OSError):
                ws_root = pathlib.Path(os.getcwd())
        if ws_root is not None:
            with contextlib.suppress(OSError):
                ws_root = _tool_workspace_root(ws_root)
        if (
            ws_root is not None
            and ws_root != pathlib.Path("/")
            and (resolved == ws_root or ws_root in resolved.parents)
        ):
            return None
        st = os.stat(resolved)
    except OSError:
        return None
    if not stat.S_ISREG(st.st_mode) or (st.st_mode & 0o022) or not os.access(resolved, os.X_OK, follow_symlinks=False):
        return None
    return str(resolved)


def resolve_tool(tool):
    raw_tools = os.environ.get("WINTHOS_TOOLS_DIR", "").strip()
    if raw_tools:
        tools = pathlib.Path(raw_tools)
    else:
        home = _trusted_home()
        if home is None:
            return None
        tools = home / ".agents" / "winthos" / "tools"
    if (
        not _is_clean_nonroot_abs(tools)
        or _has_symlink_ancestor(tools)
        or _has_writable_ancestor(_existing_target_or_ancestor(tools))
    ):
        return None
    manifest = tools / f"{tool}.json"
    if not os.path.lexists(manifest):
        return _safe_path_executable(tool)
    if manifest.is_symlink():
        return None
    try:
        if manifest.lstat().st_mode & 0o022 or _has_writable_ancestor(manifest):
            return None
        payload = json.loads(_read_regular_nofollow_text(manifest, 65536))
        if not isinstance(payload, dict):
            return None
        executable = payload.get("executable")
        if not isinstance(executable, str) or not executable:
            return None
        binary = pathlib.Path(executable)
        if (
            not _is_clean_nonroot_abs(binary)
            or _has_symlink_ancestor(binary)
            or _has_writable_ancestor(binary)
            or not binary.is_file()
            or (binary.stat().st_mode & 0o022)
            or not os.access(executable, os.X_OK, follow_symlinks=False)
        ):
            return None
        resolved_binary = binary.resolve(strict=True)
        ws_root = WORKSPACE
        if ws_root is None:
            with contextlib.suppress(OSError):
                ws_root = pathlib.Path(os.getcwd())
        if ws_root is not None:
            with contextlib.suppress(OSError):
                ws_root = _tool_workspace_root(ws_root)
        if (
            ws_root is not None
            and ws_root != pathlib.Path("/")
            and (resolved_binary == ws_root or ws_root in resolved_binary.parents)
        ):
            return None
        expected_sha = payload.get("artifact_sha256")
        if not isinstance(expected_sha, str) or len(expected_sha) != 64 or \
                any(c not in "0123456789abcdefABCDEF" for c in expected_sha):
            return None
        actual_sha, _ = _stream_sha256(resolved_binary, max_bytes=MAX_MANIFEST_BINARY_BYTES)
        if actual_sha != expected_sha.lower():
            return None
        return str(resolved_binary)
    except (OSError, ValueError, TypeError):
        return None


def _prune_old_reports(runtime, keep, protected=()):
    """Bound retained redacted gitleaks reports; never follow or unlink symlinks."""
    if runtime is None or keep < 1:
        return
    protected_set = set(protected)
    candidates = []
    try:
        with os.scandir(runtime) as it:
            for entry in it:
                name = entry.name
                if not (name.startswith("gitleaks-") and name.endswith(".json")):
                    continue
                if entry.is_symlink() or not entry.is_file(follow_symlinks=False):
                    continue
                st = entry.stat(follow_symlinks=False)
                candidates.append((entry.path in protected_set, st.st_mtime_ns, name, entry.path))
    except OSError:
        return
    if len(candidates) <= keep:
        return
    candidates.sort()
    for _, _, _, victim in candidates[:len(candidates) - keep]:
        try:
            os.unlink(victim)
        except OSError:
            pass


MAX_SNAPSHOT_FILE_BYTES = 64 * 1024 * 1024
MAX_SNAPSHOT_TOTAL_BYTES = 256 * 1024 * 1024
MAX_SNAPSHOT_FILES = 1024


def _open_directory_nofollow(path):
    path = pathlib.Path(path)
    if not path.is_absolute():
        raise OSError("directory path must be absolute")
    components = path.parts[1:]
    if any(component in ("", ".", "..") for component in components):
        raise OSError("directory path must not contain dot segments")
    if sys.platform == "darwin" and components and components[0] in ("var", "tmp", "etc"):
        alias = "/" + components[0]
        if _is_platform_convenience_symlink(pathlib.Path(alias)):
            components = ("private",) + components
    flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    descriptor = os.open(path.anchor, flags)
    try:
        for component in components:
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def _snapshot_workspace_files(paths, _snapshot_base=None):
    """Copy each resolved workspace file into a private snapshot using dirfd-relative
    O_NOFOLLOW opens, so a symlink swapped in after changed_paths resolution cannot
    redirect the scanner outside the workspace."""
    # main() rejects WORKSPACE is None before calling gitleaks(); direct unit tests
    # that invoke gitleaks() without configure() pass synthetic argv paths with WORKSPACE=None.
    if WORKSPACE is None:
        return list(paths), None, []
    if RUNTIME is None and _snapshot_base is None:
        temporary = None
        try:
            temporary = pathlib.Path(tempfile.mkdtemp(prefix="winthos-hook-snapshot-"))
            if (not _is_clean_nonroot_abs(temporary)
                    or _has_symlink_ancestor(temporary)
                    or _has_writable_ancestor(temporary)):
                return [], temporary, ["snapshot_temporary_directory_untrusted"]
            resolved = temporary.resolve(strict=True)
            if any(resolved.is_relative_to(pathlib.Path(base).resolve())
                   for base in (WORKSPACE, ROOT)):
                return [], temporary, ["snapshot_temporary_directory_in_payload"]
            snapshots, _, errors = _snapshot_workspace_files(
                paths, _snapshot_base=temporary)
            return snapshots, temporary, errors
        except (OSError, ValueError, RuntimeError) as exc:
            _cleanup_snapshot(temporary)
            return [], None, [type(exc).__name__]
    base_dir = RUNTIME if _snapshot_base is None else _snapshot_base
    dir_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    file_flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    errors = []
    snapshot_dir = None
    try:
        rt_fd = _open_directory_nofollow(base_dir)
    except OSError as exc:
        return [], None, [type(exc).__name__]
    try:
        for _ in range(16):
            snap_name = f"scan-snapshot-{os.urandom(8).hex()}"
            try:
                os.mkdir(snap_name, 0o700, dir_fd=rt_fd)
            except FileExistsError:
                continue
            snap_fd = os.open(snap_name, dir_flags, dir_fd=rt_fd)
            try:
                os.fchmod(snap_fd, 0o700)
            finally:
                os.close(snap_fd)
            snapshot_dir = pathlib.Path(base_dir) / snap_name
            break
        if snapshot_dir is None:
            return [], None, ["FileExistsError"]
    except OSError as exc:
        return [], None, [type(exc).__name__]
    finally:
        os.close(rt_fd)
    try:
        workspace_fd = _open_directory_nofollow(WORKSPACE)
    except OSError as exc:
        errors.append(type(exc).__name__)
        return [], snapshot_dir, errors
    snapshot_paths = []
    snapshot_bytes = 0
    snapshot_files = 0
    try:
        for index, raw in enumerate(paths):
            if snapshot_files >= MAX_SNAPSHOT_FILES:
                errors.append("snapshot_file_budget_exceeded")
                break
            try:
                rel = pathlib.Path(raw).relative_to(WORKSPACE)
            except ValueError:
                errors.append("snapshot_path_outside_workspace")
                continue
            if not rel.parts or any(part in ("", ".", "..") for part in rel.parts):
                errors.append("snapshot_path_invalid")
                continue
            parent_fd = workspace_fd
            opened = []
            try:
                for component in rel.parts[:-1]:
                    next_fd = os.open(component, dir_flags, dir_fd=parent_fd)
                    opened.append(next_fd)
                    parent_fd = next_fd
                file_fd = os.open(rel.parts[-1], file_flags, dir_fd=parent_fd)
                try:
                    st = os.fstat(file_fd)
                    if not stat.S_ISREG(st.st_mode):
                        errors.append("snapshot_non_regular")
                        continue
                    if st.st_size > MAX_SNAPSHOT_FILE_BYTES:
                        errors.append("snapshot_oversize")
                        continue
                    if st.st_size > MAX_SNAPSHOT_TOTAL_BYTES - snapshot_bytes:
                        errors.append("snapshot_total_bytes_exceeded")
                        continue
                    snapshot_files += 1
                    unit_dir = snapshot_dir / f"{index:06d}"
                    os.mkdir(unit_dir, 0o700)
                    unit_fd = os.open(unit_dir, dir_flags)
                    try:
                        os.fchmod(unit_fd, 0o700)
                        leaf_name = rel.parts[-1]
                        out_fd = os.open(
                            leaf_name,
                            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
                            0o600,
                            dir_fd=unit_fd,
                        )
                    finally:
                        os.close(unit_fd)
                    target = unit_dir / leaf_name
                    total = 0
                    oversize = False
                    budget_exceeded = False
                    try:
                        while True:
                            chunk = os.read(file_fd, 1024 * 1024)
                            if not chunk:
                                break
                            total += len(chunk)
                            if total > MAX_SNAPSHOT_FILE_BYTES:
                                oversize = True
                                break
                            if snapshot_bytes + len(chunk) > MAX_SNAPSHOT_TOTAL_BYTES:
                                budget_exceeded = True
                                break
                            snapshot_bytes += len(chunk)
                            view = memoryview(chunk)
                            while view:
                                written = os.write(out_fd, view)
                                if written <= 0:
                                    raise OSError("zero-progress write while snapshotting")
                                view = view[written:]
                    except BaseException:
                        os.close(out_fd)
                        out_fd = -1
                        try:
                            target.unlink(missing_ok=True)
                        except OSError:
                            pass
                        raise
                    finally:
                        if out_fd >= 0:
                            os.close(out_fd)
                    if oversize or budget_exceeded:
                        target.unlink(missing_ok=True)
                        errors.append("snapshot_total_bytes_exceeded"
                                      if budget_exceeded else "snapshot_oversize")
                        continue
                    snapshot_paths.append(str(target))
                finally:
                    os.close(file_fd)
            except OSError as exc:
                errors.append(type(exc).__name__)
            finally:
                for fd in reversed(opened):
                    os.close(fd)
    finally:
        os.close(workspace_fd)
    return snapshot_paths, snapshot_dir, errors


def _cleanup_snapshot(snapshot_dir):
    if snapshot_dir is None:
        return
    try:
        for cur_root, dirs, files in os.walk(snapshot_dir, topdown=False, followlinks=False):
            cur_path = pathlib.Path(cur_root)
            for fname in files:
                try:
                    (cur_path / fname).unlink()
                except OSError:
                    pass
            for dname in dirs:
                try:
                    (cur_path / dname).rmdir()
                except OSError:
                    pass
        snapshot_dir.rmdir()
    except OSError:
        pass


def _annotate_report_sources(report, source_paths):
    rows = json.loads(_read_regular_nofollow_text(report, limit=MAX_STATE_BYTES))
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("invalid finding report schema")
    for row in rows:
        snapshot = row.get("File")
        original = source_paths.get(os.path.normpath(snapshot)) if isinstance(snapshot, str) else None
        if original is None:
            raise ValueError("finding path has no snapshot source mapping")
        row["OriginalFile"] = original
    encoded = (json.dumps(rows, sort_keys=True) + "\n").encode("utf-8")
    if len(encoded) > MAX_STATE_BYTES:
        raise ValueError("annotated finding report exceeds size limit")
    dir_flags = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    parent_fd = os.open(report.parent, dir_flags)
    tmp_name = f".report-sources-{os.urandom(16).hex()}"
    try:
        rep_st = os.stat(report.name, dir_fd=parent_fd, follow_symlinks=False)
        if not stat.S_ISREG(rep_st.st_mode):
            raise ValueError("finding report is not a regular file")
        out_fd = os.open(
            tmp_name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
            0o600,
            dir_fd=parent_fd,
        )
        try:
            os.fchmod(out_fd, 0o600)
            view = memoryview(encoded)
            while view:
                written = os.write(out_fd, view)
                if written <= 0:
                    raise OSError("short write while annotating finding report")
                view = view[written:]
            os.fsync(out_fd)
        finally:
            os.close(out_fd)
        os.replace(tmp_name, report.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        os.fsync(parent_fd)
    finally:
        try:
            os.unlink(tmp_name, dir_fd=parent_fd)
        except FileNotFoundError:
            pass
        finally:
            os.close(parent_fd)


def gitleaks(paths):
    exe = resolve_tool("gitleaks")
    bin_dir = ROOT / "bin"
    hook_launcher = bin_dir / "winthos-hook"
    hook_script = bin_dir / "winthos_hook.py"
    config_dir = ROOT / "config"
    config = config_dir / "gitleaks.toml"
    ignore = config_dir / "empty-ignore"
    if (
        not exe
        or not _is_clean_nonroot_abs(ROOT)
        or _has_symlink_ancestor(ROOT)
        or _has_writable_ancestor(bin_dir)
        or _has_writable_ancestor(config_dir)
        or _has_writable_ancestor(config)
        or _has_writable_ancestor(ignore)
        or bin_dir.is_symlink()
        or hook_launcher.is_symlink()
        or hook_script.is_symlink()
        or config_dir.is_symlink()
        or config.is_symlink()
        or ignore.is_symlink()
        or not config.is_file()
        or not ignore.is_file()
        or (config.stat().st_mode & 0o022)
        or (ignore.stat().st_mode & 0o022)
    ):
        return "ERROR", "COVERAGE_INCOMPLETE: scanner or trusted configuration unavailable", []
    scan_paths, snapshot_dir, snapshot_errors = _snapshot_workspace_files(paths)
    scan_targets = (
        [str(snapshot_dir)]
        if snapshot_dir is not None and scan_paths
        else scan_paths
    )
    source_paths = {}
    if snapshot_dir is not None and RUNTIME is not None:
        for scanned in scan_paths:
            try:
                snapshot = pathlib.Path(scanned)
                relative = snapshot.relative_to(snapshot_dir)
                index_num = int(snapshot.parent.name)
                original = pathlib.Path(paths[index_num]).relative_to(WORKSPACE).as_posix()
                for alias in (
                    str(snapshot),
                    os.path.realpath(str(snapshot)),
                    relative.as_posix(),
                    snapshot.relative_to(snapshot_dir.parent).as_posix(),
                ):
                    source_paths[os.path.normpath(alias)] = original
            except (OSError, ValueError, IndexError):
                continue
    try:
        return _gitleaks_scan(
            scan_targets, exe, config, ignore, extra_errors=snapshot_errors,
            source_paths=source_paths,
        )
    finally:
        _cleanup_snapshot(snapshot_dir)


def _gitleaks_scan(paths, exe, config, ignore, extra_errors=(), source_paths=None):
    deadline = time.monotonic() + SCANNER_TIMEOUT
    findings = False
    errors = list(extra_errors)
    reports = []
    transient = RUNTIME is None
    for path in paths:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            errors.append("hook deadline exceeded")
            break
        report = None
        if not transient:
            try:
                fd, filename = tempfile.mkstemp(prefix="gitleaks-", suffix=".json", dir=RUNTIME)
                os.close(fd)
                report = pathlib.Path(filename)
            except OSError as exc:
                errors.append(type(exc).__name__)
                report = None
        keep_report = False
        command = [exe, "dir", "--config", str(config), "--gitleaks-ignore-path", str(ignore),
                   "--ignore-gitleaks-allow", "--redact=100", "--no-banner", "--timeout",
                   str(max(1, int(remaining))), "--exit-code", "3"]
        if report is not None:
            command += ["--report-format", "json", "--report-path", str(report)]
        command.append(f"./{path}" if str(path).startswith("-") else path)
        try:
            code = run_scanner(command, remaining)
            if code == 3 and not transient and report is not None:
                if source_paths:
                    try:
                        _annotate_report_sources(report, source_paths)
                    except (OSError, ValueError, UnicodeError) as exc:
                        errors.append("report source mapping failed: " + type(exc).__name__)
                keep_report = True
                reports.append(str(report))
        except subprocess.TimeoutExpired:
            errors.append("scanner timeout")
            break
        except OSError as exc:
            errors.append(type(exc).__name__)
            continue
        finally:
            if report is not None and (transient or not keep_report):
                report.unlink(missing_ok=True)
        if code == 3:
            findings = True
        elif code != 0:
            errors.append(f"scanner exit {code}")
    if reports and not transient:
        _prune_old_reports(RUNTIME, MAX_KEPT_REPORTS, protected=reports[-MAX_KEPT_REPORTS:])
    status = "FINDINGS" if findings else ("ERROR" if errors else "CLEAN")
    return status, "; ".join(errors) or None, reports


def mark_wrote(paths):
    if not HAS_SESSION or RUNTIME is None:
        return
    with locked_state() as state:
        previous = set(state.get("paths", []))
        candidates = sorted(previous | {
            str(pathlib.Path(p).relative_to(WORKSPACE)) for p in paths
        })
        kept = []
        path_bytes = 2
        for value in candidates:
            if len(kept) >= MAX_TRACKED_PATHS:
                break
            cost = len(json.dumps(value).encode("utf-8")) + (2 if kept else 0)
            if path_bytes + cost > MAX_TRACKED_PATH_BYTES:
                continue
            kept.append(value)
            path_bytes += cost
        state["paths"] = kept
        if len(kept) != len(candidates):
            state["coverage_incomplete"] = int(state.get("coverage_incomplete", 0) or 0) + 1


def record_l1_result(status):
    if not HAS_SESSION or RUNTIME is None or status not in ("FINDINGS", "ERROR"):
        return
    with locked_state() as state:
        if status == "FINDINGS":
            state["l1_findings"] = int(state.get("l1_findings", 0) or 0) + 1
        else:
            state["l1_errors"] = int(state.get("l1_errors", 0) or 0) + 1


def deterministic_l2():
    base = os.environ.get("WINTHOS_BASE_REF", "").strip()
    if not base:
        return "INCOMPLETE", "WINTHOS_BASE_REF is required"
    if base.startswith("-"):
        return "INCOMPLETE", "invalid WINTHOS_BASE_REF"
    if WORKSPACE is None:
        return "INCOMPLETE", "workspace unavailable"
    scanner = ROOT / "bin" / "winthos-scan"
    try:
        if (
            not _is_clean_nonroot_abs(ROOT)
            or _has_symlink_ancestor(scanner)
            or _has_writable_ancestor(scanner)
            or scanner.is_symlink()
            or not scanner.is_file()
            or (scanner.stat().st_mode & 0o022)
        ):
            return "INCOMPLETE", "untrusted L2 scanner"
        environment = dict(os.environ)
        environment["WINTHOS_HOST"] = HOST
        code = run_scanner(
            [
                sys.executable, "-I", "-B", str(scanner), "l2",
                "--base", base, "--timeout", "3" if HOST == "mcode" else "20",
            ],
            6 if HOST == "mcode" else 45,
            cwd=str(WORKSPACE), env=environment, diagnostics=True,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return "INCOMPLETE", type(exc).__name__
    status = {0: "CLEAN", 3: "FINDINGS"}.get(code, "INCOMPLETE")
    return status, f"base={base}; scanner_exit={code}"


def reserve_review(l2_findings=False):
    if not HAS_SESSION or RUNTIME is None:
        return None
    suppressed_fields = None
    requested_out = None
    with locked_state() as state:
        paths = state.get("paths", [])
        cov_gap = int(state.get("coverage_incomplete", 0) or 0)
        l1_errors = int(state.get("l1_errors", 0) or 0)
        if not paths and not cov_gap and not l1_errors and not l2_findings:
            return None
        records = []
        for value in paths:
            try:
                path = resolve_workspace_file(value)
            except (OSError, ValueError, RuntimeError):
                records.append({"path": value, "rejected": True})
                continue
            try:
                file_sha, file_mode = _workspace_file_sha256(path)
            except FileNotFoundError:
                records.append({"path": value, "sha256": None, "mode": None})
                continue
            except (OSError, ValueError):
                records.append({"path": value, "rejected": True})
                continue
            records.append({"path": value, "sha256": file_sha, "mode": file_mode})
        if cov_gap:
            records.append({"coverage_incomplete": cov_gap})
        if l2_findings:
            records.append({"l2_findings": 1})
        records.append({
            "l1_findings": int(state.get("l1_findings", 0) or 0),
            "l1_errors": l1_errors,
        })
        snapshot = hashlib.sha256(json.dumps(
            records, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
        if state.get("requested_snapshot") == snapshot or state.get("continuations", 0) >= 3:
            suppressed_reason = "continuation_cap" if state.get("continuations", 0) >= 3 else "unchanged_snapshot"
            suppressed_fields = {
                "reason": suppressed_reason,
                "continuations": int(state.get("continuations", 0) or 0),
                "l1_findings": int(state.get("l1_findings", 0) or 0),
                "coverage_incomplete": cov_gap,
                "l1_errors": l1_errors,
            }
            if l2_findings:
                suppressed_fields["l2_findings"] = 1
        else:
            state["requested_snapshot"] = snapshot
            state["continuations"] = state.get("continuations", 0) + 1
            requested_out = {"l1_findings": state.get("l1_findings", 0)}
            if cov_gap:
                requested_out["coverage_incomplete"] = cov_gap
            if l1_errors:
                requested_out["l1_errors"] = l1_errors
            if l2_findings:
                requested_out["l2_findings"] = 1
    if suppressed_fields is not None:
        marker("l2_continuation_suppressed", **suppressed_fields)
        return {"suppressed": suppressed_fields["reason"]}
    marker("l2_review_requested", **requested_out)
    return requested_out


def emit(obj):
    sys.stdout.write(json.dumps(obj) + "\n")


def main():
    global RUNTIME, HAS_SESSION, STATE_ERROR
    os.umask(0o077)
    STATE_ERROR = False
    payload = read_payload()
    try:
        configure(payload)
    except Exception as exc:
        RUNTIME = None
        HAS_SESSION = False
        _record_state_error(exc)
    if payload.get(PAYLOAD_DROPPED_KEY):
        drop_reason = str(payload.get("__winthos_drop_reason__") or "dropped")
        marker("payload_dropped_coverage_incomplete", reason=drop_reason)
        is_post_write_event = EVENT in ("post-write", "post-tool", "post-batch", "post_tool_use")
        if is_post_write_event and HAS_SESSION and RUNTIME is not None:
            try:
                with locked_state() as state:
                    state["coverage_incomplete"] = int(state.get("coverage_incomplete", 0) or 0) + 1
            except Exception as exc:
                _record_state_error(exc)
        if EVENT not in ("stop", "session_end"):
            if is_post_write_event and STATE_ERROR:
                return _emit_state_error_and_exit()
            emit({})
            return 0
    tool, tool_candidates = _effective_tool_names(payload)
    marker("invoked", tool=tool)
    if payload.get("hook_event_name") == "PostToolUseFailure" or payload.get("is_error") is True:
        emit({})
        return 0

    if EVENT in ("post-write", "post-tool", "post-batch", "post_tool_use"):
        if EVENT == "post-tool":
            should_skip = not (tool_candidates & WRITE_TOOLS)
        elif EVENT == "post-batch":
            should_skip = False
        else:
            should_skip = bool(tool) and not (tool_candidates & WRITE_TOOLS)
        if should_skip:
            marker("skipped_non_write_tool", tool=tool)
            emit({})
            return 0
        if WORKSPACE is None:
            print("Winthos L1: ERROR; workspace unavailable", file=sys.stderr)
            emit({})
            return 0
        if STATE_ERROR:
            return _emit_state_error_and_exit()
        all_paths, saw_raw_paths = _changed_paths_info(payload)
        if STATE_ERROR:
            return _emit_state_error_and_exit()
        if not all_paths:
            if tool_candidates & WRITE_TOOLS:
                marker("no_paths_write_tool", tool=tool)
                if not saw_raw_paths and HAS_SESSION and RUNTIME is not None:
                    try:
                        with locked_state() as state:
                            state["coverage_incomplete"] = int(state.get("coverage_incomplete", 0) or 0) + 1
                    except Exception as exc:
                        _record_state_error(exc)
                if STATE_ERROR:
                    return _emit_state_error_and_exit()
            else:
                marker("no_paths")
            emit({})
            return 0
        try:
            mark_wrote(all_paths)
        except Exception as exc:
            _record_state_error(exc)
        if STATE_ERROR:
            return _emit_state_error_and_exit()
        paths = [
            path for path in all_paths
            if pathlib.Path(path).is_file() and not pathlib.Path(path).is_symlink()
        ]
        if not paths:
            marker("l1_no_regular_files", paths=0)
            emit({})
            return 0
        status, err, reports = gitleaks(paths)
        try:
            record_l1_result(status)
        except Exception as exc:
            _record_state_error(exc)
        if STATE_ERROR:
            return _emit_state_error_and_exit()
        marker("l1_result", status=status, error=err, paths=len(paths), reports=reports)
        if status == "FINDINGS" and HOST == "claude":
            if RUNTIME is not None:
                detail = "Inspect the redacted reports in " + str(RUNTIME) + "."
            else:
                detail = "Runtime state directory unavailable; inspect the edited files directly."
            emit({"decision": "block", "reason": "Winthos L1 found possible secrets. " + detail})
        else:
            if status != "CLEAN":
                if RUNTIME is not None:
                    print(f"Winthos L1: {status}; redacted reports: {RUNTIME}", file=sys.stderr)
                else:
                    print(f"Winthos L1: {status}; runtime state unavailable", file=sys.stderr)
            emit({})
        return 0

    if EVENT in ("stop", "session_end"):
        l2_status, l2_detail = deterministic_l2()
        if RUNTIME is not None:
            marker("l2_result", status=l2_status, detail=l2_detail)
        if l2_status != "CLEAN":
            print(f"Winthos deterministic L2: {l2_status}; {l2_detail}", file=sys.stderr)
        supported = HOST == "claude" or (
            HOST == "antigravity" and payload.get("terminationReason") == "NO_TOOL_CALL")
        review = None
        state_error = RUNTIME is None
        if supported and not payload.get("stop_hook_active"):
            try:
                review = (
                    reserve_review(l2_findings=True)
                    if l2_status == "FINDINGS"
                    else reserve_review()
                )
            except Exception as exc:
                state_error = True
                print("Winthos state ERROR: " + type(exc).__name__, file=sys.stderr)
                if HOST == "claude":
                    emit({"decision": "block",
                          "reason": "Winthos session state is unreadable; the secret-scan status "
                                    "cannot be confirmed. Use winthos-security-scan to review this "
                                    "task's changed files in this session before stopping."})
                    return 0
        if review and review.get("suppressed"):
            emit({})
        elif review:
            findings = review["l1_findings"]
            cov_gap = int(review.get("coverage_incomplete", 0) or 0)
            l1_errors = int(review.get("l1_errors", 0) or 0)
            finding_note = (f"Winthos L1 FINDINGS ({findings}) scan(s) reported possible secrets. "
                            "Inspect the redacted reports and include their resolution status. ") if findings else ""
            cov_note = (f"Winthos COVERAGE_INCOMPLETE: {cov_gap} post-write event(s) had incomplete path "
                        "tracking because of payload, parser, hook failure, or tracking-budget limits. ") if cov_gap else ""
            err_note = (f"Winthos L1 ERROR: {l1_errors} post-write scan(s) could not run (scanner or trusted "
                        "configuration unavailable, or deadline exceeded); those writes were not L1-scanned. ") if l1_errors else ""
            emit({"decision": "block" if HOST == "claude" else "continue",
                  "reason": f"Winthos deterministic L2: {l2_status}. " + finding_note + cov_note + err_note +
                  "Use winthos-security-scan to review this task's changed files in this "
                  "session. Select a real comparison ref if repository history exists; otherwise "
                  "review the changed files directly. Report the exact scope and unrun checks. "
                  "Do not initialize a repository or claim that a semantic review already ran."})
        else:
            if supported and state_error:
                if RUNTIME is not None:
                    marker("l2_not_covered", semantic_review="NOT_COVERED")
                else:
                    print("Winthos L2: NOT_COVERED; runtime state unavailable", file=sys.stderr)
                    if HOST == "claude" and not payload.get("stop_hook_active"):
                        emit({"decision": "block",
                              "reason": "Winthos session state is unavailable; the secret-scan "
                                        "status cannot be confirmed. Use winthos-security-scan "
                                        "to review this task's changed files in this session "
                                        "before stopping."})
                        return 0
            else:
                marker("l2_no_continuation", semantic_review="NOT_RUN")
            emit({})
        return 0

    emit({})
    return 0


def _format_hook_error(exc):
    detail = str(exc).replace("\r", " ").replace("\n", " ")[:200]
    return "Winthos hook ERROR: " + type(exc).__name__ + (": " + detail if detail else "")


def _run_hook_cli():
    try:
        return main()
    except Exception as exc:
        print(_format_hook_error(exc), file=sys.stderr)
        is_post_write = EVENT in ("post-write", "post-tool", "post-batch", "post_tool_use")
        recorded_gap = False
        if is_post_write and HAS_SESSION and RUNTIME is not None:
            try:
                with locked_state() as state:
                    state["coverage_incomplete"] = int(state.get("coverage_incomplete", 0) or 0) + 1
                marker("hook_error_coverage_incomplete", error=type(exc).__name__)
                recorded_gap = True
            except Exception:
                recorded_gap = False
        if is_post_write and HOST == "claude" and (RUNTIME is None or not recorded_gap):
            emit(_state_error_payload())
            return 0
        print("{}")
        return 0


if __name__ == "__main__":
    if HOST == "mcode":
        signal.signal(signal.SIGALRM, _hook_deadline_handler)
        signal.setitimer(signal.ITIMER_REAL, 8.0, 0.1)
    try:
        sys.exit(_run_hook_cli())
    except _HookDeadline:
        signal.setitimer(signal.ITIMER_REAL, 0)
        print("Winthos hook ERROR: complete mcode deadline exceeded; "
              "COVERAGE_INCOMPLETE", file=sys.stderr)
        print("{}")
        sys.exit(0)
    finally:
        if HOST == "mcode":
            signal.setitimer(signal.ITIMER_REAL, 0)