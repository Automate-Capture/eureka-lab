"""The package must be installable from source and declare what it imports."""

import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _pyproject() -> dict:
    tomllib = pytest.importorskip("tomllib")
    return tomllib.loads((ROOT / "pyproject.toml").read_text())


def test_wheel_target_names_the_package_directory():
    wheel = _pyproject().get("tool", {}).get("hatch", {}).get("build", {}).get(
        "targets", {}
    ).get("wheel", {})
    assert wheel.get("packages") == ["src/sandbox_science"]
    assert (ROOT / "src" / "sandbox_science" / "__init__.py").exists()


def test_gitpython_is_a_declared_dependency():
    deps = _pyproject()["project"]["dependencies"]
    assert any(re.match(r"gitpython\b", d, re.I) for d in deps)
