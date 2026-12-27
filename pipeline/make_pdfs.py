import re, html
from pathlib import Path
from playwright.sync_api import sync_playwright
def conv(t):
    out=[]; code=False; table=False
    for l in t.split("\n"):
        if l.startswith("```"): code=not code; out.append("<pre>" if code else "</pre>"); continue
        if code: out.append(html.escape(l)); continue
        e=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",html.escape(l))
        e=re.sub(r"\[(.+?)\]\(.+?\)",r"\1",e)
        if l.startswith("|"):
            if set(l)<=set("|- "): continue
            if not table: out.append("<table>"); table=True
            out.append("<tr>"+"".join(f"<td>{c.strip()}</td>" for c in e.strip("|").split("|"))+"</tr>"); continue
        if table: out.append("</table>"); table=False
        h=len(l)-len(l.lstrip("#"))
        if h: out.append(f"<h{h}>{e[h:].strip()}</h{h}>")
        elif re.match(r"(- |\d\. )",l): out.append(f"<p style='margin-left:16px'>{e}</p>")
        elif l.strip(): out.append(f"<p>{e}</p>")
    return "\n".join(out)
css="<meta charset='utf-8'><style>body{font:11px Arial;line-height:1.45}table{border-collapse:collapse;width:100%}td{border:1px solid #bbb;padding:3px 5px}pre{font-size:9px;background:#f4f4f4;padding:6px;white-space:pre-wrap}h1{font-size:17px}h2{font-size:14px}</style>"
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page()
    for n in ["CFO_MEMO","REPORT"]:
        g.set_content(css+conv(Path(f"docs/{n}.md").read_text()))
        g.pdf(path=f"docs/{n}.pdf",format="A4",margin={k:"14mm" for k in ["top","bottom","left","right"]})
