#!/usr/bin/env -S python3 -I -B
"""Winthos hook dispatcher logic. CONSTRUCTION artifact: emitted into each host's core tree.

Deterministic local checks only. Never calls a model, never reaches the network, never installs.
Exit contract for scanner wrappers: 0 CLEAN, 3 FINDINGS, 2 zero rules, other ERROR.
Hook stdout must be the host's expected JSON; the hook's own exit code stays 0 so a scanner
problem does not break the host session. Findings are reported through the host's JSON contract
and a local receipt.
"""
import contextlib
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

if os.name != "nt":
    import fcntl  # For Windows see "Windows" near the end of this file.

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
            if os.name == "nt":
                raw_bytes = raw_bytes.removeprefix(b"\xef\xbb\xbf")  # PowerShell puts a byte order mark in front.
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


def _accounts_all_listed():
    """True when a full account listing shows every user and group this Linux host can know.

    A network service can answer for one name and still leave it out of a full listing. Only
    sources that list everything count. sssd is often configured but absent; without its socket
    and its saved caches it cannot supply an account. Lookup errors go to the caller, which must
    not trust the group.
    """
    import re

    def present(path):
        try:
            os.lstat(path)
        except (FileNotFoundError, NotADirectoryError):
            return False
        return True

    try:
        with open("/etc/nsswitch.conf", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except FileNotFoundError:
        lines = []  # The C library then reads only the local files.
    for line in lines:
        database, _, sources = line.partition("#")[0].partition(":")
        if database.strip() not in ("passwd", "group", "initgroups"):
            continue
        for source in re.sub(r"\[[^\]]*\]", " ", sources).split():
            if source == "sss":
                if any(present("/var/lib/sss/" + name) for name in ("pipes/nss", "mc/passwd", "mc/group", "mc/initgroups")):
                    return False
            elif source == "systemd":
                if present("/run/systemd/userdb") and any(
                        not name.startswith("io.systemd.") for name in os.listdir("/run/systemd/userdb")):
                    return False
            elif source not in ("files", "altfiles", "extrausers"):
                return False
    return True


def _private_group_gid(euid, _cache={}):
    """Return the gid of this Linux user's private group, or None when that is not proven.

    Proven means: the user's primary group has the user's name, no other account has it as
    primary group, no group entry with that gid has another member or a password, the account
    listing is complete, and the gid is not remapped by a user namespace. The answer is kept
    for the life of the process.
    """
    if euid not in _cache:
        gid = None
        try:
            import grp
            import pwd
            me = pwd.getpwuid(euid)
            users = pwd.getpwall()
            groups = [group for group in grp.getgrall() if group.gr_gid == me.pw_gid]
            with open("/proc/self/gid_map", encoding="ascii") as handle:
                ranges = [[int(field) for field in line.split()] for line in handle]
            if (
                any(inner == outer and inner <= me.pw_gid < inner + size for inner, outer, size in ranges)
                and any(user.pw_uid == euid and user.pw_name == me.pw_name for user in users)
                and all(user.pw_uid == euid for user in users if user.pw_gid == me.pw_gid)
                and groups
                and all(
                    group.gr_name == me.pw_name
                    and set(group.gr_mem) <= {me.pw_name}
                    and group.gr_passwd in ("", "x", "*", "!", "!*", "!!")
                    for group in groups
                )
                and _accounts_all_listed()
            ):
                gid = me.pw_gid
        except (ImportError, KeyError, OSError, ValueError):
            gid = None
        _cache[euid] = gid
    return _cache[euid]


def _unsafe_write_bits(st, where):
    """True when the mode lets someone other than the caller or root write the object.

    ``where`` is the open descriptor or the path that ``st`` describes. World write is never
    safe. Group write is safe only on Linux, on the caller's own object, when its group is the
    caller's private group (umask 002 is normal there) and the object has no ACL: with an ACL
    the group bits are a mask and can hide write access for another named user. For root it is
    never safe: a service that runs with group 0 is not root.
    """
    if st.st_mode & 0o002:
        return True
    if not st.st_mode & 0o020:
        return False
    if not sys.platform.startswith("linux") or not st.st_uid or st.st_uid != os.geteuid():
        return True
    if st.st_gid != _private_group_gid(st.st_uid):
        return True
    try:
        return any(name.startswith("system.") and "acl" in name for name in os.listxattr(where))
    except OSError:
        return True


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
            if _unsafe_write_bits(st, cur) and not (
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
            previous_mode = stat.S_IMODE(os.fstat(descriptor).st_mode)
            os.fchmod(descriptor, 0o700)
            return previous_mode
        return 0o700
    finally:
        os.close(descriptor)


HOST_PLUGIN_DATA_ENV = {
    "claude": "CLAUDE_PLUGIN_DATA",
    "qoder": "QODER_PLUGIN_DATA",
    "antigravity": "PLUGIN_DATA",
}


def _is_shared_state_dir(path):
    """True when the state folder itself is a folder such as /tmp. There another account can make entries first."""
    try:
        st = path.stat()
    except OSError:
        return False  # It does not exist yet, or what opens it reports the error.
    return bool(st.st_mode & stat.S_ISVTX) and _unsafe_write_bits(st, path)


def state_dir():
    explicit = os.environ.get("WINTHOS_STATE_DIR")
    if explicit and explicit.strip():
        cand = pathlib.Path(explicit.strip())
        if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
            raise ValueError("invalid state directory")
        if _is_shared_state_dir(cand) or _has_writable_ancestor(_existing_target_or_ancestor(cand)):
            raise ValueError("untrusted writable state directory")
        return cand
    env_key = HOST_PLUGIN_DATA_ENV.get(HOST)
    if env_key:
        plugin_data = os.environ.get(env_key)
        if plugin_data and plugin_data.strip():
            cand = pathlib.Path(plugin_data.strip())
            if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
                raise ValueError("invalid state directory")
            if _is_shared_state_dir(cand) or _has_writable_ancestor(_existing_target_or_ancestor(cand)):
                raise ValueError("untrusted writable state directory")
            return cand
    return _home_state_dir()


def _home_state_dir():
    """The state folder in the home folder. Every host uses it that has no folder of its own for plugin data."""
    home = _trusted_home()
    if home is None:
        raise ValueError("untrusted HOME for state directory")
    cand = home / ".agents" / "winthos" / "state" / "hooks"
    if not _is_clean_nonroot_abs(cand) or _has_symlink_ancestor(cand):
        raise ValueError("state directory cannot traverse a symlink")
    if _is_shared_state_dir(cand) or _has_writable_ancestor(_existing_target_or_ancestor(cand)):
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


def _is_home_session():
    # Compare the actual session directory, never a Git ancestor of a project.
    home = _trusted_home()
    if WORKSPACE is None or home is None or _has_writable_ancestor(WORKSPACE):
        return False
    try:
        return WORKSPACE.samefile(home)
    except OSError:
        return False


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
    if _is_home_session():
        # Use one session key even when successive events spell HOME differently.
        WORKSPACE = pathlib.Path.home().resolve(strict=True)
    _prune_temporary_snapshots()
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
        if resolved_base == WORKSPACE or (WORKSPACE in resolved_base.parents and not _is_home_session()):
            raise ValueError("runtime state must be outside the workspace")
        previous_mode = private_directory(base)
        runtime_candidate = base / digest([HOST, str(WORKSPACE), session])
        private_directory(runtime_candidate)
        RUNTIME = runtime_candidate
        if previous_mode & 0o077:
            marker("snapshot_sweep_base_restricted", previous_mode=f"{previous_mode:04o}")
        _prune_stale_snapshots(base, active=runtime_candidate.name)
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
        "reason": "Winthos trusted runtime state is unavailable, so this write cannot be scanned and receipted. "
                  "Check the workspace and private state location. Review the edited files directly before continuing.",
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
    if WORKSPACE not in path.parents and _is_home_session():
        # A case-insensitive volume can preserve the spelling in an absolute edit.
        depth = len(WORKSPACE.parts)
        if len(path.parts) > depth and pathlib.Path(*path.parts[:depth]).samefile(WORKSPACE):
            path = WORKSPACE.joinpath(*path.parts[depth:])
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
    if not stat.S_ISREG(st.st_mode) or _unsafe_write_bits(st, resolved) or not os.access(resolved, os.X_OK, follow_symlinks=False):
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
        # Home sessions can use a scanner under HOME only with a verified pin.
        # Do not turn an untrusted or unavailable home identity into permission
        # to use PATH, even when explicit state and tool directories were supplied.
        if WORKSPACE is not None:
            try:
                if WORKSPACE.samefile(pathlib.Path.home()):
                    return None
            except (OSError, RuntimeError, ValueError):
                return None
        return _safe_path_executable(tool)
    if manifest.is_symlink():
        return None
    try:
        if _unsafe_write_bits(manifest.lstat(), manifest) or _has_writable_ancestor(manifest):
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
            or _unsafe_write_bits(binary.stat(), binary)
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
            and not _is_home_session()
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


SNAPSHOT_MAX_AGE_SECONDS = 6 * 60 * 60
SNAPSHOT_SWEEP_STAMP = ".snapshot-sweep"
SNAPSHOT_SWEEP_INTERVAL_SECONDS = 600
SNAPSHOT_SWEEP_BATCH = 512


def _private_snapshot_entry(info, device):
    return info.st_dev == device and info.st_uid == os.geteuid() and not (info.st_mode & 0o077)


def _remove_snapshot_dir(parent, name, device, cutoff):
    """Only descend through the two directory levels the snapshot writer creates."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(name, flags, dir_fd=parent)
    try:
        info = os.fstat(fd)
        if not _private_snapshot_entry(info, device):
            return
        if cutoff is not None:
            if info.st_mtime >= cutoff:
                return
            with os.scandir(fd) as units:
                for unit in units:
                    if not re.fullmatch(r"[0-9]{6}", unit.name):
                        return
                    _remove_snapshot_dir(fd, unit.name, device, None)
        else:
            # Each numbered directory contains at most one private regular copy.
            names = os.listdir(fd)
            if len(names) > 1:
                return
            if names:
                leaf = os.stat(names[0], dir_fd=fd, follow_symlinks=False)
                if (not stat.S_ISREG(leaf.st_mode) or leaf.st_nlink != 1
                        or not _private_snapshot_entry(leaf, device)):
                    return
                os.unlink(names[0], dir_fd=fd)
        current = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if os.path.samestat(info, current):
            os.rmdir(name, dir_fd=parent)
    finally:
        os.close(fd)


def _prune_runtime_snapshots(fd, device, cutoff):
    with os.scandir(fd) as entries:
        for entry in entries:
            if re.fullmatch(r"scan-snapshot-[0-9a-f]{16}", entry.name):
                with contextlib.suppress(OSError):
                    _remove_snapshot_dir(fd, entry.name, device, cutoff)


def _prune_temporary_snapshots():
    """A fallback mkdtemp wrapper can outlive a failed state directory."""
    candidates = []
    for raw in (
        tempfile.tempdir,
        os.environ.get("TMPDIR"),
        os.environ.get("TEMP"),
        os.environ.get("TMP"),
    ):
        if raw:
            candidates.append(raw)
    if os.name != "nt":
        candidates.extend(("/tmp", "/var/tmp", "/usr/tmp"))
    seen = set()
    for raw in candidates:
        try:
            base = pathlib.Path(os.fsdecode(raw))
            if _is_platform_convenience_symlink(base):
                base = pathlib.Path("/private" + str(base))
            if not _is_clean_nonroot_abs(base):
                continue
            key = os.fspath(base)
            if key in seen:
                continue
            seen.add(key)
            if (
                _has_symlink_ancestor(base)
                or _has_writable_ancestor(base)
                or not base.is_dir()
                or any(
                    base.resolve().is_relative_to(root.resolve())
                    for root in (WORKSPACE, ROOT)
                    if root is not None
                )
            ):
                continue
            _prune_stale_snapshots(base, temporary=True)
        except (OSError, ValueError, RuntimeError):
            continue


def _sweep_session_batch(parent, device, visit):
    """Throttle full passes and resume large ones without blocking other writers."""
    flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        fd = os.open(SNAPSHOT_SWEEP_STAMP, flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=parent)
        created = True
    except FileExistsError:
        previous = os.stat(SNAPSHOT_SWEEP_STAMP, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(previous.st_mode):
            return
        fd = os.open(SNAPSHOT_SWEEP_STAMP, flags, dir_fd=parent)
        created = False
    with os.fdopen(fd, "r+b", buffering=0) as stamp:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or not _private_snapshot_entry(info, device)
                or not os.path.samestat(info, os.stat(
                    SNAPSHOT_SWEEP_STAMP, dir_fd=parent, follow_symlinks=False))):
            return
        cursor = stamp.read(65)
        recovered_corrupt = False
        if cursor and not re.fullmatch(rb"[0-9a-f]{64}", cursor):
            stamp.seek(0)
            stamp.truncate(0)
            os.fsync(fd)
            cursor = b""
            recovered_corrupt = True
        interval = 10 if cursor else SNAPSHOT_SWEEP_INTERVAL_SECONDS
        if not created and not recovered_corrupt and 0 <= time.time() - info.st_mtime < interval:
            return

        # A digest order survives changes in filesystem enumeration between
        # invocations. Only open a bounded batch, even on the first write.
        after = cursor.decode("ascii")
        with os.scandir(parent) as entries:
            names = sorted(
                entry.name
                for entry in entries
                if entry.name > after and re.fullmatch(r"[0-9a-f]{64}", entry.name)
            )
        deadline = time.monotonic() + 0.15
        resume = b""
        for index, name in enumerate(names, 1):
            visit(name)
            if index < len(names) and (index >= SNAPSHOT_SWEEP_BATCH or time.monotonic() >= deadline):
                resume = name.encode("ascii")
                break
        stamp.seek(0)
        stamp.write(resume)
        stamp.truncate()
        os.fsync(fd)
        os.utime(fd)


def _prune_stale_snapshots(base, *, temporary=False, active=None):
    """Sweep interrupted sessions, keeping every discovered path relative to a pinned fd."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        parent = _open_directory_nofollow(base)
        try:
            info = os.fstat(parent)
            # A system temp parent may be shared and sticky. The wrapper
            # itself must always be private, owned, stale and on this device.
            if not _private_snapshot_entry(info, info.st_dev) and not (
                    temporary and info.st_mode & stat.S_ISVTX and info.st_uid in (0, os.geteuid())):
                if not temporary:
                    marker("snapshot_sweep_skipped", reason="nonprivate_state_base")
                return
            cutoff = time.time() - SNAPSHOT_MAX_AGE_SECONDS

            def visit(name):
                with contextlib.suppress(OSError):
                    fd = os.open(name, flags, dir_fd=parent)
                    try:
                        child = os.fstat(fd)
                        if not _private_snapshot_entry(child, info.st_dev):
                            return
                        if temporary and child.st_mtime >= cutoff:
                            return
                        _prune_runtime_snapshots(fd, info.st_dev, cutoff)
                        if (name != active and child.st_mtime < cutoff and os.path.samestat(
                                child, os.stat(name, dir_fd=parent, follow_symlinks=False))):
                            # rmdir refuses sessions with any remaining entries.
                            os.rmdir(name, dir_fd=parent)
                    finally:
                        os.close(fd)

            if temporary:
                with os.scandir(parent) as entries:
                    for entry in entries:
                        if re.fullmatch(r"winthos-hook-snapshot-[a-z0-9_]{8}", entry.name):
                            visit(entry.name)
            else:
                _sweep_session_batch(parent, info.st_dev, visit)
        finally:
            os.close(parent)
    except OSError:
        pass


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
        or _unsafe_write_bits(config.stat(), config)
        or _unsafe_write_bits(ignore.stat(), ignore)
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
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(report)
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
    why = _why_unscanned() if status == "ERROR" else ""
    with locked_state() as state:
        if status == "FINDINGS":
            state["l1_findings"] = int(state.get("l1_findings", 0) or 0) + 1
        else:
            state["l1_errors"] = int(state.get("l1_errors", 0) or 0) + 1
            state.setdefault("unscanned_why", why)


def _why_unscanned():
    """The reason at the moment of the failure: at the end of the answer gitleaks may be there or gone."""
    try:
        if resolve_tool("gitleaks") is not None:
            return "the check could not run or took too long."
        if _is_home_session():  # see resolve_tool
            return ("this chat works in your home folder, where Winthos starts gitleaks only when its checksum is recorded. "
                    "Open the chat in the folder of your project.")
        return "the free program gitleaks was not found. The README of Winthos says how to install it."
    except Exception:
        return "the check could not run."


def unscanned_message():
    """One sentence for the user in each chat when the check for secrets could not run. Without it a missing scanner looks like a
    clean result. Only Claude Code and Codex are known to show it. A failure here changes nothing for the app."""
    if HOST not in ("claude", "codex") or EVENT != "stop" or not HAS_SESSION or RUNTIME is None:
        return {}
    try:
        with locked_state() as state:
            missed = int(state.get("l1_errors", 0) or 0)
            if not missed or state.get("unscanned_told"):
                return {}
            state["unscanned_told"] = True
            why = state.get("unscanned_why") or "the check could not run."
    except Exception as exc:
        print("Winthos state ERROR: " + type(exc).__name__, file=sys.stderr)
        return {}
    return {"systemMessage": f"Winthos: {missed} change{'s' if missed > 1 else ''} in this chat could not be checked for secrets, because {why}"}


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
            or _unsafe_write_bits(scanner.stat(), scanner)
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


FLAGLESS_TURN_GAP_SECONDS = 120


def _review_every_change():
    """True when the user wants a review after every changed file, and not only after a finding."""
    return os.environ.get("WINTHOS_REVIEW_EVERY_CHANGE", "").strip() == "1"


def reserve_review(l2_findings=False, stop_active=None, turn_id=None):
    if not HAS_SESSION or RUNTIME is None:
        return None
    suppressed_fields = None
    requested_out = None
    with locked_state() as state:
        now = time.time()
        if not stop_active:
            reviewed = state.pop("continuation_reviewed", False)
            # Prefer a turn identifier when supplied. Conversation-only hosts
            # have no exact boundary, so renew the cap after a quiet interval.
            new_turn = stop_active is False or reviewed
            if stop_active is None:
                if isinstance(turn_id, str) and turn_id:
                    key = digest(["turn", turn_id])
                    new_turn |= state.get("review_turn") != key
                    state["review_turn"] = key
                else:
                    last = state.get("requested_at")
                    new_turn |= (not isinstance(last, (int, float))
                                 or not 0 <= now - last < FLAGLESS_TURN_GAP_SECONDS)
            if new_turn:
                state["continuations"] = 0
        paths = state.get("paths", [])
        cov_gap = int(state.get("coverage_incomplete", 0) or 0)
        l1_errors = int(state.get("l1_errors", 0) or 0)
        if not paths and not cov_gap and not l1_errors and not l2_findings:
            return None
        found = int(state.get("l1_findings", 0) or 0)
        if not l2_findings and found <= int(state.get("l1_findings_asked", 0) or 0) and not _review_every_change():
            # No new finding: the answer may end. What could not be checked goes to the error output and into the record.
            return {"quiet": True, "coverage_incomplete": cov_gap, "l1_errors": l1_errors}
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
        # Antigravity explicitly marks the first Stop of a new user turn.
        # Deduplicate within that chain, even if the last turn saw the same files.
        fresh_turn = HOST == "antigravity" and stop_active is False
        unchanged = not fresh_turn and state.get("requested_snapshot") == snapshot
        capped = stop_active is None and state.get("continuations", 0) >= 3
        chained = stop_active and state.get("continuation_reviewed")
        if unchanged or capped or chained:
            suppressed_reason = ("continuation_cap" if capped else
                                 "unchanged_snapshot" if unchanged else "continuation_reviewed")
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
            state["requested_at"] = now
            state["l1_findings_asked"] = found
            if stop_active:
                state["continuation_reviewed"] = True
            else:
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


START_TEXT_MAX_BYTES = 1750
START_TEXT_OFF_FILE = "start-text.off"
# These hosts take the text as hookSpecificOutput. Antigravity has a shape of its own.
START_TEXT_HOSTS = ("claude", "qoder", "zcode", "mcode", "muse")


def _start_text_is_off():
    """True when the user switched the start text off, by variable or by file. Only looks, never creates.

    The file counts in the state folder of this host and in the one in the home folder, so one
    file there is enough for all hosts. A folder that is missing or not safe is no switch.
    """
    if os.environ.get("WINTHOS_START_TEXT", "").strip().lower() in ("off", "0", "false", "no"):
        return True
    folders = [state_dir]
    if not os.environ.get("WINTHOS_STATE_DIR", "").strip():
        folders.append(_home_state_dir)
    for folder in folders:
        try:
            if os.path.lexists(folder() / START_TEXT_OFF_FILE):
                return True
        except (OSError, RuntimeError, ValueError):
            continue
    return False


def start_answer(payload):
    """The answer to a session start: the start text in the shape of the host, or {} for no text.

    Reads config/START.md beside this program and nothing else of the release. It needs no
    session, no workspace and no state folder, and it writes nothing.
    """
    if payload.get("source") in ("resume", "fork"):
        return {}  # That conversation already holds the text.
    root_conversation = payload.get("rootConversationId")
    if payload.get("agent_id") or (
            root_conversation and root_conversation != payload.get("conversationId")):
        return {}  # A helper of another agent. The agent that leads the work has the text.
    if _start_text_is_off():
        return {}
    release = pathlib.Path(os.path.realpath(__file__)).parent.parent
    try:
        text = _read_regular_nofollow_text(release / "config" / "START.md", START_TEXT_MAX_BYTES).strip()
    except (OSError, ValueError):
        return {}
    if text and HOST == "antigravity":
        return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}
    if text and HOST in START_TEXT_HOSTS:
        return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
    return {}


def emit(obj):
    sys.stdout.write(json.dumps(obj) + "\n")


def main():
    global RUNTIME, HAS_SESSION, STATE_ERROR
    os.umask(0o077)
    STATE_ERROR = False
    payload = read_payload()
    if EVENT == "start":
        emit(start_answer(payload))
        return 0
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
            return _emit_state_error_and_exit()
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
        # Another hook may have requested this continuation. Our own snapshot and
        # cap guard reviews. Only an unrecordable error needs the host loop guard.
        stop_active = bool(payload["stop_hook_active"]) if "stop_hook_active" in payload else None
        if HOST == "antigravity" and isinstance(payload.get("continuationActive"), bool):
            stop_active = payload["continuationActive"]
        if supported and RUNTIME is not None:
            try:
                review = reserve_review(
                    l2_findings=l2_status == "FINDINGS",
                    stop_active=stop_active,
                    turn_id=payload.get("turnId") or payload.get("turn_id"),
                )
            except Exception as exc:
                state_error = True
                print("Winthos state ERROR: " + type(exc).__name__, file=sys.stderr)
                if HOST == "claude" and not stop_active:
                    emit({"decision": "block",
                          "reason": "Winthos session state is unreadable; the secret-scan status "
                                    "cannot be confirmed. Use winthos-security-scan to review this "
                                    "task's changed files in this session before stopping."})
                    return 0
        if review and review.get("quiet"):
            gaps = [f"{review[key]} {text}" for key, text in (("coverage_incomplete", "post-write event(s) with incomplete path tracking"),
                                                              ("l1_errors", "post-write scan(s) could not run")) if review[key]]
            if gaps:
                print("Winthos: no possible secret was found, but not all was checked: " + ", ".join(gaps), file=sys.stderr)
            marker("l2_no_continuation", semantic_review="NOT_RUN", **{key: review[key] for key in ("coverage_incomplete", "l1_errors") if review[key]})
            emit(unscanned_message())
        elif review and review.get("suppressed"):
            emit(unscanned_message())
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
                  "Do not initialize a repository or claim that a semantic review already ran.",
                  **unscanned_message()})
        else:
            if supported and state_error:
                if RUNTIME is not None:
                    marker("l2_not_covered", semantic_review="NOT_COVERED")
                else:
                    print("Winthos L2: NOT_COVERED; runtime state unavailable", file=sys.stderr)
                    if HOST == "claude" and not stop_active:
                        emit({"decision": "block",
                              "reason": "Winthos session state is unavailable; the secret-scan "
                                        "status cannot be confirmed. Use winthos-security-scan "
                                        "to review this task's changed files in this session "
                                        "before stopping."})
                        return 0
            else:
                marker("l2_no_continuation", semantic_review="NOT_RUN")
            emit(unscanned_message())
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


def _trusted_python_311_candidate(raw):
    if not raw:
        return None
    text = os.fspath(raw).strip()
    if not text or not os.path.isabs(text):
        return None
    parts = [seg for seg in text.replace("\\", "/").split("/") if seg]
    if any(seg in (".", "..") for seg in parts):
        return None
    euid = os.geteuid()

    def _safe_dir_chain(dir_path):
        cur = os.path.abspath(dir_path)
        while True:
            try:
                st = os.stat(cur)
            except OSError:
                return False
            if not stat.S_ISDIR(st.st_mode) or st.st_uid not in (0, euid):
                return False
            if _unsafe_write_bits(st, cur) and not (
                sys.platform == "darwin"
                and cur == "/Applications"
                and st.st_uid == 0
                and st.st_gid == 80
                and not st.st_mode & 0o002
            ):
                return False
            parent = os.path.dirname(cur)
            if parent == cur:
                return True
            cur = parent

    if not _safe_dir_chain(os.path.dirname(text)):
        return None
    try:
        cand_lst = os.lstat(text)
    except OSError:
        return None
    # Linux gives every symlink mode 0777 and ignores it. The checked folder protects the link.
    linux_link = sys.platform.startswith("linux") and stat.S_ISLNK(cand_lst.st_mode)
    if cand_lst.st_uid not in (0, euid) or (not linux_link and _unsafe_write_bits(cand_lst, text)):
        return None
    real = os.path.realpath(text)
    if not _safe_dir_chain(os.path.dirname(real)):
        return None
    try:
        real_st = os.stat(real)
    except OSError:
        return None
    if (
        not stat.S_ISREG(real_st.st_mode)
        or real_st.st_uid not in (0, euid)
        or _unsafe_write_bits(real_st, real)
        or not os.access(real, os.X_OK)
    ):
        return None
    try:
        probe = subprocess.run(
            [text, "-I", "-B", "-S", "-c", "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return text if probe.returncode == 0 else None


def _ensure_python_311():
    if sys.version_info >= (3, 11):
        return
    if os.environ.get("_WINTHOS_PY_REEXEC") == "1":
        print(
            f"Winthos hook ERROR: Python >= 3.11 required (running {sys.version.split()[0]})",
            file=sys.stderr,
        )
        raise SystemExit(2)
    override = os.environ.get("WINTHOS_PYTHON", "").strip()
    if override:
        chosen = _trusted_python_311_candidate(override)
        if not chosen:
            print(
                f"Winthos hook ERROR: untrusted or unsupported WINTHOS_PYTHON (< 3.11): {override}",
                file=sys.stderr,
            )
            raise SystemExit(2)
    else:
        candidates = []
        for name in ("python3", "python3.15", "python3.14", "python3.13", "python3.12", "python3.11"):
            found = shutil.which(name)
            if found:
                candidates.append(found)
        for prefix in ("/opt/homebrew/bin", "/usr/local/bin"):
            for name in ("python3", "python3.15", "python3.14", "python3.13", "python3.12", "python3.11"):
                candidates.append(os.path.join(prefix, name))
        home_raw = os.environ.get("HOME", "").strip()
        if home_raw and os.path.isabs(home_raw):
            for name in ("python3", "python3.15", "python3.14", "python3.13", "python3.12", "python3.11"):
                candidates.append(os.path.join(home_raw, ".homebrew", "Homebrew", "bin", name))
        chosen = None
        seen = set()
        for raw in candidates:
            if raw in seen:
                continue
            seen.add(raw)
            chosen = _trusted_python_311_candidate(raw)
            if chosen:
                break
    if not chosen:
        print(
            f"Winthos hook ERROR: Python >= 3.11 not found (current {sys.version.split()[0]}; set WINTHOS_PYTHON)",
            file=sys.stderr,
        )
        raise SystemExit(2)
    os.environ["_WINTHOS_PY_REEXEC"] = "1"
    os.execv(chosen, [chosen, "-I", "-B", os.path.abspath(__file__), *sys.argv[1:]])


# ---- Windows. All that differs there is swapped here, in one place. macOS and Linux never run this part.

if os.name == "nt":
    import _thread
    import importlib.util
    import threading

    # -I hides the folder of this program from import, so the shared file is loaded by its full path.
    _spec = importlib.util.spec_from_file_location(
        "winthos_windows", os.path.join(os.path.dirname(os.path.abspath(__file__)), "winthos_windows.py"))
    _windows = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_windows)

    # From here on "os" and "fcntl" in this file are the twins: folder handles, owner and mode, and flock.
    os, fcntl = _windows.posix, _windows.fcntl
    os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"  # No program from the folder of the project.
    LONG_PATHS = _windows.allow_long_paths()
    ROOT = pathlib.Path(_windows.exact(__file__)).parent.parent
    _has_symlink_ancestor = _windows.link_on_the_way
    _has_writable_ancestor = _windows.others_can_write

    def _unsafe_write_bits(st, where):
        return _windows.unsafe(where)

    def _swap(name):
        """@_swap("f") puts the function in the place of f and gives it the old f as first argument."""
        def put(function):
            old = globals()[name]
            globals()[name] = lambda *given, **named: function(old, *given, **named)
            return function
        return put

    @_swap("_trusted_home")
    def _windows_home(old):
        home = old()
        return home and pathlib.Path(_windows.exact(home))

    def _windows_state(old):
        """Our own folder below the profile, in its true spelling, and nobody else can write there."""
        folder = pathlib.Path(_windows.exact(old()))
        if not _windows.in_home(folder):
            raise ValueError("state directory must be below the profile of the user")
        return folder

    _swap("_home_state_dir")(_windows_state)

    @_swap("state_dir")
    def _windows_state_dir(old):
        """CLAUDE_CONFIG_DIR may put the folder of the app on another drive. That is no fault, and then ours in the home folder is taken."""
        named = os.environ.get(HOST_PLUGIN_DATA_ENV.get(HOST, "-"), "").strip()
        if named and not os.environ.get("WINTHOS_STATE_DIR", "").strip() and not _windows.in_home(named):
            return _home_state_dir()
        return _windows_state(old)

    with contextlib.suppress(OSError):
        os.chdir(_windows.plain(os.getcwd()))

    @_swap("configure")
    def _windows_configure(old, payload):
        """One spelling of the working folder, else each full path would be outside of it."""
        cwd = payload.get("cwd")
        return old({**payload, "cwd": _windows.plain(cwd.strip())} if isinstance(cwd, str) else payload)

    @_swap("private_directory")
    def _windows_private_directory(old, path):
        mode = old(path)
        if _windows.unsafe(path):
            raise ValueError("untrusted writable state directory")
        return mode

    @_swap("resolve_workspace_file")
    def _windows_workspace_file(old, value):
        """/C:/x of a file URL and of an editor, and /c/x of Git Bash, are C:/x. What Windows would read in another way
        is refused and then counted as not scanned: a hidden stream (a.txt:b), a wildcard, another computer, and a dot or a
        space at the end of a name. Programs made with Node can write such a file, and here it would look like a deleted one."""
        text = re.sub(r"\A/([A-Za-z]):?(?=[\\/])", r"\1:", _windows.plain(_decode_file_uri(value)))
        drive, rest = os.path.splitdrive(text)
        if re.search(r'[<>:"|?*\x00-\x1f]', rest) or any(
                part not in ("", ".", "..") and part[-1] in ". " for part in re.split(r"[\\/]", rest)):
            raise ValueError("not the name of a file on Windows")
        if drive[:1] in ("\\", "/") and os.path.normcase(drive) != os.path.normcase(WORKSPACE.drive):
            raise ValueError("path outside workspace")
        if not LONG_PATHS and len(os.path.join(WORKSPACE, text)) > 259:
            raise ValueError("path too long for this Windows")
        return old(text)

    @_swap("resolve_tool")
    def _windows_tool(old, tool):
        found = old(tool)
        return found if found and found.lower().endswith(".exe") else None  # A .cmd would run in a shell.

    _scanners = []

    def run_scanner(command, timeout, *, cwd=None, env=None, diagnostics=False):
        if command[0] == sys.executable:
            command = [command[0], "-X", "utf8", *command[1:]]
        _windows.children_end_with_me()
        out = 2 if diagnostics else subprocess.DEVNULL
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=out, cwd=cwd, env=env,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        _scanners.append(proc)
        try:
            return proc.wait(timeout=timeout)
        except BaseException:
            _windows.stop_tree(proc)
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=0.5)
            raise
        finally:
            _scanners.remove(proc)

    @_swap("_snapshot_workspace_files")
    def _windows_snapshot(old, *given, **named):
        """> of PowerShell 5.1 writes UTF-16, >> puts it behind other text, and gitleaks finds nothing in it. So the empty bytes
        between the letters are taken out, only in the private copy. A program or a picture keeps its first bytes, so it stays one.
        The second + of each pair keeps the search from remembering every letter: 8 MB of such text would need 500 MB."""
        copies, folder, errors = old(*given, **named)
        for copy in copies if folder is not None else ():
            try:
                with open(copy, "r+b") as file:
                    data = file.read()
                    text = b"\0" in data and re.sub(rb"(?:[^\0]\0{1,3}+){8,}+", lambda run: run[0].replace(b"\0", b""), data)
                    if text and text != data:
                        file.seek(0)
                        file.write(text)
                        file.truncate()
            except OSError as exc:
                errors.append(type(exc).__name__)
        return copies, folder, errors

    @_swap("_cleanup_snapshot")
    def _windows_cleanup_snapshot(old, folder):
        """A virus scanner may still read a copy. Then it cannot be deleted in this moment."""
        for pause in (.02, .05, .1, .2, .4, 0):
            old(folder)
            if folder is None or not os.path.lexists(folder):
                return
            time.sleep(pause)

    class _Clock:
        """SIGALRM for the deadline of MiniMax Code, which waits 9 seconds in all. A thread stops the scanner and raises _HookDeadline
        in the main thread, so everything is put away as on the other systems. If that thread hangs, the answer comes from here."""
        SIGALRM, ITIMER_REAL = signal.SIGINT, 0
        signal = staticmethod(signal.signal)

        def __init__(self):
            self.ended = threading.Event()

        def setitimer(self, _which, seconds, _again=0):
            if seconds:
                threading.Thread(target=self._run, args=(seconds,), daemon=True).start()
            else:
                self.ended.set()

        @staticmethod
        def _spent():
            """Seconds since bin/winthos-hook.cmd began. It leaves its clock in _WH_TIME (14:07:33.12, the signs between differ by country)."""
            began = re.findall(r"\d+", os.environ.get("_WH_TIME", ""))
            if len(began) != 4:
                return 0
            _, minute, second, part = map(int, began)
            spent = (time.time() - 60 * minute - second - part / 100) % 900  # A quarter of an hour is the same in every time zone.
            return spent if spent < 60 else 0  # Else somebody has set the clock.

        def _run(self, seconds):
            left = seconds - self._spent()
            if left > .2:  # Else no time is left for the work, and nothing has begun yet that has to be put away.
                if self.ended.wait(left):
                    return
                _thread.interrupt_main(self.SIGALRM)
                for proc in list(_scanners):
                    with contextlib.suppress(OSError):
                        proc.kill()  # The main thread waits for it and wakes up. What it started ends with this program.
                if self.ended.wait(.4):
                    return
            for fd, text in (1, b"{}\n"), (2, b"Winthos hook ERROR: complete mcode deadline exceeded; COVERAGE_INCOMPLETE\n"):
                with contextlib.suppress(OSError):  # Nobody may read there any more, and the program has to end.
                    os.write(fd, text)
            os._exit(0)

    if HOST == "mcode":
        signal = _Clock()

    def _ensure_python_311():
        """bin/winthos-hook.cmd has looked for a Python that fits. A second search here would only hide its answer."""
        if sys.version_info < (3, 11):
            print(f"Winthos hook ERROR: Python >= 3.11 required (running {sys.version.split()[0]})", file=sys.stderr)
            raise SystemExit(2)


if __name__ == "__main__":
    if EVENT != "start":  # The start text needs nothing newer, and a session start should not wait for a search.
        _ensure_python_311()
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