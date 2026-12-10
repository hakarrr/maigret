"""The Windows installer must ask for the Python the package actually needs.

``Installer.bat`` gated on Python 3.8 and then ran ``pip install maigret``.
The published package requires 3.10, so on 3.8 and 3.9 pip fell back to the
newest release without that floor (0.4.4, published before the requirement
existed) and the installer went on to print "Maigret installed successfully".
The README and docs/source/installation.rst both say 3.10, so the installer
was the only place still asking for less.

It also pinned ``pip==23.3.2`` behind a prompt that says the upgrade is for
an outdated pip, which downgrades a current pip instead.
"""

import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
INSTALLER = os.path.join(REPO, "Installer.bat")
PYPROJECT = os.path.join(REPO, "pyproject.toml")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _pyproject_python_floor():
    match = re.search(r'^python = "\^(\d+)\.(\d+)"', _read(PYPROJECT), re.M)
    assert match, "python floor not found in pyproject.toml"
    return int(match.group(1)), int(match.group(2))


def test_installer_asks_for_the_python_pyproject_requires():
    major, minor = _pyproject_python_floor()
    installer = _read(INSTALLER)

    assert f"Python {major}.{minor} or higher" in installer
    # a newer major version is fine, an older one is not
    assert f"if %%j GTR {major} goto check_pip" in installer
    assert f"if %%k GEQ {minor}" in installer


def test_installer_gate_does_not_accept_older_pythons():
    installer = _read(INSTALLER)

    # the old gate: accept any 3.x whose minor version is at least 8
    assert "GEQ 8" not in installer


def test_installer_does_not_downgrade_pip():
    installer = _read(INSTALLER)

    assert "pip==" not in installer
    assert re.search(r'pip>=\d+\.\d+', installer)


def test_installer_links_the_live_readme():
    installer = _read(INSTALLER)

    assert "blob/main/README.md" in installer
    assert not re.search(r"/blob/[0-9a-f]{40}/", installer)
