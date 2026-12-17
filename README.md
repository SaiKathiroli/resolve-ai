# ResolveAI v0.1

ResolveAI accepts one customer query in the terminal, validates the input, and returns a deterministic acknowledgement through a compiled LangGraph workflow. The workflow follows `START → handle_query → END` and runs offline after setup, with zero API cost.

## Prerequisites

- Python 3.11 or newer. The pinned dependencies support Python 3.11 and up, and the release setup was verified on Windows with Python 3.14.5.
- Git and internet access for the initial clone and dependency installation.

## Set up

```shell
git clone https://github.com/SaiKathiroli/resolve-ai.git
cd resolve-ai
python -m venv .venv
```

Activate the virtual environment for your shell.

| Shell | Command |
| --- | --- |
| PowerShell | `.\.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| macOS or Linux | `source .venv/bin/activate` |

If your system exposes Python 3 as `python3`, use it to create the virtual environment. Once the environment is active, install the pinned packages.

```shell
python -m pip install -r requirements.txt
```

## Run ResolveAI

```shell
python app.py
```

Enter `Where is my order?` at the prompt. The app prints `ResolveAI: We received your query: Where is my order?` and exits. A blank query produces a validation message.

Run the foundational example or print the compiled Mermaid diagram from the repository root.

```shell
python examples/01_basic_graph.py
python -c "from src.graph import get_graph_mermaid; print(get_graph_mermaid())"
```

## Run the tests

```shell
python -m pytest -v
```

The suite covers ten mandatory scenarios and one compiled topology check.

## Project structure

| Path | Purpose |
| --- | --- |
| `app.py` | Terminal entry point and input validation |
| `examples/01_basic_graph.py` | Standalone LangGraph exercise |
| `src/__init__.py` | Public package exports |
| `src/state.py` | Typed application state |
| `src/graph.py` | Processing node, compiled workflow, and Mermaid export |
| `tests/test_graph.py` | Milestone acceptance tests |
| `requirements.txt` | Exact dependency pins |
| `.gitignore` | Local environment and generated files excluded from Git |

See the [compiled graph architecture](docs/architecture.md) and the [ResolveAI v1.1 product requirements](docs/requirements.md).
