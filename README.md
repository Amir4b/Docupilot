<p align="center"><img src="assets/banner.jpg" alt="Docupilot Banner" width="100%"></p>

[English](README.md) | [فارسی](README_fa.md)

# Docupilot

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pytest](https://img.shields.io/badge/Testing-Pytest%20%7C%20Unittest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Docupilot** is a developer tool that generates **Markdown documentation**, **self-healing unit tests**, and **code reviews** for Python modules through either a **Streamlit web UI** or a **CLI**.

It works with any OpenAI-compatible endpoint, supporting both **local LLMs** (LM Studio / Ollama) and **cloud APIs** (Cerebras by default).

---

## Key Features

- **Bilingual Markdown Documentation (`en` / `fa`):** Generates structured `README_<module>.md` files (Overview, Functions, Usage Examples) in English or Persian, with RTL layout support (`Vazirmatn` font and LTR code blocks) in the web interface.
- **Self-Healing Unit Tests:** Generates `pytest` (or `unittest`) test suites, runs them in a subprocess, captures failure output, and feeds errors back to the model to auto-fix failing tests (up to 2 retry attempts).
- **Automated Code Review:** Produces `REVIEW_<module>.md` covering potential bugs or edge cases, clean-code improvements, and time/space complexity.
- **Dual-Mode Backend & Proxy Isolation:**
  - Switches between `local` (LM Studio or local OpenAI-compatible servers) and `api` (Cerebras or compatible cloud endpoints).
  - Bypasses system proxies (`trust_env = False`) in `local` mode to avoid localhost connection errors, while supporting custom `HTTP_PROXY` and `HTTPS_PROXY` values in `api` mode.
- **Interactive Streamlit Interface:**
  - Displays basic file metrics (lines, functions, classes) and a code preview.
  - Exposes `Temperature`, `Max Tokens`, custom prompt instructions, and custom output naming.
  - Supports downloading individual files or a combined `.zip` archive of generated outputs.

---

## Self-Healing Test Loop

```text
Python File ──► LLM generates pytest suite ──► Run pytest locally
                                                     │
                        ┌──── Pass ◄─────────────────┴─────────────────► Fail
                        ▼                                                 │
             Save verified tests                      Feed traceback + code back to LLM
                                                                          │
                                                         Retry (up to 2 auto-fix attempts)
```

---

## Project Structure

```text
Docupilot/
├── app.py                   # Streamlit web interface
├── Docupilot.py             # Core engine (LLM client, self-healing loop, CLI)
├── style.css                # Custom styling, Inter/Vazirmatn fonts, RTL rules
├── requirements.txt         # Python dependencies
├── run.bat                  # Windows startup script
├── .env.example             # Environment variables template
├── .streamlit/
│   └── config.toml          # Streamlit configuration
└── examples/
    └── calculator.py        # Sample Python file for testing
```

---

## Installation & Configuration

### 1. Clone the repository
```bash
git clone https://github.com/Amir4b/Docupilot.git
cd Docupilot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure `.env`
Create `.env` from `.env.example` and set your configuration values:
```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `MODE` | `local` | Default backend mode: `local` or `api` |
| `API_KEY` | — | API key for cloud provider (required in `api` mode) |
| `API_BASE_URL` | `https://api.cerebras.ai/v1/chat/completions` | Cloud OpenAI-compatible chat completions endpoint |
| `API_MODEL` | `qwen-3.8-27b` | Cloud model identifier |
| `LOCAL_BASE_URL` | `http://localhost:1234/v1/chat/completions` | Local inference server URL (LM Studio / Ollama) |
| `LOCAL_MODEL` | *(empty)* | Local model identifier (optional for LM Studio) |
| `LOCAL_API_KEY` | *(empty)* | Optional bearer token for local server |
| `REQUEST_TIMEOUT` | `120` | Request timeout in seconds |
| `REASONING_EFFORT` | `none` | Reasoning effort option for Qwen / GPT-OSS models in `api` mode |
| `USE_SYSTEM_PROXY` | `true` | Set to `false` to ignore OS proxy settings in `api` mode |
| `HTTP_PROXY` / `HTTPS_PROXY` | — | Optional explicit proxy URLs for `api` mode |

---

## Usage

### Streamlit Web UI
```bash
streamlit run app.py
```
On Windows, you can also run `run.bat`.

1. Upload a `.py` file (for example, `examples/calculator.py`).
2. Select **Mode** (`local` or `api`), **Doc Language** (`en` or `fa`), and generation settings in the sidebar.
3. Click **Generate** to create documentation, unit tests, and a code review.
4. Inspect outputs in the tabs or download all generated files as a `.zip` archive.

### Command Line (CLI)
```bash
# Use MODE from .env (English output by default)
python Docupilot.py examples/calculator.py

# Explicitly select mode and documentation language
python Docupilot.py examples/calculator.py --mode api --lang fa
```

Generated files are saved under `<module_name>_output/`:
- `README_<name>.md`
- `test_<module>.py`
- `REVIEW_<name>.md` *(via Web UI)*

---

## License

This project is open-source and available under the [MIT License](LICENSE).