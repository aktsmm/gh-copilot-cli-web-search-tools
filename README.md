# Copilot CLI Web Search Tools

[![PowerShell](https://img.shields.io/badge/PowerShell-5.1%2B-blue?logo=powershell)](copilot-web-search.ps1)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](copilot_web_search.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Wrapper scripts that run GitHub Copilot CLI in non-interactive mode, restricting the available tools to `web_search` only.  
Both PowerShell and Python versions provide identical behavior.

> **日本語版:** [README.ja.md](README.ja.md)

## Features

- Restricts Copilot CLI to `web_search` tool only for stable, deterministic execution
- Two modes: **Quick** (fast, concise) and **Research** (multi-source, detailed)
- Automatic model fallback when the specified model is unavailable
- Exit code design suitable for CI / automation pipelines

## Prerequisites

- [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli) installed
- Authenticated via `copilot login`
- **Python 3.9+** for the Python version (standard library only — no extra dependencies)

## Quick Start

```powershell
# PowerShell
./copilot-web-search.ps1 -Query "Return one official documentation URL for GitHub Copilot CLI"

# PowerShell (Quick mode)
./copilot-web-search.ps1 -Query "Latest VS Code Copilot updates, briefly" -Mode quick

# Python
python copilot_web_search.py "Return one official documentation URL for GitHub Copilot CLI"

# Python (Research mode)
python copilot_web_search.py "Research the latest VS Code Copilot updates" --mode research

# Python (with timeout)
python copilot_web_search.py "Research the latest VS Code Copilot updates" --mode research --timeout 300
```

## Parameters

### PowerShell: `copilot-web-search.ps1`

| Parameter   | Required | Default        | Description                          |
| ----------- | :------: | -------------- | ------------------------------------ |
| `-Query`    |    ✅    | —              | Search prompt                        |
| `-Mode`     |          | `research`     | `quick` / `research`                 |
| `-Model`    |          | mode-dependent | Explicit model override              |
| `-NoSilent` |          | —              | Disable `-s` flag for verbose output |

### Python: `copilot_web_search.py`

| Parameter     | Required | Default        | Description                          |
| ------------- | :------: | -------------- | ------------------------------------ |
| `query`       |    ✅    | —              | Search prompt                        |
| `--mode`      |          | `research`     | `quick` / `research`                 |
| `--model`     |          | mode-dependent | Explicit model override              |
| `--no-silent` |          | —              | Disable `-s` flag for verbose output |
| `--timeout`   |          | `240`          | Timeout in seconds per model attempt |

## Default Models by Mode

| Mode       | Default Model   | Characteristics                |
| ---------- | --------------- | ------------------------------ |
| `quick`    | `gpt-4.1`       | Fast, concise answers          |
| `research` | `gpt-5.1-codex` | Multi-source, detailed answers |

## Automatic Model Fallback

When the specified model is unavailable, the scripts try the following models in order (duplicates removed):

1. Specified model (default: `gpt-5.1-codex`)
2. `gpt-4.1`
3. `claude-opus-4.6-fast`
4. `gpt-5.3-codex`
5. `claude-opus-4.6`
6. `gpt-5.2-codex`
7. `gpt-5-mini`

A fallback event is reported to stderr as `Info:`.

## Copilot CLI Flags Applied Internally

| Flag                           | Purpose                                  |
| ------------------------------ | ---------------------------------------- |
| `--available-tools web_search` | Restrict model to `web_search` tool only |
| `--allow-all-tools`            | Skip tool-usage confirmation prompts     |
| `--allow-all-urls`             | Skip URL-access confirmation prompts     |
| `-p`                           | Non-interactive (pipe) mode              |

## Exit Codes

| Code | Meaning                                             |
| ---- | --------------------------------------------------- |
| `0`  | Success                                             |
| `1`  | `copilot` not found, or all candidate models failed |

## Examples

```powershell
# Get an official documentation URL
./copilot-web-search.ps1 -Query "Return one official documentation URL for GitHub Copilot CLI"

# Research latest updates
python copilot_web_search.py "Summarize the 2 latest VS Code Copilot updates with URLs from official sources"

# List admin settings
python copilot_web_search.py "List 3 admin configuration items for GitHub Copilot for Business from official docs with URLs"
```

## Benchmarks

Model-level speed and URL-count comparison results are available in [benchmarks/VALIDATION_RESULTS.md](benchmarks/VALIDATION_RESULTS.md).

Benchmark scripts (PowerShell / Python) are included in the `benchmarks/` directory:

```powershell
# PowerShell
./benchmarks/benchmark-models.ps1 -Models gpt-5.1-codex,gpt-4.1 -Runs 1

# Python
python benchmarks/benchmark_models.py --models gpt-5.1-codex gpt-4.1 --runs 1
```

## Repository Structure

```
├── copilot-web-search.ps1          # Main script (PowerShell)
├── copilot_web_search.py           # Main script (Python)
├── benchmarks/
│   ├── benchmark-models.ps1        # Benchmark script (PowerShell)
│   ├── benchmark_models.py         # Benchmark script (Python)
│   ├── VALIDATION_RESULTS.md       # Benchmark results
│   └── data/                       # Raw benchmark data (CSV)
├── .gitignore
├── LICENSE
├── README.md                       # This file (English)
└── README.ja.md                    # Japanese version
```

## Troubleshooting

| Symptom                     | Solution                                           |
| --------------------------- | -------------------------------------------------- |
| `copilot` command not found | Install GitHub Copilot CLI and verify PATH         |
| Authentication error        | Re-run `copilot login`                             |
| `--model` error             | Choose a valid model from `copilot --help` choices |

## Related Links

- [GitHub Copilot CLI – Use Copilot in the CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli)
- [About Copilot CLI](https://docs.github.com/copilot/concepts/agents/about-copilot-cli)

## License

[MIT](LICENSE)
