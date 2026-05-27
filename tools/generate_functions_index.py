#!/usr/bin/env python3
import os
import re
import html

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'biblioteca', 'front', 'funciones.html')

py_re = re.compile(r'^\s*def\s+([A-Za-z0-9_]+)\s*\(')
js_re = re.compile(r'^\s*(?:async\s+function|function)\s+([A-Za-z0-9_]+)\s*\(|^\s*(?:const|let|var)\s+([A-Za-z0-9_]+)\s*=\s*\(?[^=]*=>')

matches = {}

for dirpath, dirnames, filenames in os.walk(ROOT):
    # skip virtual envs and node_modules and .git
    if any(part in ('node_modules', '.git', '__pycache__', '.venv') for part in dirpath.split(os.sep)):
        continue
    for fn in filenames:
        if not fn.endswith(('.py', '.js', '.ts', '.jsx', '.tsx')):
            continue
        path = os.path.join(dirpath, fn)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f, start=1):
                    m = py_re.match(line)
                    if m:
                        name = m.group(1)
                        matches.setdefault(path, []).append((i, name, line.rstrip()))
                        continue
                    m2 = js_re.match(line)
                    if m2:
                        name = m2.group(1) or m2.group(2)
                        matches.setdefault(path, []).append((i, name, line.rstrip()))
        except Exception:
            # skip files we can't read
            continue

os.makedirs(os.path.dirname(OUT), exist_ok=True)

with open(OUT, 'w', encoding='utf-8') as out:
    out.write('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>Índice de funciones</title>\n<style>body{font-family:Inter,Segoe UI,Arial;margin:24px}h2{margin-top:1.2em}pre{background:#f6f8fa;padding:8px;border-radius:6px}</style>\n</head>\n<body>\n<h1>Índice de funciones</h1>\n<p>Generado automáticamente. Haz clic en una ruta para abrir el archivo localmente.</p>\n')
    for path in sorted(matches.keys()):
        rel = os.path.relpath(path, os.path.join(ROOT, 'biblioteca', 'front'))
        out.write(f'<h2>{html.escape(rel)}</h2>\n<ul>\n')
        for line_no, name, code in matches[path]:
            file_uri = 'file:///' + path.replace('\\', '/')
            out.write('<li>')
            out.write(f'<a href="{file_uri}">{html.escape(name)}</a> — ')
            out.write(f'<small>línea {line_no}</small>')
            out.write(f'<pre>{html.escape(code)}</pre>')
            out.write('</li>\n')
        out.write('</ul>\n')
    out.write('</body>\n</html>')

print('Generado:', OUT)
