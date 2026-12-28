import streamlit as st
from pathlib import Path
import tempfile
from reader import extract_elements
from store import init_db, add_document, add_element
from math_engine import calculate

st.title("APP 5: UCRAKM - Content Reader & Analyzer")

init_db()

uploaded_file = st.file_uploader("Upload a document (PDF, DOCX, etc.)", type=["pdf", "docx", "txt", "png", "jpg"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp:
        tmp.write(uploaded_file.getvalue())
        tmp_path = tmp.name
    
    st.success(f"Processing {uploaded_file.name}...")
    elements = extract_elements(tmp_path)
    
    doc_id = add_document(uploaded_file.name, uploaded_file.name, {"source": "upload"})
    for el in elements:
        add_element(doc_id, el["type"], el["content"], el["page"], el["source_location"])
    
    st.write(f"Extracted {len(elements)} elements. Stored with source locations.")
    st.json(elements[:5])  # preview

query = st.text_input("Ask a request (e.g. calculate 2+2 or find text)")
if st.button("Process") and query:
    if "calculate" in query.lower() or any(op in query for op in ["+", "-", "*", "/"]):
        # simple calc demo
        try:
            result = calculate(query.replace("calculate", "").strip())
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.write("Calculation result (deterministic):")
            st.json(result)
    else:
        st.info("Matching and advanced queries coming in next phases. Currently supports extraction + basic calc.")
