# APP 5: Universal Content Reader, Analyzer & Knowledge Matcher (UCRAKM)

Local-first engine for reading documents, extracting structured elements with source locations, performing deterministic calculations, matching content, and generating evidence-backed results.

## Features (MVP)
- Document reading with Docling (PDF, DOCX, images, etc.) preserving structure
- Element storage in SQLite with source provenance (file, page, etc.)
- Deterministic math with SymPy
- Simple Streamlit UI for upload and query
- Export results with references

## Setup
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Run
```bash
streamlit run app/streamlit_app.py
```

## Project Structure
- `app/` - Core modules (reader, store, math, UI)
- `tests/` - Basic tests
- `data/` - Local database and uploads (gitignored)

## Next Steps
1. Add Whisper for audio/video
2. Integrate Qdrant for semantic matching
3. Connect to other APPs via shared folders / JSON exports

Built as part of the Universal Software Ecosystem.
