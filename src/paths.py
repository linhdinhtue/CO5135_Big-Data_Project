"""Local environment configuration and portable paths for shared artifacts."""
import os
from pathlib import Path
import re
import sys

REPOSITORY = Path(__file__).resolve().parents[1]


def load_env(path):
    """Small literal KEY=value format; no shell execution or escape expansion."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator or not re.fullmatch(r"[A-Z][A-Z0-9_]*", key.strip()):
            raise ValueError("Invalid .env entry; expected KEY=value")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key.strip(), value)


load_env(REPOSITORY / ".env")
ROOT = Path(os.environ.get("PROJECT_ROOT", str(REPOSITORY))).expanduser()
if not ROOT.is_absolute():
    ROOT = REPOSITORY / ROOT
ROOT = ROOT.resolve()


def path_mappings():
    mappings = {"PROJECT_ROOT": str(ROOT)}
    for key, value in os.environ.items():
        if key in {"USERPROFILE", "HOME", "TEMP", "TMP", "LOCALAPPDATA", "APPDATA"} or key.endswith("_ROOT"):
            if value and Path(value).is_absolute():
                mappings.setdefault(key, value)
    return sorted(mappings.items(), key=lambda pair: len(pair[1]), reverse=True)


def portable_text(value):
    for key, root in path_mappings():
        variants = {root.rstrip("/\\"), root.replace("\\", "/").rstrip("/"), root.replace("\\", "\\\\").rstrip("\\")}
        for prefix in sorted(variants, key=len, reverse=True):
            value = re.sub(re.escape(prefix) + r"(?=[/\\\s\"']|$)", lambda _: "${" + key + "}", value, flags=re.IGNORECASE)
    return value


def portable(value):
    if isinstance(value, dict):
        return {portable(key): portable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [portable(item) for item in value]
    if isinstance(value, (str, Path)):
        text = portable_text(str(value))
        if text == "${PROJECT_ROOT}":
            return "."
        if text.startswith(("${PROJECT_ROOT}/", "${PROJECT_ROOT}\\")):
            return text[len("${PROJECT_ROOT}") + 1:].replace("\\", "/")
        if text.startswith(tuple(name + "\\" for name in ("data", "outputs", "src", "experiments", "config", "reports", "docs", "tests", ".venv"))):
            return text.replace("\\", "/")
        return text
    return value


def resolve_path(value):
    text = str(value)
    def expand(match):
        key = match.group(1)
        if key == "PROJECT_ROOT":
            return str(ROOT)
        if key not in os.environ:
            raise ValueError(f"Missing path variable {key}; configure it in .env")
        return os.environ[key]
    text = re.sub(r"\$\{([A-Z][A-Z0-9_]*)\}", expand, text)
    return ROOT / Path(text.replace("\\", "/")).expanduser()


def create_run_directory(parent, name=None):
    """Readable run names; atomically reserve a new folder without overwriting."""
    parent = Path(parent)
    parent.mkdir(parents=True, exist_ok=True)
    if name is not None:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", name):
            raise ValueError("Run name must contain only letters, digits, '-' or '_'")
        folder = parent / name
        folder.mkdir()
        return folder
    for number in range(1, 100000):
        folder = parent / f"run-{number:03d}"
        try:
            folder.mkdir()
            return folder
        except FileExistsError:
            continue
    raise RuntimeError("No available run directory")


class PortableStream:
    """Redact known local roots in CLI progress, including dependency tracebacks."""
    def __init__(self, stream):
        self.stream = stream

    def write(self, text):
        self.stream.write(portable_text(text))
        return len(text)

    def __getattr__(self, name):
        return getattr(self.stream, name)


def protect_console():
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if not isinstance(stream, PortableStream):
            setattr(sys, name, PortableStream(stream))
