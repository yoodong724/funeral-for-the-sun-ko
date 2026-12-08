"""Windows counterpart of the bubblewrap runs used by the Godot/GDRE adapters.

Windows has no unprivileged mount namespace, so the pinned tool runs directly:
  * the environment is cleared except for what Windows programs need to start;
  * USERPROFILE/HOME/APPDATA/LOCALAPPDATA/TEMP point into a private temporary folder;
  * virtual sandbox paths in arguments (``/work``, ``/gdre``, ``/engine/godot`` ...) are
    rewritten to the real files and folders, and GDScript workers read the real work
    folder from ``KLF_WORK`` (and the source pack from ``KLF_SOURCE_PCK``).
Unlike bubblewrap this does NOT block network access or reads outside the work folder.
Reports produced on Windows must carry that limitation.

Windows tool builds differ from the Linux ones, so their SHA-256 pins live in
``project/toolchain.json`` under ``windows``. A missing (null) pin refuses to run, the
same way an unpinned tool is refused on Linux.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile

IS_WINDOWS = os.name == 'nt'
TOOLCHAIN = Path(__file__).resolve().parents[1] / 'toolchain.json'
ISOLATION_LIMITATION = 'Windows run: no bubblewrap; private profile and cleared environment only, network not blocked.'


class PinError(ValueError):
    """A Windows tool hash is not pinned in project/toolchain.json."""


def _valid(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def pin(name):
    """Return windows.<name> from toolchain.json: one SHA-256, or a {file: SHA-256} map."""
    data = json.loads(TOOLCHAIN.read_text(encoding='utf-8')).get('windows', {})
    value = data.get(name)
    ok = _valid(value) or (isinstance(value, dict) and value and all(_valid(v) for v in value.values()))
    if not ok:
        raise PinError(f'project/toolchain.json windows.{name}: Windows tool SHA-256 is not pinned')
    return value


def _translate(value, mounts):
    for virtual, real in sorted(mounts.items(), key=lambda item: -len(item[0])):
        if value == virtual or value.startswith(virtual + '/'):
            return Path(real).as_posix() + value[len(virtual):]
    return value


def translate_argument(argument, mounts):
    """Rewrite '/work/x' and '--opt=/work/x' style arguments to real paths."""
    if argument.startswith('--') and '=' in argument:
        key, _, value = argument.partition('=')
        return key + '=' + _translate(value, mounts)
    return _translate(argument, mounts)


def run(executable, args, mounts, cwd, timeout, merge_stderr=True, extra_env=None):
    """Run a pinned tool without a sandbox. ``mounts`` maps virtual paths to real paths."""
    system_root = os.environ.get('SystemRoot', r'C:\Windows')
    with tempfile.TemporaryDirectory(prefix='klf-private-') as folder:
        private = Path(folder)
        roaming, local, temp = private / 'AppData' / 'Roaming', private / 'AppData' / 'Local', private / 'Temp'
        for path in (roaming, local, temp,
                     *(private / name for name in ('Desktop', 'Documents', 'Downloads', 'Music', 'Pictures', 'Videos'))):
            path.mkdir(parents=True)
        env = {
            'SystemRoot': system_root, 'WINDIR': system_root,
            'SystemDrive': os.environ.get('SystemDrive', 'C:'),
            'PATH': system_root + r'\System32;' + system_root,
            'USERPROFILE': str(private), 'HOME': str(private),
            'APPDATA': str(roaming), 'LOCALAPPDATA': str(local), 'TEMP': str(temp), 'TMP': str(temp),
        }
        if '/work' in mounts:
            env['KLF_WORK'] = Path(mounts['/work']).as_posix()
        env.update(extra_env or {})
        command = [translate_argument(executable, mounts)] + [translate_argument(a, mounts) for a in args]
        return subprocess.run(command, cwd=_translate(cwd, mounts), env=env, timeout=timeout,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merge_stderr else subprocess.PIPE,
                              text=True, encoding='utf-8', errors='replace')
