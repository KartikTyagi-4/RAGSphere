import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRV = os.path.join(ROOT, "rag", "agent_server.py")
IDX = os.path.join(ROOT, "rag", "static", "index.html")

def sub(path, pat, rep, label):
    txt = open(path, "r", encoding="utf-8").read()
    new = re.sub(pat, rep, txt, count=1)
    if new == txt:
        print(f"  skip {label}")
    else:
        open(path, "w", encoding="utf-8").write(new)
        print(f"  ok   {label}")

sub(SRV,
    r'\{"ok": True, "city": official_name\}',
    '{"ok": True, "city": official_name, "overview": overview}',
    "server weather response")

sub(IDX, r'/api/docs/add-wiki', '/api/wiki', "wiki endpoint")

sub(IDX,
    r"showToast\(`Weather for \$\{data\.city \|\| city\} added to context`\);",
    "var p=document.getElementById('weather-out');"
    "if(!p){p=document.createElement('pre');p.id='weather-out';"
    "p.style.cssText='white-space:pre-wrap;background:#1e293b;color:#e2e8f0;"
    "padding:16px;border-radius:8px;margin-top:16px;font-size:14px';"
    "document.querySelector('#page-tools .content').appendChild(p);}"
    "p.textContent=(data.city||city)+': '+(data.overview||'');"
    "showToast(`Weather for ${data.city || city} added to context`);",
    "weather output display")

print("Done. Restart serve.py and press Ctrl+F5 in browser.")
