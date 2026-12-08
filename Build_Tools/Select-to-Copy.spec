# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path

import PySide6

block_cipher = None

# ========================================================
# 🔧 CONFIGURATION SECTION
# ========================================================
APP_NAME = 'Select-to-Copy'
MAIN_SCRIPT = 'Select-to-Copy.pyw'
ICON_FILE = 'logo.ico'
SYSTEM_ROOT = Path(os.environ['SystemRoot']).resolve()
PROJECT_ROOT = Path(SPECPATH).resolve().parent
PYTHON_ROOT = Path(sys.prefix).resolve()
BASE_PYTHON_ROOT = Path(sys.base_prefix).resolve()
PYSIDE_ROOT = Path(PySide6.__file__).resolve().parent
EXTRA_TRUSTED_BINARY_ROOTS: tuple[Path, ...] = ()

# List of hidden imports (modules that PyInstaller cannot detect)
HIDDEN_IMPORTS = [
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'pynput',
    'app',
    'app.main',
    'app.version',
    'win32api',
    'win32con',
    'win32gui',
    'win32process',
    'win32security',
    'win32timezone',
]

# List of extra data files to include INSIDE the exe (src, dst)
# Note: For external config files, use post_build.py instead.
ADDED_FILES = [
]
# ========================================================

def _is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _set_minimal_build_path() -> None:
    """Не допускает попадания DLL из IDE и сторонних toolchain в сборку."""
    entries = (
        PYSIDE_ROOT,
        PYSIDE_ROOT / 'Qt' / 'bin',
        Path(sys.executable).resolve().parent,
        PYTHON_ROOT,
        PYTHON_ROOT / 'DLLs',
        BASE_PYTHON_ROOT,
        BASE_PYTHON_ROOT / 'DLLs',
        SYSTEM_ROOT / 'System32',
    )
    os.environ['PATH'] = os.pathsep.join(
        str(entry) for entry in entries if entry.is_dir()
    )


def _validate_binary_origins(binaries) -> None:
    trusted_roots = (
        PROJECT_ROOT,
        PYTHON_ROOT,
        BASE_PYTHON_ROOT,
        SYSTEM_ROOT,
        *EXTRA_TRUSTED_BINARY_ROOTS,
    )
    foreign_sources = sorted(
        {
            str(Path(source).resolve())
            for _destination, source, _typecode in binaries
            if not any(_is_within(Path(source), root) for root in trusted_roots)
        }
    )
    if foreign_sources:
        formatted_sources = '\n'.join(f'  - {source}' for source in foreign_sources)
        raise RuntimeError(
            'PyInstaller обнаружил бинарники из недоверенных каталогов:\n'
            f'{formatted_sources}'
        )


def _prefer_pyside_msvc_runtime(binaries) -> list[tuple[str, str, str]]:
    """Кладёт полный согласованный MSVC runtime из текущего PySide6 в корень bundle."""
    runtime_files = {
        path.name.casefold(): path.resolve()
        for pattern in ('concrt140*.dll', 'msvcp140*.dll', 'vcruntime140*.dll')
        for path in PYSIDE_ROOT.glob(pattern)
    }
    if not runtime_files:
        raise RuntimeError('Не найден MSVC runtime в установленном PySide6.')

    filtered = [
        entry
        for entry in binaries
        if Path(entry[0]).name.casefold() not in runtime_files
    ]
    filtered.extend(
        (filename, str(path), 'BINARY')
        for filename, path in sorted(runtime_files.items())
    )
    return filtered


_set_minimal_build_path()
project_root = str(PROJECT_ROOT)
assets_dir = os.path.join(project_root, 'assets')
logo_data_file = os.path.join(project_root, 'logo.ico')

if os.path.isdir(assets_dir):
    ADDED_FILES.append((assets_dir, 'assets'))

if os.path.isfile(logo_data_file):
    ADDED_FILES.append((logo_data_file, '.'))

# Resolve paths
script_path = os.path.join(project_root, MAIN_SCRIPT)
icon_path = os.path.join(project_root, ICON_FILE) if ICON_FILE else None

a = Analysis(
    [script_path],
    pathex=[project_root],
    binaries=[],
    datas=ADDED_FILES,
    hiddenimports=HIDDEN_IMPORTS,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

a.binaries = _prefer_pyside_msvc_runtime(a.binaries)
_validate_binary_origins(a.binaries)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME,
)
