from docling.document_converter import DocumentConverter
from pathlib import Path
import json

def extract_elements(filepath: str):
    """Extract structured elements from a document using Docling."""
    converter = DocumentConverter()
    result = converter.convert(filepath)
    doc = result.document
    
    elements = []
    for item, level in doc.iterate_items():
        content = item.text if hasattr(item, 'text') else str(item)
        page = getattr(item, 'page_no', None) or 1
        source_loc = f"page:{page}"
        el_type = type(item).__name__
        elements.append({
            "type": el_type,
            "content": content,
            "page": page,
            "source_location": source_loc
        })
    return elements
