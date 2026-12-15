"""Materialize just the checked files of a trusted NextDraw distribution."""
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
from zipfile import ZipFile, BadZipFile

MANIFEST = "MANIFEST.json"
WASM = "pkg/nextdraw_wasm_bg.wasm"
LIMIT = 512 * 1024**2


def candidate(path):
    try:
        return ((path / "scripts/distribute.mjs").is_file()
                and json.loads((path / "package.json").read_text()).get("name") == "nextdraw")
    except (OSError, ValueError, AttributeError):
        return False


def discover(cwd):
    """Only direct project context and named siblings. Don't search the home directory."""
    for path in (cwd, *cwd.parents):
        if candidate(path):
            return path
    bases = [cwd, cwd.parent]
    if cwd.name == "ux-research" and cwd.parent.name == "skills":
        bases += [cwd.parents[1], cwd.parents[2]]
    choices = {p.resolve() for base in bases for name in ("NextDraw", "nextdraw")
               if candidate(p := base / name)}
    if len(choices) != 1:
        raise ValueError("Indica --source para identificar NextDraw")
    return choices.pop()


def verified_site(source, dest, revision=None):
    """Never serve the checkout or extract a whole ZIP. The manifest is not a signature."""
    if source.is_file():
        with ZipFile(source) as archive:
            members = archive.infolist()
            if (len(members) != len(set(archive.namelist()))
                    or sum(m.file_size for m in members) > LIMIT
                    or any(stat.S_ISLNK(m.external_attr >> 16) for m in members)):
                raise ValueError("ZIP no admitido")
            return materialize(archive.read, dest, revision)

    def read(name):
        p = source / name
        if p.resolve() != p or not p.is_file() or p.stat().st_size > LIMIT:
            raise ValueError("Recurso externo o ausente")
        return p.read_bytes()
    return materialize(read, dest, revision)


def materialize(read, dest, revision):
    raw = read(MANIFEST)
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get("name") != "nextdraw"
            or not isinstance(data.get("files"), list) or not data.get("commit")):
        raise ValueError("Falta manifiesto de NextDraw")
    if revision and (data["commit"] != revision or data.get("dirty") is not False):
        raise ValueError("La distribución no coincide con HEAD limpio")
    dest.mkdir()
    seen = {MANIFEST}
    size = 0
    for entry in data["files"]:
        name = entry["path"]
        if (not name or name in seen or "\\" in name or Path(name).is_absolute()
                or any(p in (".", "..", "") for p in name.split("/"))):
            raise ValueError("Ruta de distribución inválida")
        seen.add(name)
        content = read(name)
        size += len(content)
        if (size > LIMIT or len(content) != entry["bytes"]
                or sha256(content).hexdigest() != entry["sha256"]):
            raise ValueError("Tamaño o huella incorrectos")
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    if not {"index.html", WASM} <= seen:
        raise ValueError("Distribución incompleta")
    (dest / MANIFEST).write_bytes(raw)
    return dict(commit=data["commit"], version=data.get("version"), dirty=data.get("dirty"),
                manifest_sha256=sha256(raw).hexdigest(), files=len(seen))


def prepare(source, workspace, log, build=False):
    """Reuse a packaged HEAD, or build that commit in a temporary independent clone."""
    if not source.is_dir() or (source / MANIFEST).is_file():
        return workspace / "site", verified_site(source, workspace / "site")
    if not candidate(source):
        raise ValueError("No se reconoce NextDraw")
    revision = subprocess.check_output(["git", "-C", source, "rev-parse", "--verify", "HEAD"],
                                       stderr=log, text=True).strip()
    for i, archive in enumerate(sorted((source / "dist").glob("nextdraw-*.zip"))):
        path = workspace / f"cached-{i}"
        try:
            return path, verified_site(archive, path, revision)
        except (BadZipFile, ValueError, KeyError, TypeError, OSError):
            continue
    if not build:
        raise ValueError("Falta una distribución verificada para HEAD. Se requiere --prepare o un paquete")
    clone, output = workspace / "checkout", workspace / "dist"
    env = dict(os.environ, CARGO_BUILD_JOBS="4", CARGO_TARGET_DIR=str(workspace / "target"),
               npm_config_audit="false", npm_config_fund="false")
    for cmd in (["git", "clone", "--no-checkout", "--no-hardlinks", "--", source, clone],
                ["git", "checkout", "--detach", revision],
                ["npm", "ci", "--ignore-scripts"], ["npm", "run", "build"],
                ["node", "scripts/distribute.mjs", "build", "--out", output]):
        subprocess.run(cmd, cwd=clone if clone.exists() else workspace, env=env,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1800)
    archive, = output.glob("nextdraw-*.zip")
    return workspace / "site", verified_site(archive, workspace / "site", revision)
