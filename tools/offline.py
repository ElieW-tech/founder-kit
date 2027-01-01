"""Build one offline calculator with a hash-based CSP."""
from pathlib import Path
import hashlib
import base64
import re

ROOT=Path(__file__).resolve().parents[1]


def build():
    root=ROOT/"docs"
    page=(root/"index.html").read_text(encoding="utf-8")
    css=(root/"style.css").read_text(encoding="utf-8")
    def digest(text):
        return "'sha256-"+base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()+"'"
    scripts="\n".join((root/f).read_text(encoding="utf-8") for f in ("presets.js","engine.js","report.js","app.js"))
    assert "</script" not in scripts.lower()
    csp="default-src 'none'; connect-src https://www.cbr-xml-daily.ru; style-src "+digest(css)+"; script-src "+digest(scripts)+"; base-uri 'none'; form-action 'none'"
    page=re.sub('content="default-src [^"]+"','content="'+csp+'"',page)
    page=re.sub(r'<link rel="stylesheet" href="style[.]css[^"]*">',lambda _: '<style>'+css+'</style>',page)
    page=re.sub('<script defer src="[^"]+"></script>',"",page)
    page=page.replace("</body>","<script>"+scripts+"</script></body>")
    dest=ROOT/"downloads"/"founder-calculator.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(page.encode("utf-8"))
    return dest


if __name__=="__main__":
    print(build().name)
