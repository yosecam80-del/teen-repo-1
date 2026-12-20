"""Architecture boundary tests for the current engine layering."""

from __future__ import annotations

import ast
import importlib.util
from pathlib import Path


SOURCE_ROOT = Path(__file__).resolve().parents[1]
ENGINE_ROOT = SOURCE_ROOT / "engine"

BOUNDARY_MODULES = (
    "application.py",
    "runtime.py",
    "actions.py",
    "observation.py",
    "flow.py",
    "fusion.py",
    "navigation.py",
    "perception.py",
    "reasoning.py",
    "verification.py",
)

FORBIDDEN_MODULES = {
    "engine.device",
    "engine.yadb",
    "engine.control_drivers",
}

FORBIDDEN_SYMBOLS = {
    "ControlDriverType",
    "AdbDevice",
    "DeviceError",
    "YadbProvider",
    "create_control_driver",
    "Ui2ControlDriver",
}


def _module_name(path: Path) -> str:
    relative = path.relative_to(SOURCE_ROOT).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _imports(path: Path) -> tuple[set[str], set[str]]:
    module_name = _module_name(path)
    package = (
        module_name
        if path.name == "__init__.py"
        else module_name.rpartition(".")[0]
    )

    tree = ast.parse(
        path.read_text(encoding="utf-8"),
        filename=str(path),
    )

    imported_modules: set[str] = set()
    imported_symbols: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_modules.add(alias.name)

        elif isinstance(node, ast.ImportFrom):
            if node.level:
                relative_name = "." * node.level + (node.module or "")
                base = importlib.util.resolve_name(relative_name, package)
            else:
                base = node.module or ""

            if base:
                imported_modules.add(base)

            if node.module is None:
                imported_modules.update(
                    f"{base}.{alias.name}"
                    for alias in node.names
                    if alias.name != "*"
                )

            imported_symbols.update(
                alias.name for alias in node.names
            )

    return imported_modules, imported_symbols


def _android_boundary_violations(path: Path) -> list[str]:
    modules, symbols = _imports(path)

    bad_modules = {
        name for name in modules
        if name == "engine.adapters"
        or name.startswith("engine.adapters.")
        or name in FORBIDDEN_MODULES
    }

    bad_symbols = symbols.intersection(FORBIDDEN_SYMBOLS)

    return sorted(bad_modules | bad_symbols)


def test_contracts_has_no_reverse_engine_dependency() -> None:
    path = ENGINE_ROOT / "contracts.py"
    modules, _ = _imports(path)

    violations = sorted(
        name for name in modules
        if name == "engine" or name.startswith("engine.")
    )

    assert not violations, violations


def test_ports_do_not_depend_on_android_implementations() -> None:
    path = ENGINE_ROOT / "ports.py"
    violations = _android_boundary_violations(path)

    assert not violations, violations


def test_core_and_application_do_not_import_android_implementations() -> None:
    violations = {}

    for filename in BOUNDARY_MODULES:
        path = ENGINE_ROOT / filename
        bad = _android_boundary_violations(path)

        if bad:
            violations[str(path.relative_to(SOURCE_ROOT))] = bad

    assert not violations, violations

def test_android_composition_is_owned_by_runtime_factory() -> None:
    factory = ENGINE_ROOT / "adapters" / "android" / "runtime_factory.py"
    modules, symbols = _imports(factory)

    expected_modules = {
        "engine.adapters.android.control",
        "engine.adapters.android.device",
        "engine.adapters.android.yadb",
        "engine.runtime",
    }
    expected_symbols = {
        "create_control_driver",
        "AdbDevice",
        "YadbProvider",
        "UiAutoRuntime",
    }

    assert expected_modules.issubset(modules), sorted(
        expected_modules - modules
    )
    assert expected_symbols.issubset(symbols), sorted(
        expected_symbols - symbols
    )

    factory_tree = ast.parse(
        factory.read_text(encoding="utf-8"),
        filename=str(factory),
    )
    factory_calls = {
        node.func.id
        for node in ast.walk(factory_tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    expected_calls = {
        "AdbDevice",
        "YadbProvider",
        "create_control_driver",
        "UiAutoRuntime",
    }
    assert expected_calls.issubset(factory_calls), sorted(
        expected_calls - factory_calls
    )

    cli = SOURCE_ROOT / "bin" / "ui-auto"
    cli_modules, cli_symbols = _imports(cli)
    assert "engine.adapters.android.runtime_factory" in cli_modules
    assert "create_android_runtime" in cli_symbols

    cli_tree = ast.parse(
        cli.read_text(encoding="utf-8"),
        filename=str(cli),
    )
    cli_calls = {
        node.func.id
        for node in ast.walk(cli_tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert "create_android_runtime" in cli_calls

    forbidden_cli_calls = {
        "AdbDevice",
        "YadbProvider",
        "create_control_driver",
        "Ui2ControlDriver",
    }
    assert not forbidden_cli_calls.intersection(cli_calls), sorted(
        forbidden_cli_calls.intersection(cli_calls)
    )

