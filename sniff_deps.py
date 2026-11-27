"""
sniff_deps.py
=============
Run this from inside your project folder (the AeroSandbox repo root, or wherever
your notebooks live). It will:
  1. Scan all .ipynb and .py files for import statements
  2. Map them to their actual pip package names
  3. Print a ready-to-use requirements.txt to the console AND save it to a file

Usage:
    python sniff_deps.py                  # scans current directory recursively
    python sniff_deps.py /path/to/folder  # scans a specific folder
"""

import os
import sys
import ast
import json
import re
import subprocess
from pathlib import Path
from collections import defaultdict

# ── 1. MODULE → PIP PACKAGE NAME MAPPING ──────────────────────────────────────
# Some import names differ from pip install names. Add any extras you know about.
MODULE_TO_PKG = {
    # Stdlib-ish that are actually pip packages
    "cv2":              "opencv-python",
    "PIL":              "Pillow",
    "sklearn":          "scikit-learn",
    "skimage":          "scikit-image",
    "bs4":              "beautifulsoup4",
    "yaml":             "PyYAML",
    "dotenv":           "python-dotenv",
    "gi":               "PyGObject",
    "wx":               "wxPython",
    "usb":              "pyusb",
    "serial":           "pyserial",
    "OpenGL":           "PyOpenGL",
    "Crypto":           "pycryptodome",
    "dateutil":         "python-dateutil",
    "attr":             "attrs",
    "pkg_resources":    "setuptools",

    # RL / ML
    "gym":              "gym",
    "gymnasium":        "gymnasium",
    "stable_baselines3":"stable-baselines3",
    "sb3_contrib":      "sb3-contrib",
    "torch":            "torch",
    "tensorflow":       "tensorflow",
    "keras":            "keras",
    "tf":               "tensorflow",
    "transformers":     "transformers",
    "ray":              "ray",
    "tune":             "ray[tune]",
    "rllib":            "ray[rllib]",
    "optuna":           "optuna",
    "xgboost":          "xgboost",
    "lightgbm":         "lightgbm",
    "catboost":         "catboost",
    "onnx":             "onnx",
    "onnxruntime":      "onnxruntime",

    # Science / engineering
    "aerosandbox":      "aerosandbox",
    "casadi":           "casadi",
    "scipy":            "scipy",
    "numpy":            "numpy",
    "pandas":           "pandas",
    "matplotlib":       "matplotlib",
    "seaborn":          "seaborn",
    "plotly":           "plotly",
    "bokeh":            "bokeh",
    "sympy":            "sympy",
    "numba":            "numba",
    "cupy":             "cupy",
    "h5py":             "h5py",
    "netCDF4":          "netCDF4",
    "xarray":           "xarray",
    "shapely":          "shapely",
    "pyproj":           "pyproj",
    "fiona":            "fiona",
    "geopandas":        "geopandas",
    "vtk":              "vtk",
    "pyvista":          "pyvista",
    "trimesh":          "trimesh",
    "open3d":           "open3d",

    # Utilities
    "tqdm":             "tqdm",
    "rich":             "rich",
    "click":            "click",
    "typer":            "typer",
    "loguru":           "loguru",
    "joblib":           "joblib",
    "dask":             "dask",
    "cloudpickle":      "cloudpickle",
    "dill":             "dill",
    "requests":         "requests",
    "httpx":            "httpx",
    "aiohttp":          "aiohttp",
    "pydantic":         "pydantic",
    "fastapi":          "fastapi",
    "flask":            "Flask",
    "sqlalchemy":       "SQLAlchemy",
    "psycopg2":         "psycopg2-binary",
    "pymongo":          "pymongo",
    "redis":            "redis",

    # Jupyter / notebook
    "IPython":          "ipython",
    "ipywidgets":       "ipywidgets",
    "ipympl":           "ipympl",
}

# ── 2. PYTHON STDLIB MODULES (skip these — not pip-installable) ───────────────
STDLIB = {
    "abc","ast","asyncio","base64","binascii","builtins","calendar","cgi",
    "cgitb","chunk","cmath","cmd","code","codecs","codeop","collections",
    "colorsys","compileall","concurrent","configparser","contextlib","contextvars",
    "copy","copyreg","csv","ctypes","curses","dataclasses","datetime","dbm",
    "decimal","difflib","dis","doctest","email","encodings","enum","errno",
    "faulthandler","fcntl","filecmp","fileinput","fnmatch","fractions",
    "ftplib","functools","gc","getopt","getpass","gettext","glob","grp",
    "gzip","hashlib","heapq","hmac","html","http","idlelib","imaplib",
    "importlib","inspect","io","ipaddress","itertools","json","keyword",
    "lib2to3","linecache","locale","logging","lzma","mailbox","math",
    "mimetypes","mmap","modulefinder","multiprocessing","netrc","nis","nntplib",
    "numbers","operator","optparse","os","ossaudiodev","pathlib","pdb",
    "pickle","pickletools","pipes","pkgutil","platform","plistlib","poplib",
    "posix","posixpath","pprint","profile","pstats","pty","pwd","py_compile",
    "pyclbr","pydoc","queue","quopri","random","re","readline","reprlib",
    "resource","rlcompleter","runpy","sched","secrets","select","selectors",
    "shelve","shlex","shutil","signal","site","smtpd","smtplib","sndhdr",
    "socket","socketserver","spwd","sqlite3","sre_compile","sre_constants",
    "sre_parse","ssl","stat","statistics","string","stringprep","struct",
    "subprocess","sunau","symtable","sys","sysconfig","syslog","tabnanny",
    "tarfile","telnetlib","tempfile","termios","test","textwrap","threading",
    "time","timeit","tkinter","token","tokenize","trace","traceback",
    "tracemalloc","tty","turtle","turtledemo","types","typing","unicodedata",
    "unittest","urllib","uu","uuid","venv","warnings","wave","weakref",
    "webbrowser","winreg","winsound","wsgiref","xdrlib","xml","xmlrpc",
    "zipapp","zipfile","zipimport","zlib","zoneinfo","_thread",
    # common notebook things that aren't packages
    "__future__", "typing_extensions",
}

# ── 3. EXTRACTION HELPERS ─────────────────────────────────────────────────────

def extract_imports_from_source(source: str) -> set:
    """Parse Python source and return all top-level module names imported."""
    modules = set()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        # fallback: regex scan
        for line in source.splitlines():
            m = re.match(r'^\s*(?:import|from)\s+([\w]+)', line)
            if m:
                modules.add(m.group(1))
        return modules

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                modules.add(node.module.split(".")[0])
    return modules


def extract_imports_from_notebook(path: Path) -> set:
    """Parse a .ipynb file and extract imports from all code cells."""
    modules = set()
    try:
        with open(path, encoding="utf-8") as f:
            nb = json.load(f)
        for cell in nb.get("cells", []):
            if cell.get("cell_type") == "code":
                source = "".join(cell.get("source", []))
                modules |= extract_imports_from_source(source)
    except Exception as e:
        print(f"  [warn] Could not parse {path}: {e}")
    return modules


def extract_imports_from_py(path: Path) -> set:
    try:
        source = path.read_text(encoding="utf-8")
        return extract_imports_from_source(source)
    except Exception as e:
        print(f"  [warn] Could not read {path}: {e}")
        return set()


# ── 4. RESOLVE INSTALLED VERSIONS ─────────────────────────────────────────────

def get_installed_versions(pkg_names: list) -> dict:
    """Ask pip for currently installed versions of a list of packages."""
    versions = {}
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show"] + pkg_names,
            capture_output=True, text=True
        )
        current_name = None
        for line in result.stdout.splitlines():
            if line.startswith("Name:"):
                current_name = line.split(":", 1)[1].strip()
            elif line.startswith("Version:") and current_name:
                versions[current_name.lower()] = line.split(":", 1)[1].strip()
                current_name = None
    except Exception:
        pass
    return versions


# ── 5. MAIN ───────────────────────────────────────────────────────────────────

def main():
    search_root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    print(f"\n🔍  Scanning: {search_root.resolve()}\n")

    all_modules = set()

    notebooks = list(search_root.rglob("*.ipynb"))
    py_files  = [
        p for p in search_root.rglob("*.py")
        if ".ipynb_checkpoints" not in str(p)
        and "venv" not in str(p)
        and "site-packages" not in str(p)
    ]

    print(f"  Found {len(notebooks)} notebook(s) and {len(py_files)} .py file(s)")

    for nb in notebooks:
        mods = extract_imports_from_notebook(nb)
        all_modules |= mods

    for py in py_files:
        mods = extract_imports_from_py(py)
        all_modules |= mods

    # Filter out stdlib
    external = {m for m in all_modules if m not in STDLIB and m}

    # Map to pip names
    pip_names = {}
    for mod in sorted(external):
        pkg = MODULE_TO_PKG.get(mod, mod)  # fallback: assume mod name == pkg name
        pip_names[mod] = pkg

    # Get installed versions
    unique_pkgs = list(set(pip_names.values()))
    print(f"\n  Resolving versions for {len(unique_pkgs)} package(s)...")
    versions = get_installed_versions(unique_pkgs)

    # Build requirements lines
    lines = []
    unversioned = []
    for mod in sorted(pip_names):
        pkg = pip_names[mod]
        ver = versions.get(pkg.lower())
        if ver:
            lines.append(f"{pkg}>={ver}")
        else:
            lines.append(pkg)
            unversioned.append(pkg)

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for line in lines:
        key = line.split(">=")[0].lower()
        if key not in seen:
            seen.add(key)
            deduped.append(line)

    # ── Output ────────────────────────────────────────────────────────────────
    output_path = search_root / "requirements.txt"
    header = (
        "# requirements.txt — auto-generated by sniff_deps.py\n"
        "# Review before committing: remove anything unused,\n"
        "# and pin versions tightly if you need full reproducibility.\n\n"
    )

    content = header + "\n".join(deduped) + "\n"

    with open(output_path, "w") as f:
        f.write(content)

    print(f"\n{'='*60}")
    print(content)
    print(f"{'='*60}")
    print(f"✅  Saved to: {output_path.resolve()}")

    if unversioned:
        print(f"\n⚠️  Could not find installed versions for:")
        for p in unversioned:
            print(f"    - {p}  (may not be installed in this venv, or name differs)")
        print("    → Activate your venv first, then re-run for exact versions.\n")


if __name__ == "__main__":
    main()
