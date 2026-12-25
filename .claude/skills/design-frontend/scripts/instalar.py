#!/usr/bin/env python3
"""Instala o sistema de design na raiz de um projeto, sem sobrescrever o que já existe.
Uso: python3 instalar.py <raiz-do-projeto> [--atualizar]
--atualizar substitui design/tokens.css, base.css e a cópia da skill (nunca DESIGN.md nem CLAUDE.md)."""
import shutil, sys
from pathlib import Path
SK = Path(__file__).resolve().parent.parent; A = SK / 'assets'
args = [x for x in sys.argv[1:] if not x.startswith('--')]; novo = '--atualizar' in sys.argv
if len(args) != 1 or not Path(args[0]).is_dir(): print(__doc__); sys.exit(2)
R = Path(args[0]).resolve()
def copiar(o, d, atualizavel):
    if d.exists() and not (novo and atualizavel): print(f'mantido  {d.relative_to(R)}'); return
    d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(o, d); print(f'gravado  {d.relative_to(R)}')
copiar(A / 'DESIGN.md', R / 'DESIGN.md', False)
for f in sorted((A / 'design').rglob('*')):
    if f.is_file(): copiar(f, R / 'design' / f.relative_to(A / 'design'), True)
dest = R / '.claude/skills' / SK.name
if dest.resolve() != SK:
    for f in sorted(SK.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts: 
            d = dest / f.relative_to(SK)
            if not d.exists() or novo: d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d)
    print(f'skill em {dest.relative_to(R)}')
MARCA = '<!-- design-frontend -->'
regra = f"""{MARCA}
## Front-end

Antes de criar ou alterar qualquer página, leia `DESIGN.md` e use a skill `design-frontend`.
Ao terminar, rode `lint_tokens.py` e `verificar_visual.py` (em `.claude/skills/design-frontend/scripts/`),
abra as capturas e corrija o que aparecer antes de entregar.
Valores literais de espaço, raio, fonte, dimensão e cor só existem em `design/tokens.css`.
"""
c = R / 'CLAUDE.md'; t = c.read_text('utf-8') if c.exists() else ''
if MARCA in t: print('mantido  CLAUDE.md')
else: c.write_text((t.rstrip() + '\n\n' if t.strip() else '') + regra, 'utf-8'); print('regra adicionada a CLAUDE.md')
g = R / '.gitignore'; t = g.read_text('utf-8') if g.exists() else ''
if 'verificacao-visual/' not in t: g.write_text((t.rstrip() + '\n' if t.strip() else '') + 'verificacao-visual/\n', 'utf-8')
