import base64
import io
import os
import time
import zipfile
import streamlit as st
from Docupilot import CodeDocGenerator, load_env_file

st.set_page_config(page_title="Docupilot Studio", page_icon="assets/logo.jpg", layout="wide")

base_dir = os.path.dirname(os.path.abspath(__file__))
load_env_file(os.path.join(base_dir, ".env"))
default_mode = os.getenv("MODE", "local").lower()

logo_path = os.path.join(base_dir, "assets", "logo.jpg")
logo_b64 = ""
if os.path.isfile(logo_path):
    st.logo("assets/logo.jpg")
    with open(logo_path, "rb") as f:
        logo_b64 = base64.b64encode(f.read()).decode("ascii")

css_path = os.path.join(base_dir, "style.css")
if os.path.isfile(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ========== Landing Header ==========
logo_html = (
    f'<img class="hero-logo" src="data:image/jpeg;base64,{logo_b64}" alt="Docupilot Logo">'
    if logo_b64 else ""
)
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-header">
        {logo_html}
        <h1>Docupilot Studio</h1>
    </div>
    <p>Upload a Python file to generate documentation, self-healing tests, and a code review.</p>
    <div>
        <span class="badge">Markdown Docs</span>
        <span class="badge">Self-Healing Tests</span>
        <span class="badge">AI Code Review</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ========== Sidebar ==========
with st.sidebar:
    st.header(":material/tune: Settings")
    mode = st.radio("Mode", ["local", "api"], index=1 if default_mode == "api" else 0)
    st.divider()
    lang = st.radio("Doc Language", ["en", "fa"])
    test_fw = "pytest"
    st.divider()
    st.subheader(":material/psychology: AI Parameters")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.1, step=0.05,
                            help="Lower = more deterministic | Higher = more creative")
    max_tokens  = st.slider("Max Tokens", 512, 8192, 4096, step=256,
                            help="Increase for larger Python files")
    st.divider()
    st.subheader(":material/edit_note: Custom Options")
    custom_prompt = st.text_area("Custom instruction",
                                  placeholder="e.g., Keep explanations concise",
                                  height=80)
    out_name = st.text_input("Output file name (without extension)")

# ========== File Upload ==========
uploaded_file = st.file_uploader("Choose a Python file", type=["py"])

# ========== File Stats + Preview ==========
raw_code = ""
if uploaded_file:
    raw_code = uploaded_file.read().decode("utf-8")
    uploaded_file.seek(0)

    lines = raw_code.splitlines()
    c1, c2, c3 = st.columns(3)
    c1.metric("Lines",     len(lines))
    c2.metric("Functions", sum(1 for l in lines if l.strip().startswith("def ")))
    c3.metric("Classes",   sum(1 for l in lines if l.strip().startswith("class ")))

    with st.expander("Preview uploaded file", icon=":material/visibility:"):
        st.code(raw_code, language="python")

def show_markdown(text, key, lang):
    if lang == "fa":
        with st.container(key=key):
            st.markdown(text)
    else:
        st.markdown(text)

# ========== Generate ==========
if uploaded_file and st.button("Generate", icon=":material/auto_awesome:", type="primary", use_container_width=True):
    tool        = CodeDocGenerator(mode=mode)
    module_name = os.path.splitext(uploaded_file.name)[0]
    final_name  = out_name.strip() or module_name
    output_dir  = os.path.join(tool.base_dir, f"{module_name}_output")
    os.makedirs(output_dir, exist_ok=True)

    save_path = os.path.join(tool.base_dir, uploaded_file.name)
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(raw_code)
    code = raw_code

    doc_path  = os.path.join(output_dir, f"README_{final_name}.md")
    test_path = os.path.join(output_dir, f"test_{uploaded_file.name}")

    # ========== Progress + Self-Healing Loop ==========
    start_time = time.time()
    with st.status("Working with AI...", expanded=True) as status:

        st.write("Generating documentation...")
        doc = tool.generate_doc(code, lang=lang, custom_prompt=custom_prompt,
                                temperature=temperature, max_tokens=max_tokens)
        if not doc:
            status.update(label="Failed", state="error")
            st.error(tool.last_error)
            st.stop()
        st.write("Documentation ready.")

        st.write(f"Generating & verifying {test_fw} tests...")
        passed, attempts, test_out, full_test = tool.generate_tests(
            module_name, code, test_path, tool.base_dir,
            test_fw=test_fw, temperature=temperature, max_tokens=max_tokens,
            on_step=st.write
        )
        if not full_test:
            status.update(label="Failed", state="error")
            st.error(tool.last_error)
            st.stop()

        if passed:
            st.write(f"Tests passed (attempt {attempts}).")
        else:
            st.write(f"Tests still failing after {attempts} attempts.")

        st.write("Reviewing code...")
        review = tool.generate_review(code, lang=lang, temperature=temperature, max_tokens=max_tokens)
        if not review:
            review = "Could not generate code review."
        else:
            st.write("Code review ready.")

        elapsed = time.time() - start_time
        final_label = f"All done & tests passed ({elapsed:.1f}s)" if passed else f"Done - tests need review ({elapsed:.1f}s)"
        status.update(label=final_label, state="complete")

    review_path = os.path.join(output_dir, f"REVIEW_{final_name}.md")
    with open(doc_path, "w", encoding="utf-8") as f:
        f.write(doc)
    with open(review_path, "w", encoding="utf-8") as f:
        f.write(review)

    st.toast(f"Completed in {elapsed:.1f}s!", icon=":material/check_circle:")

    # ذخیره نتیجه در session_state تا با کلیک روی دانلود نپره
    st.session_state["result"] = {
        "doc": doc,
        "full_test": full_test,
        "review": review,
        "passed": passed,
        "attempts": attempts,
        "test_out": test_out,
        "final_name": final_name,
        "file_name": uploaded_file.name,
        "lang": lang,
    }

# ========== نمایش خروجی از session_state ==========
if "result" in st.session_state:
    r = st.session_state["result"]

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w") as zf:
        zf.writestr(f"README_{r['final_name']}.md", r["doc"])
        zf.writestr(f"test_{r['file_name']}", r["full_test"])
        zf.writestr(f"REVIEW_{r['final_name']}.md", r["review"])
    st.download_button("Download All (.zip)", zip_buf.getvalue(),
                       icon=":material/folder_zip:",
                       file_name=f"{r['final_name']}_outputs.zip",
                       mime="application/zip", type="primary", use_container_width=True)

    tab1, tab2, tab3 = st.tabs([
        ":material/description: Documentation",
        ":material/science: Unit Tests",
        ":material/rate_review: Code Review",
    ])
    with tab1:
        st.download_button("Download README", r["doc"], icon=":material/download:",
                           file_name=f"README_{r['final_name']}.md", mime="text/markdown")
        show_markdown(r["doc"], "rtl_doc", r["lang"])
    with tab2:
        st.download_button("Download Tests", r["full_test"], icon=":material/download:",
                           file_name=f"test_{r['file_name']}", mime="text/x-python")
        if r["passed"]:
            st.success(f"All tests passed on attempt {r['attempts']}.", icon=":material/check_circle:")
        else:
            st.warning("Tests failed after auto-fix attempts:", icon=":material/warning:")
        st.code(r["test_out"], language="text")
        st.code(r["full_test"], language="python")
    with tab3:
        st.download_button("Download Review", r["review"], icon=":material/download:",
                           file_name=f"REVIEW_{r['final_name']}.md", mime="text/markdown")
        show_markdown(r["review"], "rtl_review", r["lang"])
