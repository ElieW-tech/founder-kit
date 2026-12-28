"""Optional package checks for CI."""
from pathlib import Path
import tempfile
import sys
import json
from jsonschema import Draft202012Validator
from docx import Document
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/founder/scripts"))
from management import export
from validation import SCHEMA

Draft202012Validator.check_schema(SCHEMA)
validator=Draft202012Validator(SCHEMA)
for p in (ROOT/"examples").rglob("numbers.json"):
    validator.validate(json.loads(p.read_text()))
sample=json.loads((ROOT/"examples/product/numbers.json").read_text())
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp)
    export(sample,d/"a.xlsx")
    book=load_workbook(d/"a.xlsx",data_only=True)
    assert book.active["J15"].value==115000
    book.close()
    export(sample,d/"a.docx")
    assert len(Document(d/"a.docx").tables[0].rows)==13
    font=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if not font.is_file():
        import reportlab
        font=Path(reportlab.__file__).parent/"fonts/Vera.ttf"
    export(sample,d/"a.pdf",font)
    assert (d/"a.pdf").read_bytes().startswith(b"%PDF")
print("Schema and three export formats OK")
