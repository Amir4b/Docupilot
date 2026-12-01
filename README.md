# AI Doc & Test Generator

Generates `README_<module>.md` documentation and `test_<module>.py` unit tests for any Python file using an OpenAI-compatible endpoint. Supports both **local** models (LM Studio / Ollama) and **cloud APIs** (Cerebras by default).

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create `.env` from `.env.example` and add your Cerebras API key:
   ```bash
   copy .env.example .env
   ```

## Usage

### Streamlit UI
```bash
streamlit run app.py
```
Or double-click `run.bat`.

### CLI
```bash
# Use MODE from .env
python MdGenerationLite.py examples/calculator.py

# Explicitly switch mode
python MdGenerationLite.py examples/calculator.py --mode api
```

Outputs are saved in `<module>_output/`.
