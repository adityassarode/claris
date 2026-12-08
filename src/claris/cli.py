from __future__ import annotations

import argparse
import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

from . import __version__
from .app import ClarisApp


def _load_module(target: str) -> tuple[ModuleType, str | None]:
    if ":" in target:
        module_name, variable_name = target.split(":", 1)
        if not module_name or not variable_name:
            raise ValueError("Use module:app syntax, for example main:app")
        return importlib.import_module(module_name), variable_name

    path = Path(target).expanduser().resolve()
    if path.suffix == ".py" and path.is_file():
        sys.path.insert(0, str(path.parent))
        spec = importlib.util.spec_from_file_location("_claris_user_app", path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load Python file: {path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module, None

    return importlib.import_module(target), None


def _find_app(module: ModuleType, variable_name: str | None) -> ClarisApp:
    if variable_name:
        candidate = getattr(module, variable_name, None)
        if not isinstance(candidate, ClarisApp):
            raise ValueError(f"{variable_name!r} is not a Claris application")
        return candidate

    candidate = getattr(module, "app", None)
    if isinstance(candidate, ClarisApp):
        return candidate

    matches = [value for value in vars(module).values() if isinstance(value, ClarisApp)]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise ValueError("No Claris application found. Export an application as app = claris.serve(...).")
    raise ValueError("Multiple Claris applications found. Use claris run module:variable.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="claris", description="Run Claris AI applications")
    parser.add_argument("--version", action="version", version=f"claris {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="Run a Claris application")
    run_parser.add_argument("target", help="Python file or module:variable, for example main.py or main:app")
    run_parser.add_argument("--host", default="127.0.0.1")
    run_parser.add_argument("--port", type=int, default=8000)
    run_parser.add_argument("--no-open-browser", action="store_true")
    run_parser.add_argument("--no-branding", action="store_true")
    args = parser.parse_args()

    if args.command == "run":
        try:
            module, variable_name = _load_module(args.target)
            app = _find_app(module, variable_name)
        except Exception as exc:
            parser.error(str(exc))
        if args.no_branding:
            app.branding = False
        app.run(host=args.host, port=args.port, open_browser=not args.no_open_browser)


if __name__ == "__main__":
    main()
