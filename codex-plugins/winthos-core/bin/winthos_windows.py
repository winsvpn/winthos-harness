"""What the hook, the gate and the scanner need on Windows in the place of owner, mode, flock, folder handles and process groups.

Loaded only when os.name is "nt", by its full path. The reading of the access list is a plain function, so every system can test it.
`posix` and `fcntl` stand for the modules os and fcntl there: a program that was written for folder handles keeps its text.
"""
import errno
import functools
import os
import re
import stat
import time

_RIGHTS = {"GA": 0x10000000, "GR": 0x80000000, "GW": 0x40000000, "GX": 0x20000000, "RC": 0x20000, "SD": 0x10000,
           "WD": 0x40000, "WO": 0x80000, "FA": 0x1F01FF, "FR": 0x120089, "FW": 0x120116, "FX": 0x1200A0, "CC": 0x1,
           "DC": 0x2, "LC": 0x4, "SW": 0x8, "RP": 0x10, "WP": 0x20, "DT": 0x40, "LO": 0x80, "CR": 0x100}
# SYSTEM, Administrators, the built-in Administrator, the administrators of the domain, CREATOR OWNER, OWNER RIGHTS and TrustedInstaller
_TRUSTED = {"SY", "BA", "LA", "DA", "CO", "OW", "S-1-5-18", "S-1-5-32-544", "S-1-3-0", "S-1-3-4",
            "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"}
_REPLACE = 0x40 | 0x10000 | 0x40000 | 0x80000 | 0x10000000  # delete a child, delete, change the list, the owner, everything
_WRITE = _REPLACE | 0x2 | 0x4 | 0x10 | 0x100 | 0x40000000  # also write, append, make a file in the folder, attributes (a link is one)


def others_can_change(sddl, me, above=False):
    """True when this access list lets an account other than `me` or the system change the object.

    above: the object is only a folder on the way. There a new entry of somebody else harms nothing, and every
    signed-in user may make a folder in C:\\ on a standard Windows. "drive": it is the root of a drive. On a new drive
    every signed-in user has the right to delete it, but Windows never does that. What cannot be read counts as unsafe.
    """
    harm = _WRITE if not above else _REPLACE & ~0x10000 if above == "drive" else _REPLACE
    m = re.fullmatch(r"O:(?P<owner>[A-Z]{2}|S-[\d-]+)(?:G:(?:[A-Z]{2}|S-[\d-]+))?D:(?P<flags>[A-Z]*)(?P<aces>(?:\([^()]*\))*)(?:S:.*)?", sddl)
    if not m or m["owner"] not in _TRUSTED | {me}:
        return True
    for ace in re.findall(r"\(([^()]*)\)", m["aces"]):
        fields = ace.split(";")
        if len(fields) < 6:
            return True
        kind, flags, rights, sid = fields[0], fields[1], fields[2], fields[5]
        if kind == "D" or sid in _TRUSTED | {me} or above and "IO" in re.findall("..", flags):
            continue  # IO is only for what is made inside. In our own folder that is our files, so it counts there.
        if kind != "A":
            return True
        if re.fullmatch(r"0x[0-9A-Fa-f]+", rights):
            mask = int(rights, 16)
        else:
            names = re.findall("..", rights)
            if "".join(names) != rights or any(n not in _RIGHTS for n in names):
                return True
            mask = 0
            for n in names:
                mask |= _RIGHTS[n]
        if mask & harm:
            return True
    return False


@functools.lru_cache(maxsize=None)
def _api():
    """The functions of Windows that Python has no name for, each with the types of its arguments."""
    import ctypes
    import msvcrt
    from ctypes import wintypes as w

    class Api:
        c, handle_of, fd_of = ctypes, staticmethod(msvcrt.get_osfhandle), staticmethod(msvcrt.open_osfhandle)
        adv, ker = ctypes.WinDLL("advapi32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)

        class Overlapped(ctypes.Structure):
            _fields_ = [("Internal", ctypes.c_size_t), ("InternalHigh", ctypes.c_size_t), ("Offset", w.DWORD),
                        ("OffsetHigh", w.DWORD), ("hEvent", w.HANDLE)]

        class SecurityAttributes(ctypes.Structure):
            _fields_ = [("nLength", w.DWORD), ("lpSecurityDescriptor", ctypes.c_void_p), ("bInheritHandle", w.BOOL)]

        class JobLimits(ctypes.Structure):  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
            _fields_ = [("times", ctypes.c_int64 * 2), ("LimitFlags", w.DWORD), ("sizes", ctypes.c_size_t * 2), ("active", w.DWORD),
                        ("affinity", ctypes.c_size_t), ("classes", w.DWORD * 2), ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]

        @staticmethod
        def fault():
            return ctypes.WinError(ctypes.get_last_error())

    p, pp = ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)
    for library, name, result, arguments in (
        (Api.adv, "GetSecurityInfo", w.DWORD, [w.HANDLE, ctypes.c_int, w.DWORD, p, p, p, p, pp]),
        (Api.adv, "ConvertSecurityDescriptorToStringSecurityDescriptorW", w.BOOL, [p, w.DWORD, w.DWORD, pp, p]),
        (Api.adv, "ConvertStringSecurityDescriptorToSecurityDescriptorW", w.BOOL, [w.LPCWSTR, w.DWORD, pp, p]),
        (Api.adv, "ConvertSidToStringSidW", w.BOOL, [p, pp]),
        (Api.adv, "OpenProcessToken", w.BOOL, [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]),
        (Api.adv, "GetTokenInformation", w.BOOL, [w.HANDLE, ctypes.c_int, p, w.DWORD, ctypes.POINTER(w.DWORD)]),
        (Api.ker, "CreateFileW", w.HANDLE, [w.LPCWSTR, w.DWORD, w.DWORD, p, w.DWORD, w.DWORD, w.HANDLE]),
        (Api.ker, "CreateDirectoryW", w.BOOL, [w.LPCWSTR, p]),
        (Api.ker, "GetFinalPathNameByHandleW", w.DWORD, [w.HANDLE, w.LPWSTR, w.DWORD, w.DWORD]),
        (Api.ker, "GetLongPathNameW", w.DWORD, [w.LPCWSTR, w.LPWSTR, w.DWORD]),
        (Api.ker, "GetSystemDirectoryW", w.UINT, [w.LPWSTR, w.UINT]),
        (Api.ker, "LockFileEx", w.BOOL, [w.HANDLE, w.DWORD, w.DWORD, w.DWORD, w.DWORD, p]),
        (Api.ker, "UnlockFileEx", w.BOOL, [w.HANDLE, w.DWORD, w.DWORD, w.DWORD, p]),
        (Api.ker, "CreateJobObjectW", w.HANDLE, [p, w.LPCWSTR]),
        (Api.ker, "SetInformationJobObject", w.BOOL, [w.HANDLE, ctypes.c_int, p, w.DWORD]),
        (Api.ker, "AssignProcessToJobObject", w.BOOL, [w.HANDLE, w.HANDLE]),
        (Api.ker, "GetCurrentProcess", w.HANDLE, []),
        (Api.ker, "LocalFree", p, [p]),
        (Api.ker, "CloseHandle", w.BOOL, [w.HANDLE]),
    ):
        function = getattr(library, name)
        function.restype, function.argtypes = result, arguments
    return Api


def _take(pointer):
    a = _api()
    try:
        return a.c.wstring_at(pointer)
    finally:
        a.ker.LocalFree(pointer)


@functools.lru_cache(maxsize=None)
def my_sid():
    a = _api()
    token, size, text = a.c.c_void_p(), a.c.c_ulong(), a.c.c_void_p()
    if not a.adv.OpenProcessToken(a.ker.GetCurrentProcess(), 0x8, a.c.byref(token)):
        raise a.fault()
    try:
        a.adv.GetTokenInformation(token, 1, None, 0, a.c.byref(size))
        room = a.c.create_string_buffer(size.value)
        if not a.adv.GetTokenInformation(token, 1, room, size, a.c.byref(size)):
            raise a.fault()
        if not a.adv.ConvertSidToStringSidW(a.c.cast(room, a.c.POINTER(a.c.c_void_p))[0], a.c.byref(text)):
            raise a.fault()
    finally:
        a.ker.CloseHandle(token)
    return _take(text)


def _wide(path):
    path = os.path.abspath(os.fspath(path))
    return "\\\\?\\" + path if len(path) > 247 and path[1:2] == ":" else path


def _handle(path, rights):
    """Opens a file or a folder, and of a link the link itself. It stands in nobody's way."""
    a = _api()
    handle = a.ker.CreateFileW(_wide(path), rights, 0x7, None, 3, 0x02200000, None)
    if handle in (None, a.c.c_void_p(-1).value):
        raise a.fault()
    return handle


def sddl_of(where):
    """Owner and access list of a path or of an open file."""
    a = _api()
    handle = a.handle_of(where) if isinstance(where, int) else _handle(where, 0x20000)
    try:
        descriptor, text = a.c.c_void_p(), a.c.c_void_p()
        code = a.adv.GetSecurityInfo(handle, 1, 0x1 | 0x4, None, None, None, None, a.c.byref(descriptor))
        if code:
            raise a.c.WinError(code)
        try:
            if not a.adv.ConvertSecurityDescriptorToStringSecurityDescriptorW(descriptor, 1, 0x1 | 0x4, a.c.byref(text), None):
                raise a.fault()
            return _take(text)
        finally:
            a.ker.LocalFree(descriptor)
    finally:
        if not isinstance(where, int):
            a.ker.CloseHandle(handle)


def unsafe(path, above=False):
    """True when another normal account can change this path or open file, or when that cannot be read."""
    try:
        if above and re.fullmatch(r"[A-Za-z]:\\", str(path)) and _same(os.path.realpath(path, strict=True), str(path)):
            above = "drive"  # The real root, not a folder that got a letter from subst.
        return others_can_change(sddl_of(path), my_sid(), above)
    except OSError:
        return True


def lock(fd, wait=True):
    """One byte far behind the end, so that other programs can still read the file. Closing the file gives it free."""
    a = _api()
    place = a.Overlapped(Offset=0xFFFFFFFE, OffsetHigh=0x7FFFFFFF)
    if not a.ker.LockFileEx(a.handle_of(fd), 2 if wait else 3, 0, 1, 0, a.c.byref(place)):
        raise a.fault()


def unlock(fd):
    a = _api()
    place = a.Overlapped(Offset=0xFFFFFFFE, OffsetHigh=0x7FFFFFFF)
    if not a.ker.UnlockFileEx(a.handle_of(fd), 0, 1, 0, a.c.byref(place)):
        raise a.fault()


def stop_tree(process):
    """killpg for Windows: the process and all that it started."""
    import subprocess
    a = _api()
    room = a.c.create_unicode_buffer(300)
    a.ker.GetSystemDirectoryW(room, 300)
    try:
        subprocess.run([os.path.join(room.value, "taskkill.exe"), "/T", "/F", "/PID", str(process.pid)], stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5, creationflags=0x08000000)
    except (OSError, subprocess.SubprocessError):
        pass
    process.kill()


@functools.lru_cache(maxsize=None)
def children_end_with_me():
    """All that this program starts from now on ends when it ends, also after os._exit or when the app stops it. True when that holds."""
    a = _api()
    job, limits = a.ker.CreateJobObjectW(None, None), a.JobLimits(LimitFlags=0x2000)  # stop all when the last handle is closed
    return bool(job and a.ker.SetInformationJobObject(job, 9, a.c.byref(limits), a.c.sizeof(limits))
                and a.ker.AssignProcessToJobObject(job, a.ker.GetCurrentProcess()))  # The job is never closed here.


@functools.lru_cache(maxsize=None)
def allow_long_paths():
    """Paths above 259 characters for this process, also where no administrator switched them on. True when they work.

    Python asks for them itself, but Windows then still looks at a switch of the whole computer. This sets the same
    bit in the block of the own process that every Go program sets at its start.
    """
    import ctypes
    try:
        nt = ctypes.WinDLL("ntdll")
        nt.RtlAreLongPathsEnabled.restype, nt.RtlGetCurrentPeb.restype = ctypes.c_ubyte, ctypes.c_void_p
        if not nt.RtlAreLongPathsEnabled():
            ctypes.c_ubyte.from_address(nt.RtlGetCurrentPeb() + 3).value |= 0x80
        return bool(nt.RtlAreLongPathsEnabled())
    except (AttributeError, OSError, TypeError, ValueError):
        return False


def private_folder(path):
    """Makes a folder for this user, the system and the administrators.

    os.mkdir(path, 0o700) is not enough: an app that runs as administrator would make it for the group of the
    administrators, and the same user could not open it from a normal app.
    """
    a, me = _api(), my_sid()
    descriptor = a.c.c_void_p()
    text = f"O:{me}D:P(A;OICI;FA;;;{me})(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)"
    if not a.adv.ConvertStringSecurityDescriptorToSecurityDescriptorW(text, 1, a.c.byref(descriptor), None):
        raise a.fault()
    try:
        given = a.SecurityAttributes(a.c.sizeof(a.SecurityAttributes), descriptor, False)
        if not a.ker.CreateDirectoryW(_wide(path), a.c.byref(given)):
            raise a.fault()
    finally:
        a.ker.LocalFree(descriptor)


# ---- paths

def _same(one, other):
    return os.path.normcase(one) == os.path.normcase(other)


def _below(path, folder):
    path, folder = os.path.normcase(path), os.path.normcase(folder).rstrip("\\")
    return path == folder or path.startswith(folder + "\\")


def plain(path):
    r"""C:\x for \\?\C:\x, and \\server\x for \\?\UNC\server\x, as programs made with Rust write them. It stays when the short form
    would be another file for Windows (a dot or a space at the end of a name)."""
    short = re.sub(r"(?i)\A[\\/]{2}\?[\\/](?:(UNC[\\/])|(?=[A-Z]:[\\/]))", lambda m: "\\\\" if m[1] else "", path)
    return short if os.path.abspath(short) == os.path.normpath(short) else path


def long_names(path):
    """C:\\PROGRA~1\\x as C:\\Program Files\\x. It follows no link. What does not exist yet stays as it is."""
    a, rest = _api(), []
    if "~" not in path:
        return path
    room = a.c.create_unicode_buffer(32768)
    while path and not a.ker.GetLongPathNameW(path, room, 32768):
        path, last = os.path.split(path)
        if not last:
            return os.path.join(path, *reversed(rest))
        rest.append(last)
    return os.path.join(room.value, *reversed(rest))


def _homes():
    """The profile of the user as it is given, and where it really is."""
    given = long_names(os.path.abspath(os.path.expanduser("~")))
    return given, os.path.realpath(given)


def in_home(path):
    """True for a place below the profile, not for the profile itself."""
    path, home = exact(path), _homes()[1]
    return _below(path, home) and not _same(path, home)


def exact(path):
    """The full path in long names. The profile may lie behind a link (C:\\Users on another drive), and then this is the true one.
    What is below the profile is only written down here. link_on_the_way() finds a link there."""
    path = long_names(os.path.abspath(plain(os.fspath(path))))
    given, real = _homes()
    return real + path[len(given):] if _below(path, given) else path


def _way(path):
    """The path and the folders above it: up to the profile for a place in there, else up to the root of the drive."""
    path, home = exact(path), _homes()[1]
    inside = _below(path, home)
    while True:
        yield path
        above = os.path.dirname(path)
        if above == path or inside and _same(path, home):
            return
        path = above


def _is_link(path, every=True):
    """every: any entry that is not simply a file or a folder. Else only what stands for another place, so files of OneDrive are none,
    and a volume that is mounted in this folder is none. It has the tag of a junction, but for Windows it really is here."""
    try:
        st = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return False
    if not every and st.st_reparse_tag == 0xA0000003:
        return not _same(os.path.realpath(path, strict=True).rstrip("\\"), long_names(os.path.abspath(path)))
    return bool(every and st.st_file_attributes & 0x400 or st.st_reparse_tag & 0x20000000 or st.st_reparse_tag == 0x8000001B)


def link_on_the_way(path):
    """True when the path, or a folder between it and the profile, is a symbolic link, a junction or another reparse point."""
    try:
        return any(_is_link(place) for place in _way(path))
    except OSError:
        return True


def others_can_write(path):
    """True when another normal account can change this file and its folder, or this folder, or can take away a folder above it."""
    own = True
    try:
        for place in _way(path):
            folder = stat.S_ISDIR(os.stat(place).st_mode)
            if unsafe(place, above=not own):
                return True
            own = own and not folder
    except OSError:
        return True
    return False


def final_path(fd):
    """Where the open file or folder really is now: every link followed, long names, the true letters."""
    a = _api()
    room = a.c.create_unicode_buffer(32768)
    if not a.ker.GetFinalPathNameByHandleW(a.handle_of(fd), room, 32768, 0):
        raise a.fault()
    return plain(room.value)


# ---- the modules os and fcntl for a program that was written for macOS and Linux

_ME, _STRANGER = 1, 2


class _Seen:
    """A stat result with owner and mode as the other systems would say them: ours and closed, or a stranger's and open."""

    def __init__(self, st, where):
        bad = unsafe(where)
        self._st, self.st_uid = st, _STRANGER if bad else _ME
        self.st_mode = stat.S_IFMT(st.st_mode) | (0o700 if stat.S_ISDIR(st.st_mode) else 0o600) | (0o077 if bad else 0)

    def __getattr__(self, name):
        return getattr(self._st, name)


def _patient(do, *arguments):
    """A virus scanner or an indexer can hold a new file for a moment. Then Windows refuses to move or delete it."""
    for pause in (.01, .02, .05, .1, .2, .4, None):
        try:
            return do(*arguments)
        except PermissionError as exc:
            if pause is None or exc.winerror not in (5, 32, 33):
                raise
        time.sleep(pause)


class _Posix:
    """os with folder handles. A handle here is a real one. Each name is opened below the place where that folder is at this
    moment, and then Windows is asked where the opened thing is. So a link that was put in between is found and never read."""

    O_DIRECTORY, O_NOFOLLOW, O_CLOEXEC, O_NONBLOCK = 1 << 28, 1 << 29, 0, 0

    def __getattr__(self, name):
        return getattr(os, name)

    @staticmethod
    def _at(path, dir_fd):
        path = os.fspath(path)
        if dir_fd is None:
            return path
        if path in ("", ".", "..") or re.search(r"[\\/:]", path):
            raise OSError(errno.EINVAL, "not a plain name", path)
        return os.path.join(final_path(dir_fd), path)

    @functools.lru_cache(maxsize=None)
    def _root(self, anchor):
        """The root of a drive can stand for a folder or for another computer (subst, net use)."""
        fd = self._folder(anchor)
        try:
            return final_path(fd)
        finally:
            os.close(fd)

    @staticmethod
    def _folder(path):
        a = _api()
        try:
            handle = _handle(path, 0x20080)
        except PermissionError:
            handle = _handle(path, 0x80)  # A folder above ours may keep its access list to itself.
        fd = a.fd_of(handle, os.O_RDONLY | os.O_NOINHERIT)
        if not stat.S_ISDIR(os.fstat(fd).st_mode):
            os.close(fd)
            raise NotADirectoryError(errno.ENOTDIR, os.strerror(errno.ENOTDIR), path)
        return fd

    def open(self, path, flags, mode=0o777, *, dir_fd=None):
        full = self._at(path, dir_fd)
        nofollow, folder = flags & self.O_NOFOLLOW, flags & self.O_DIRECTORY
        if nofollow and _is_link(full, every=False):
            raise OSError(errno.ELOOP, os.strerror(errno.ELOOP), full)
        fd = self._folder(full) if folder else os.open(
            full, flags & ~(self.O_NOFOLLOW | self.O_DIRECTORY) | os.O_BINARY | os.O_NOINHERIT, mode)
        try:
            if nofollow:
                full = long_names(os.path.abspath(full))
                anchor = os.path.splitdrive(full)[0] + "\\"
                if not _same(final_path(fd).rstrip("\\"), os.path.join(self._root(anchor), full[len(anchor):]).rstrip("\\")):
                    raise OSError(errno.ELOOP, os.strerror(errno.ELOOP), full)
            return fd
        except BaseException:
            os.close(fd)
            raise

    def stat(self, path, *, dir_fd=None, follow_symlinks=True):
        if isinstance(path, int):
            return self.fstat(path)
        full = self._at(path, dir_fd)
        return _Seen(os.stat(full, follow_symlinks=follow_symlinks), full)

    def lstat(self, path, *, dir_fd=None):
        return self.stat(path, dir_fd=dir_fd, follow_symlinks=False)

    def fstat(self, fd):
        return _Seen(os.fstat(fd), fd)

    def mkdir(self, path, mode=0o777, *, dir_fd=None):
        full = self._at(path, dir_fd)
        if mode & 0o077:
            os.mkdir(full)
        else:
            private_folder(full)

    def rmdir(self, path, *, dir_fd=None):
        _patient(os.rmdir, self._at(path, dir_fd))

    def unlink(self, path, *, dir_fd=None):
        _patient(os.unlink, self._at(path, dir_fd))

    remove = unlink

    def replace(self, source, target, *, src_dir_fd=None, dst_dir_fd=None):
        _patient(os.replace, self._at(source, src_dir_fd), self._at(target, dst_dir_fd))

    rename = replace

    def scandir(self, path="."):
        return os.scandir(final_path(path) if isinstance(path, int) else path)

    def listdir(self, path="."):
        return os.listdir(final_path(path) if isinstance(path, int) else path)

    def utime(self, path, *arguments, **named):
        os.utime(final_path(path) if isinstance(path, int) else path, *arguments, **named)

    def access(self, path, mode, **_):
        return os.access(path, mode)

    def fsync(self, fd):
        if not stat.S_ISDIR(os.fstat(fd).st_mode):  # Windows has no such call for a folder.
            os.fsync(fd)

    def fchmod(self, fd, mode):
        """The access list decides here. private_folder() sets it and unsafe() reads it."""

    def fdopen(self, fd, mode="r", *arguments, **named):
        if "b" not in mode:
            named = {"newline": "\n", "encoding": "utf-8", **named}
        return os.fdopen(fd, mode, *arguments, **named)

    def geteuid(self):
        return _ME

    getuid = geteuid


class _Fcntl:
    LOCK_SH, LOCK_EX, LOCK_NB, LOCK_UN = 1, 2, 4, 8

    @staticmethod
    def flock(fd, how):
        unlock(fd) if how & 8 else lock(fd, not how & 4)


posix, fcntl = _Posix(), _Fcntl()
