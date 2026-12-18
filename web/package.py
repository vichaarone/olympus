"""Prepare the static player from a fresh Ren'Py web export with the SDK's Python."""
import importlib.util
import py_compile
import sys
import tempfile
import zipfile
from pathlib import Path


def package(source):
    dist = Path(__file__).parent / "dist"
    with tempfile.TemporaryDirectory(dir=dist) as work:
        tmp = Path(work)
        build = tmp / "game.zip"
        with zipfile.ZipFile(source) as src, zipfile.ZipFile(build, "w", zipfile.ZIP_DEFLATED) as out:
            if src.read("renpy/__init__.pyc")[:4] != importlib.util.MAGIC_NUMBER:
                raise RuntimeError("Run with the same Python version as the Ren'Py SDK.")
            for entry in src.infolist():
                name = entry.filename
                if name.startswith("game/") and name.endswith(".rpy"):
                    src.getinfo(name + "c")
                    continue
                if name.startswith("game/") and name.endswith(".py"):
                    module = tmp / Path(name).name
                    module.write_bytes(src.read(entry))
                    bytecode = py_compile.compile(str(module), dfile=name, doraise=True,
                        invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
                    out.write(bytecode, module.name + "c")
                else:
                    out.writestr(entry, src.read(entry))
        with zipfile.ZipFile(build) as result:
            for name in ("game/script.rpyc", "arena.pyc", "pads.pyc"):
                result.getinfo(name)
            if result.testzip():
                raise RuntimeError("Invalid game archive")
        build.replace(dist / "game.zip")


if __name__ == "__main__":
    package(sys.argv[1])

