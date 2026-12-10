"""Generates a filled application form as a PDF (WeasyPrint shapes Hindi and Telugu correctly)."""
from __future__ import annotations

import html
from datetime import datetime

import segno

from .schemes import SCHEMES, scheme_docs, scheme_fields

CSS = """
@page { size: A4; margin: 18mm 16mm; @bottom-center { content: "Prepared with Sarkari Saathi · Page " counter(page); font-size: 8pt; color: #6b7280; } }
body { font-family: "Noto Sans", "Noto Sans Devanagari", "Noto Sans Telugu", sans-serif; font-size: 10.5pt; color: #111827; }
.head { border-bottom: 2px solid #0f766e; padding-bottom: 8px; margin-bottom: 14px; }
.head h1 { font-size: 16pt; margin: 0; color: #0f766e; }
.head p { margin: 2px 0 0; color: #4b5563; font-size: 9pt; }
.meta { display: flex; justify-content: space-between; background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 6px; padding: 8px 10px; margin-bottom: 14px; }
.meta b { font-size: 12pt; letter-spacing: .5px; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; border: 1px solid #d1d5db; padding: 7px 8px; vertical-align: top; }
th { width: 38%; background: #f9fafb; font-weight: 600; }
.en { color: #6b7280; font-size: 9pt; }
h2 { font-size: 11pt; margin: 16px 0 6px; color: #0f766e; }
.decl { font-size: 9pt; color: #374151; border: 1px dashed #9ca3af; padding: 8px; border-radius: 6px; }
.sign { margin-top: 28px; display: flex; justify-content: space-between; font-size: 9pt; }
.sign div { width: 45%; border-top: 1px solid #111827; padding-top: 4px; }
.qr { float: right; text-align: center; font-size: 7.5pt; color: #374151; margin: 0 0 6px 10px; }
.qr img { width: 30mm; height: 30mm; display: block; }
.steps { font-size: 9pt; background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 6px; padding: 6px 10px; }
.note { margin-top: 12px; font-size: 8.5pt; color: #92400e; background: #fffbeb; border: 1px solid #fcd34d; padding: 6px 8px; border-radius: 6px; }
"""


def _fmt(field_type: str, v: str) -> str:
    if not v:
        return "—"
    if field_type == "aadhaar":
        return f"XXXX XXXX {v[-4:]}"  # masked on the printout
    if field_type == "account":
        return "X" * (len(v) - 4) + v[-4:]
    if field_type == "date":
        try:
            return datetime.strptime(v, "%Y-%m-%d").strftime("%d %b %Y")
        except ValueError:
            return v
    return v


def render_html(app: dict, base_url: str = "") -> str:
    lang = app.get("lang", "hi")
    data = app["data"]
    scheme = SCHEMES.get(app["scheme"], {}).get("name", {})
    rows = []
    for f in scheme_fields(app['scheme']):
        v = data.get(f["id"], {}) or {}
        val, val_en = v.get("value", ""), v.get("value_en") or ""
        shown = html.escape(_fmt(f["type"], val))
        extra = f'<div class="en">{html.escape(val_en)}</div>' if val_en and val_en != val else ""
        label = html.escape(f["label"]["en"])
        if lang != "en":
            label += f'<div class="en">{html.escape(f["label"][lang])}</div>'
        rows.append(f"<tr><th>{label}</th><td>{shown}{extra}</td></tr>")
    docs = []
    for d in scheme_docs(app['scheme']):
        ok = d["id"] in app.get("docs", [])
        docs.append(f"<tr><th>{html.escape(d['label']['en'])}</th><td>{'Attached ✓' if ok else 'To be submitted at office'}</td></tr>")
    created = datetime.fromtimestamp(app["created"]).strftime("%d %b %Y, %I:%M %p")
    op_url = f"{base_url.rstrip('/')}/operator?id={app['id']}"
    qr = segno.make(op_url, error="m").png_data_uri(scale=6, border=1)
    channel = {"phone": "Phone call", "web": "Web / smartphone", "sim": "Phone call (simulator)"}.get(app.get("channel") or "web", "Web")
    title = f"Application for {scheme.get('en', 'Scheme')}"
    if lang != "en":
        title += f" · {scheme.get(lang, '')}"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="head"><h1>{html.escape(title)}</h1>
<p>State Social Welfare Department · Prepared by voice with Sarkari Saathi</p></div>
<div class="qr"><img src="{qr}" alt="QR"><div>MeeSeva / CSC operator:<br>scan to open this application</div></div>
<div class="meta"><span>Application no.<br><b>{app['id']}</b></span><span>Prepared<br><b>{created}</b></span>
<span>Language · channel<br><b>{ {'hi': 'Hindi', 'te': 'Telugu', 'en': 'English'}.get(lang, lang)} · {channel}</b></span></div>
<div class="steps"><b>Next step:</b> take this number (or this page) and the original documents to a MeeSeva / CSC centre.
The operator checks the documents and files the application on the official portal. No fee is payable to any agent.</div>
<h2>1. Applicant details</h2><table>{''.join(rows)}</table>
<h2>2. Documents</h2><table>{''.join(docs)}</table>
<h2>3. Declaration</h2>
<div class="decl">Every detail above was read back to the applicant aloud in their language and confirmed before it was saved.
The applicant agreed to share these details with the MeeSeva / CSC operator for this application only.
I declare that the information given is true to the best of my knowledge.</div>
<div class="sign"><div>Applicant's signature / thumb impression</div><div>Verifying officer</div></div>
<div class="note">Prototype output. Sarkari Saathi keeps only the last four Aadhaar digits; the operator verifies the full number from the original card. Bank numbers are masked on this printout. Formats vary by state; this layout follows the common fields of state pension forms.</div>
</body></html>"""


def render_pdf(app: dict, base_url: str = "") -> bytes:
    from weasyprint import HTML  # imported lazily so tests run without system libs

    return HTML(string=render_html(app, base_url)).write_pdf()
