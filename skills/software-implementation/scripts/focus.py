"""Print a bounded source window. Only a private, optional session is written."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from design_signals import advisory, inspect


def session_file(directory, path, digest, binary):
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if (directory.is_symlink() or not directory.is_dir() or info.st_mode & 0o077
            or info.st_uid != os.getuid()):
        raise ValueError("private session required")
    # Avoid reading a large executable on every lookup. Include replacements in place.
    stat = binary.stat()
    key = [1, str(Path.cwd()), str(path), digest, str(binary), str(binary.resolve()),
           stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns]
    return directory / (sha256(json.dumps(key).encode()).hexdigest() + ".json")


def window(file, symbol, cognicode, lines=25, offset=0, session=None):
    path = file.resolve(strict=True)
    relative = path.relative_to(Path.cwd())
    if not path.is_file() or not cognicode.is_absolute() or not symbol or not symbol.isprintable():
        raise ValueError("invalid input")
    raw = path.read_bytes()
    source = raw.decode("utf-8").split("\n")
    if not source[-1]:
        source.pop()
    digest = sha256(raw).hexdigest()
    header = f"file={json.dumps(str(relative))} sha256={digest}"
    cache = session_file(session, path, digest, cognicode) if session else None
    if cache and cache.is_symlink():
        raise ValueError("unsafe session")
    hit = cache and cache.exists()
    if hit:
        report = json.loads(cache.read_text(encoding="utf-8"))
    else:
        report = advisory(inspect, str(path), str(cognicode))
        if "error" in report:
            return f"{header} limit=inspect-failed"
        report["seen"] = []
    state = report["state"]
    if not isinstance(state, str) or not re.fullmatch(r"[a-zA-Z_-]{1,32}", state):
        return f"{header} limit=invalid-state"
    header += f" state={state} cache={'hit' if hit else 'miss'}"
    if state.lower() not in ("unknown", "ok", "success", "known"):
        return f"{header} limit=unsupported-state"
    if path.read_bytes() != raw:
        return f"{header} limit=source-changed"
    matches = [f["line"] for f in report["functions"] if f["name"] == symbol]
    seen = set(report["seen"])
    output = []
    if len(matches) != 1:
        header += " limit=ambiguous" if matches else " limit=absent"
    else:
        anchor = matches[0]
        if not (1 <= anchor <= len(source) and re.search(
                r"(?<!\w)" + re.escape(symbol) + r"(?!\w)", source[anchor - 1])):
            return f"{header} limit=stale-anchor"
        start = max(1, anchor + offset)
        end = min(anchor + offset + lines - 1, len(source))
        if start > end:
            header += " limit=before-start" if end < 1 else " limit=past-eof"
        else:
            continuation = end + 1 - anchor if end < len(source) else "eof"
            header += f" window={start}-{end} next={continuation}"
        for number in range(start, end + 1):
            if number in seen:
                continue
            line = source[number - 1].removesuffix("\r")
            excerpt = "".join(c if c.isprintable() or c == "\t" else "�" for c in line[:300])
            output.append(f"{number}\t{excerpt}" + (" …[cut]" if len(line) > 300 else ""))
            seen.add(number)
        if start <= end and not output:
            header += " already-seen"
    if cache and (output or not hit):
        report["seen"] = sorted(seen)
        with NamedTemporaryFile("w", dir=session, delete=False) as tmp:
            json.dump(report, tmp)
        os.replace(tmp.name, cache)
    return "\n".join([header, *output])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--cognicode", type=Path, required=True)
    parser.add_argument("--lines", type=int, default=25)
    parser.add_argument("--offset", type=int, default=0, help="lines from anchor, negative for preceding context")
    parser.add_argument("--session", type=Path)
    args = parser.parse_args()
    if not 1 <= args.lines <= 100:
        parser.error("expected 1..100 lines")
    try:
        print(window(**vars(args)))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        print(f"limit=unavailable ({type(exc).__name__})")


if __name__ == "__main__":
    main()
