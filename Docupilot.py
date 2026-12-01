import argparse
import os
import subprocess
import sys
import requests


def load_env_file(env_path):
    """Read KEY=VALUE pairs from .env into os.environ."""
    if not os.path.isfile(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip().strip('"').strip("'")


class CodeDocGenerator:
    """Generates Markdown docs and unit tests using a local or cloud AI API."""

    def __init__(self, mode=None, port=1234):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        load_env_file(os.path.join(self.base_dir, ".env"))

        self.mode = (mode or os.getenv("MODE", "local")).strip().lower()
        self.last_error = None
        self.timeout = int(os.getenv("REQUEST_TIMEOUT", "120"))

        # Choose endpoint, key, and model based on mode
        if self.mode == "api":
            self.api_url = os.getenv("API_BASE_URL", "https://api.cerebras.ai/v1/chat/completions")
            self.api_key = os.getenv("API_KEY", "")
            self.model = os.getenv("API_MODEL", "qwen-3.8-27b")
        else:
            self.api_url = os.getenv("LOCAL_BASE_URL", f"http://localhost:{port}/v1/chat/completions")
            self.api_key = os.getenv("LOCAL_API_KEY", "")
            self.model = os.getenv("LOCAL_MODEL", "")

        # Optional proxy settings from .env (only used in api mode)
        self.use_system_proxy = os.getenv("USE_SYSTEM_PROXY", "true").lower() != "false"
        self.proxies = {}
        if self.mode == "api":
            if os.getenv("HTTP_PROXY"):
                self.proxies["http"] = os.getenv("HTTP_PROXY")
            if os.getenv("HTTPS_PROXY"):
                self.proxies["https"] = os.getenv("HTTPS_PROXY")

    def ask_ai(self, prompt, temperature=None, max_tokens=None):
        """Send a prompt to the AI server and return the text response."""
        self.last_error = None

        if self.mode == "api" and not self.api_key:
            self.last_error = "Error: API_KEY is missing in .env for 'api' mode."
            print(self.last_error)
            return None

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "OpenAI/Python",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature if temperature is not None else 0.1,
            "max_tokens": max_tokens if max_tokens is not None else 4096,
        }
        if self.model:
            payload["model"] = self.model
        if self.mode == "api" and ("qwen" in self.model.lower() or "gpt-oss" in self.model.lower()):
            payload["reasoning_effort"] = os.getenv("REASONING_EFFORT", "none")

        try:
            session = requests.Session()
            if self.mode == "local" or self.proxies or not self.use_system_proxy:
                session.trust_env = False

            res = session.post(
                self.api_url,
                headers=headers,
                json=payload,
                proxies=self.proxies or None,
                timeout=self.timeout,
            )
            res.raise_for_status()
            return res.json()["choices"][0]["message"]["content"]

        except requests.exceptions.Timeout:
            self.last_error = f"Timeout Error: Server did not respond within {self.timeout}s."
        except requests.exceptions.ConnectionError as e:
            self.last_error = f"Connection Error: Could not reach {self.api_url}. ({e})"
        except requests.exceptions.HTTPError as e:
            self.last_error = f"API HTTP Error ({e.response.status_code}): {e.response.text[:200]}"
        except Exception as e:
            self.last_error = f"AI Error: {e}"

        print(self.last_error)
        return None

    def extract_code(self, text):
        """Extract Python code from ``` code blocks."""
        lines = text.splitlines()
        result = []
        inside = False

        for line in lines:
            if line.strip().startswith("```"):
                if not inside:
                    inside = True
                else:
                    break
            elif inside:
                result.append(line)

        return "\n".join(result) if result else text

    def generate_doc(self, code, lang="en", custom_prompt="", temperature=None, max_tokens=None):
        """Generate Markdown documentation for Python code."""
        lang_note = "in Persian (Farsi)" if lang == "fa" else "in English"
        extra = f"\n\nExtra instruction: {custom_prompt.strip()}" if custom_prompt and custom_prompt.strip() else ""
        doc = self.ask_ai(
            f"Write detailed Markdown documentation {lang_note} "
            f"(Overview, Functions, Usage Examples) for this Python code:\n\n{code}{extra}",
            temperature=temperature, max_tokens=max_tokens
        )
        return doc.strip() if doc else None

    def generate_review(self, code, lang="en", temperature=None, max_tokens=None):
        """Generate a concise Markdown code review (bugs, improvements, complexity)."""
        lang_note = "in Persian (Farsi)" if lang == "fa" else "in English"
        review = self.ask_ai(
            f"Do a concise, helpful Markdown code review {lang_note} for this Python code. "
            f"Cover: 1) Potential bugs or edge cases, 2) Code quality & clean-code tips, "
            f"3) Time/space complexity (if relevant):\n\n{code}",
            temperature=temperature, max_tokens=max_tokens
        )
        return review.strip() if review else None

    def run_test_file(self, test_path, test_fw="pytest"):
        """Run the generated test file and return (passed, output)."""
        if test_fw == "pytest":
            cmd = [sys.executable, "-m", "pytest", test_path, "-q"]
        else:
            cmd = [
                sys.executable, "-m", "unittest", "discover",
                "-s", os.path.dirname(test_path),
                "-p", os.path.basename(test_path),
            ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            output = (res.stdout + "\n" + res.stderr).strip()
            return res.returncode == 0, output
        except Exception as e:
            return False, str(e)

    def generate_tests(self, module_name, code, test_path, source_dir, test_fw="pytest",
                       temperature=None, max_tokens=None, max_retries=2, on_step=None):
        """Generate unit tests and auto-fix them if they fail (Self-Healing Loop)."""
        imports = "import os, sys, unittest" if test_fw == "unittest" else "import os, sys"
        header = (
            f"{imports}\n"
            f"sys.path.insert(0, {source_dir!r})\n"
            f"import {module_name}\n\n"
        )
        raw = self.ask_ai(
            f"Write Python {test_fw} tests for this. "
            f"Use 'import {module_name}' to import it. Return only Python code:\n\n{code}",
            temperature=temperature, max_tokens=max_tokens
        )
        if not raw:
            return False, 0, self.last_error or "AI error", ""

        test_code = self.extract_code(raw)
        full_test = header + test_code
        with open(test_path, "w", encoding="utf-8") as f:
            f.write(full_test)

        output = ""
        for attempt in range(1, max_retries + 2):
            if on_step:
                on_step(f"Running {test_fw} tests (attempt {attempt})...")
            passed, output = self.run_test_file(test_path, test_fw)
            if passed:
                return True, attempt, output, full_test

            if attempt <= max_retries:
                if on_step:
                    on_step(f"Tests failed, fixing with AI ({attempt}/{max_retries})...")
                fixed = self.ask_ai(
                    f"These Python {test_fw} tests failed. Fix the test code so all tests pass.\n\n"
                    f"Original code:\n{code}\n\nCurrent test code:\n{test_code}\n\n"
                    f"Error output:\n{output}\n\nReturn only the fixed Python test code:",
                    temperature=temperature, max_tokens=max_tokens
                )
                if not fixed:
                    break
                test_code = self.extract_code(fixed)
                full_test = header + test_code
                with open(test_path, "w", encoding="utf-8") as f:
                    f.write(full_test)

        return False, max_retries + 1, output, full_test

    def process_file(self, file_name, lang="en", test_fw="pytest", temperature=None, max_tokens=None, custom_prompt="", out_name=None):
        """Read a .py file and save generated Markdown docs and self-healed unit tests."""
        file_path = os.path.join(self.base_dir, file_name)
        if not os.path.isfile(file_path) or not file_name.endswith(".py"):
            self.last_error = "Error: Valid Python file not found!"
            print(self.last_error)
            return False

        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()

        module_name = os.path.splitext(os.path.basename(file_name))[0]
        final_name = out_name.strip() if out_name and out_name.strip() else module_name
        output_dir = os.path.join(self.base_dir, f"{module_name}_output")
        os.makedirs(output_dir, exist_ok=True)

        # Step 1: Generate Markdown documentation
        print(f"[{self.mode.upper()}] Generating documentation ({lang})...")
        doc = self.generate_doc(code, lang=lang, custom_prompt=custom_prompt,
                                temperature=temperature, max_tokens=max_tokens)
        if not doc:
            return False

        with open(os.path.join(output_dir, f"README_{final_name}.md"), "w", encoding="utf-8") as f:
            f.write(doc)
        print("Documentation saved!")

        # Step 2: Generate & self-heal unit tests
        print(f"[{self.mode.upper()}] Generating & testing ({test_fw})...")
        test_path = os.path.join(output_dir, f"test_{os.path.basename(file_name)}")
        passed, attempts, test_out, _ = self.generate_tests(
            module_name, code, test_path, os.path.dirname(os.path.abspath(file_path)),
            test_fw=test_fw, temperature=temperature, max_tokens=max_tokens,
            on_step=print
        )
        print(f"Tests saved! ({'PASSED' if passed else 'FAILED'} in {attempts} attempt(s))")
        if not passed:
            print(test_out)
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Doc & Test Generator")
    parser.add_argument("file", nargs="?", help="Python file name")
    parser.add_argument("--mode", choices=["local", "api"], default=None, help="Run mode: local or api")
    parser.add_argument("--lang", choices=["en", "fa"], default="en", help="Doc language: en or fa")
    args = parser.parse_args()

    tool = CodeDocGenerator(mode=args.mode)
    target = args.file or input("Enter Python file name: ").strip()
    if not tool.process_file(target, lang=args.lang):
        raise SystemExit(1)
