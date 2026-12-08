# Claris

*The application framework for AI workflows.*

Claris is an open-source Python framework for turning LangChain and LangGraph workflows into interactive, production-ready applications. Build, customize, run, and deploy AI applications using a simple Python API, without building the frontend or backend from scratch.

> **Release status: 0.1.0 (alpha)**
>
> This first release is an early runtime foundation. It can wrap Python objects and LangChain Runnables that expose `invoke()` or `ainvoke()` in a small web application. It is not production-ready. Graph-specific state handling, streaming, conversation sessions, uploads, authentication, persistence, and deployment tooling are not implemented yet.

## Install

```bash
pip install claris
```

## Quickstart

Create `main.py`:

```python
import claris


class GreetingWorkflow:
    def invoke(self, inputs: dict[str, str]) -> str:
        return f"Hello, {inputs['name']}!"


app = claris.serve(
    GreetingWorkflow(),
    title="My AI Application",
    description="A small application powered by a Python workflow.",
    input_key="name",
)

if __name__ == "__main__":
    app.run()
```

Start the application:

```bash
python main.py
```

Claris starts a local web server at `http://127.0.0.1:8000` and opens it in your browser by default.

## Use the CLI

Run an application defined in a Python file:

```bash
claris run main.py
```

Run an application exported from a module:

```bash
claris run main:app
```

Useful options:

```bash
claris run main.py --host 0.0.0.0 --port 9000
claris run main.py --no-open-browser
claris run main.py --no-branding
claris --version
```

## Use a LangChain Runnable

Install the optional dependency:

```bash
pip install "claris[langchain]"
```

Then pass a Runnable to `claris.serve()`:

```python
from langchain_core.runnables import RunnableLambda
import claris


workflow = RunnableLambda(
    lambda values: f"You asked: {values['query']}"
)

app = claris.serve(workflow, input_key="query")

if __name__ == "__main__":
    app.run()
```

## API

```python
claris.serve(
    runnable,
    *,
    title="Claris Application",
    description=None,
    input_key="input",
    branding=True,
)
```

| Argument | Description |
| --- | --- |
| `runnable` | An object with a callable `invoke()` or `ainvoke()` method. |
| `title` | Application title shown in the interface. |
| `description` | Optional description shown below the title. |
| `input_key` | Dictionary key used for the submitted message. Use `None` to pass the message as a raw string. |
| `branding` | Shows the Claris footer by default. Set to `False` to hide it. |

The returned application provides:

- `app.run(host="127.0.0.1", port=8000, open_browser=True)` to start the local server.
- `app.asgi_app` to access the underlying FastAPI ASGI application.

## Current scope

Claris 0.1.0 currently includes:

- A Python API for wrapping `invoke()` and `ainvoke()` workflows.
- A bundled web interface for submitting inputs and viewing outputs.
- A FastAPI application and ASGI entry point.
- A CLI for launching an application from a Python file or module.
- Optional dependency groups for LangChain and LangGraph.

Not included in this release:

- Token streaming or streaming UI.
- Conversation history, sessions, or persistent state.
- LangGraph-specific state mapping, checkpointing, or interrupt/resume.
- File uploads, authentication, or structured forms.
- Custom application branding or creator-credit configuration.
- Deployment exporters and production deployment management.

The current interface treats each submission as a separate workflow invocation. It does not maintain conversation state between requests.

## Examples

The `examples/` directory contains:

- `hello_python.py`: a dependency-light example using a plain Python workflow.
- `hello_langchain.py`: an example using a LangChain Runnable.

## Development

Clone or download the source, then install the project with its development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the tests:

```bash
pytest
```

## Project details

- **Package:** `claris`
- **Version:** `0.1.0`
- **Author:** Aditya Sarode
- **Contact:** hello@adityasarode.com

## License

The project license has not yet been selected. A license file and matching package metadata should be added before describing the published package as an open-source project. See the release notes and package metadata for the current release status.
