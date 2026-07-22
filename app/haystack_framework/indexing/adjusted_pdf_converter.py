from pathlib import Path
from typing import Any, Dict, List, Optional

import fitz
from haystack import Document
from haystack.nodes import BaseConverter


class AdjustedPdfConverter(BaseConverter):
    document_name: str = ""

    def convert(self, file_path: Path, meta: Optional[Dict[str, Any]], remove_numeric_tables: Optional[bool] = None,
                valid_languages: Optional[List[str]] = None, encoding: Optional[str] = "UTF-8",
                id_hash_keys: Optional[List[str]] = None) -> List[Document]:
        pages = []
        with fitz.open(file_path) as document:
            for i in range(document.page_count):
                page_text = document.load_page(i).get_text().replace('\n', ' ')
                page_document = Document(content=page_text,
                                         meta={"name": self.document_name, "page": str(i + 1).zfill(3)})
                pages.append(page_document)
        return pages

    def set_document_name(self, new_name: str):
        self.document_name = new_name
