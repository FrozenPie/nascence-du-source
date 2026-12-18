"""Render docs/System_Overview.md to docs/System_Overview.html (J-4667).

Minimal, dependency-free converter for the constructs the overview uses: headings, paragraphs, pipe
tables, ordered/unordered lists, rules, bold, italic, inline code. Same dark palette as the August page.
Usage: python scripts/build_system_overview_html.py
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "System_Overview.md"
OUT = ROOT / "docs" / "System_Overview.html"

CSS = """:root{--bg:#0b0b12;--panel:#13131d;--ink:#e8e8f0;--dim:#9a9ab0;--line:#26263a;--cyan:#22d3ee;--teal:#2dd4bf}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:15px/1.65 "Segoe UI",system-ui,sans-serif;margin:0;padding:0 0 80px}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
h1{font-size:38px;margin:40px 0 6px}
h2{font-size:24px;margin:48px 0 8px;border-bottom:1px solid var(--line);padding-bottom:8px}
h3{font-size:17px;margin:26px 0 6px;color:var(--cyan)}
p,li{max-width:900px}
em{color:var(--dim)}
code{background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:1px 5px;font-size:13px}
table{border-collapse:collapse;margin:16px 0;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{background:var(--panel)}
hr{border:0;border-top:1px solid var(--line);margin:30px 0}
"""

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", t)
    return t

def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

def render(md):
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        m = re.match(r"(#{1,3}) (.*)", ln)
        if m:
            n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); i += 1; continue
        if re.fullmatch(r"-{3,}", ln.strip()):
            out.append("<hr>"); i += 1; continue
        if ln.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i]); i += 1
            head = cells(rows[0]); body = [cells(r) for r in rows[2:]]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            for r in body:
                t += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
            out.append(t + "</tbody></table>"); continue
        m = re.match(r"(\s*)([-*]|\d+\.) (.*)", ln)
        if m:
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            items = []
            while i < len(lines):
                mm = re.match(r"(\s*)([-*]|\d+\.) (.*)", lines[i])
                if mm:
                    items.append(mm.group(3)); i += 1
                elif lines[i].startswith("   ") and items and lines[i].strip():
                    items[-1] += " " + lines[i].strip(); i += 1
                else:
                    break
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,3} |\s*([-*]|\d+\.) |\||-{3,}$)", lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append("<p>" + inline(" ".join(para)) + "</p>")
    return "\n".join(out)

def main():
    md = SRC.read_text(encoding="utf-8")
    title = re.match(r"# (.*)", md).group(1)
    page = (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f"<title>{html.escape(title)} (Build 3.0)</title>\n<style>\n{CSS}</style>\n</head>\n"
            f'<body>\n<div class="wrap">\n{render(md)}\n</div>\n</body>\n</html>\n')
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} ({len(page)} bytes)")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
