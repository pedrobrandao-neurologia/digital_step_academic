#!/usr/bin/env python3
"""Barra valores arbitrários fora de tokens.css. Só biblioteca padrão.
Uso: python3 lint_tokens.py <arquivo-ou-pasta> [...] [--tokens caminho/tokens.css]
Saída: 0 sem erros, 1 com erros, 2 uso incorreto.
Exceção pontual: /* design-ok: motivo */ na mesma linha (é listada no relatório)."""
import re, sys, argparse
from pathlib import Path

BREAKPOINTS = {'20rem', '42rem', '66rem', '82rem', '99rem'}
IGNORAR = {'node_modules', 'dist', 'vendor'}
EXT = {'.css', '.html', '.htm', '.js', '.mjs', '.jsx', '.ts', '.tsx', '.vue', '.svelte'}
UNID = r'(?:px|rem|em|pt|pc|cm|mm|in|ch|ex|lh|rlh|q)'
LITERAL = re.compile(r'(?<![\w#.-])[-+]?(\d*\.?\d+)' + UNID + r'\b', re.I)
VIEWPORT = re.compile(r'(?<![\w#.-])[-+]?(\d*\.?\d+)(?:[sld]?v(?:w|h|min|max|i|b)|cq\w+)\b', re.I)
COR = re.compile(r'#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|oklch|oklab|lab|lch)\(', re.I)
NOMES = re.compile(r'(?<![\w-])(?:white|black|red|green|blue|gray|grey|orange|yellow|purple|pink|brown|navy|teal|silver|gold|crimson|tomato)(?![\w-])', re.I)
PROP_COR = re.compile(r'color|background|border|outline|shadow|fill|stroke')
DIM = re.compile(r'^(?:min-|max-)?(?:width|height|inline-size|block-size)$')
ESPACO = re.compile(r'^(?:margin|padding|gap|row-gap|column-gap|scroll-margin|scroll-padding)')
ESTRANGEIRO = re.compile(r'--(?:md-(?:sys|ref|comp)|ds-|ant-|cds-|spacing(?:HorizontalXX|Vertical|Horizontal)|bs-|tw-)')
GLOBAIS = {'inherit', 'initial', 'unset', 'revert', 'revert-layer'}

def limpar(css):
    return re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m[0]), css, flags=re.S)

def tokens_css(css):
    """Gera ('decl', texto, pos) e ('sel', texto, pos), respeitando aspas e parênteses."""
    ini, par, asp, i = 0, 0, None, 0
    while i < len(css):
        c = css[i]
        if asp:
            if c == '\\': i += 1
            elif c == asp: asp = None
        elif c in '"\'': asp = c
        elif c == '(': par += 1
        elif c == ')': par = max(0, par - 1)
        elif par == 0 and c in '{};':
            t = css[ini:i]
            if t.strip():
                yield ('sel' if c == '{' or t.strip().startswith('@') else 'decl', t.strip(), ini + len(t) - len(t.lstrip()))
            ini = i + 1
        i += 1
    if css[ini:].strip(): yield ('decl', css[ini:].strip(), ini)

def checar_decl(prop, val, definidos):
    prop = prop.strip().lower() if not prop.strip().startswith('--') else prop.strip()
    v = re.sub(r'!\s*important', '', val).strip()
    sem_texto = re.sub(r'url\([^)]*\)|"[^"]*"|\'[^\']*\'', '', v)
    if prop.startswith('--') and prop in definidos:
        yield f'redefine o token {prop} fora de tokens.css'
    if ESTRANGEIRO.search(prop + ' ' + v): yield 'token de outro sistema de design'
    for m in re.finditer(r'var\(\s*(--[\w-]+)', v):
        n = m[1]
        if n not in definidos and n not in LOCAIS and not ESTRANGEIRO.search(n): yield f'token inexistente: {n}'
    for m in LITERAL.finditer(sem_texto):
        if float(m[1]) != 0: yield f'medida literal {m[0]}'
    if not DIM.match(prop) and not prop.startswith('--'):
        for m in VIEWPORT.finditer(sem_texto):
            if float(m[1]) != 0: yield f'medida de viewport {m[0]} fora de largura/altura'
    if ESPACO.match(prop) and re.search(r'\d%', sem_texto): yield 'espaçamento em porcentagem'
    if 'radius' in prop and v not in GLOBAIS:
        if not re.fullmatch(r'(?:var\(--radius-[\w]+\)|0|/|\s)+', v): yield 'raio fora de --radius-*'
    if prop == 'font' and v not in GLOBAIS and not re.fullmatch(r'var\(--type-[\w-]+\)', v): yield 'font deve ser var(--type-*)'
    if prop in {'font-size', 'line-height', 'font-weight', 'font-family'} and v not in GLOBAIS: yield f'{prop} solto; use font:var(--type-*)'
    if prop == 'letter-spacing' and v not in GLOBAIS and not re.fullmatch(r'var\(--tracking-[\w-]+\)', v): yield 'letter-spacing deve ser var(--tracking-*)'
    if COR.search(sem_texto): yield 'cor literal'
    elif (PROP_COR.search(prop) or prop.startswith('--')) and NOMES.search(re.sub(r'var\([^)]*\)', '', sem_texto)): yield 'cor nomeada'

def checar_media(sel):
    if re.match(r'@(?:media|container|custom-media)', sel):
        for m in LITERAL.finditer(sel):
            if m[0] not in BREAKPOINTS: yield f'breakpoint fora da escala: {m[0]}'
        if re.search(r'max-width', sel): yield 'max-width em @media; o sistema é mobile-first (min-width)'

def trechos(p, txt):
    """(css, deslocamento) de cada trecho de CSS no arquivo."""
    if p.suffix == '.css': return [(txt, 0)]
    out = [(m[1], m.start(1)) for m in re.finditer(r'<style\b[^>]*>(.*?)</style>', txt, re.S | re.I)]
    out += [(m[2], m.start(2)) for m in re.finditer(r'\bstyle\s*=\s*(["\'])(.*?)\1', txt, re.S | re.I)]
    return out

ap = argparse.ArgumentParser(); ap.add_argument('alvos', nargs='+'); ap.add_argument('--tokens')
a = ap.parse_args()
arqs = []
for alvo in map(Path, a.alvos):
    if not alvo.exists(): print(f'não encontrado: {alvo}'); sys.exit(2)
    if alvo.is_file(): arqs.append(alvo); continue
    arqs += [f for f in sorted(alvo.rglob('*')) if f.suffix in EXT and f.is_file()
             and not any(x in IGNORAR or x.startswith('.') for x in f.relative_to(alvo).parts)]
tk = Path(a.tokens) if a.tokens else None
if not tk:
    base = Path(a.alvos[0]).resolve(); base = base if base.is_dir() else base.parent
    tk = next((d / 'design/tokens.css' for d in [base, *base.parents] if (d / 'design/tokens.css').exists()), None)
if not tk or not tk.exists(): print('design/tokens.css não encontrado; use --tokens'); sys.exit(2)
arqs = [f for f in arqs if f.resolve() != tk.resolve()]
if not arqs: print('Nenhum arquivo de front-end para verificar.'); sys.exit(2)
definidos = set(re.findall(r'(--[\w-]+)\s*:', limpar(tk.read_text('utf-8'))))
textos = {f: f.read_text('utf-8', errors='replace') for f in arqs}
irmao = tk.parent / 'base.css'
fonte_locais = list(textos.values()) + ([irmao.read_text('utf-8')] if irmao.exists() else [])
LOCAIS = set()
for t in fonte_locais:
    LOCAIS |= set(re.findall(r'(--[\w-]+)\s*:', limpar(t))) | set(re.findall(r'@property\s+(--[\w-]+)', t)) | set(re.findall(r'setProperty\(\s*["\'`](--[\w-]+)', t))

erros, excecoes = [], []
def registrar(f, txt, pos, msg, trecho):
    n = txt.count('\n', 0, pos) + 1
    linha = txt.splitlines()[n - 1]
    ok = re.search(r'design-ok:\s*(\S.{7,}?)\s*(?:\*/|-->|$)', linha)
    if msg.startswith(('token', 'redefine')): ok = None  # exceção vale para medida, nunca para misturar sistemas
    (excecoes if ok else erros).append((f, n, msg, ok[1] if ok else trecho[:90]))
for f, txt in textos.items():
    for css, off in trechos(f, txt):
        for tipo, t, pos in tokens_css(limpar(css)):
            if tipo == 'sel':
                for m in checar_media(t): registrar(f, txt, off + pos, m, t)
            elif ':' in t:
                prop, val = t.split(':', 1)
                for m in dict.fromkeys(checar_decl(prop, val, definidos)): registrar(f, txt, off + pos, m, ' '.join(t.split()))
    if f.suffix != '.css':
        for m in re.finditer(r'\.style(?:\.([\w]+)|\[[^\]]+\])\s*=\s*([^;\n]+)', txt):
            if LITERAL.search(m[2]) or COR.search(m[2]): registrar(f, txt, m.start(), 'valor literal em .style no JavaScript', m[0])
        for m in re.finditer(r'setProperty\(([^;\n]+)', txt):
            if LITERAL.search(re.sub(r'\$\{[^}]*\}\w*', '', m[1])) or COR.search(m[1]): registrar(f, txt, m.start(), 'valor literal em setProperty', m[0])
        for m in re.finditer(r'\bstyle=\{\{(.*?)\}\}', txt, re.S):
            if LITERAL.search(m[1]) or COR.search(m[1]) or re.search(r':\s*\d{1,}', m[1]): registrar(f, txt, m.start(), 'valor literal em style do JSX', m[0])
        for m in re.finditer(r'(?:class|className)\s*=\s*["\'{`][^"\'`]*?([\w:-]+-\[[^\]]+\])', txt): registrar(f, txt, m.start(1), 'valor arbitrário do Tailwind', m[1])
for f, n, m, t in erros: print(f'ERRO {f}:{n}  {m}  →  {t}')
for f, n, m, t in excecoes: print(f'EXCEÇÃO {f}:{n}  {m}  (motivo: {t})')
print(f'{len(arqs)} arquivo(s), {len(erros)} erro(s), {len(excecoes)} exceção(ões).')
sys.exit(1 if erros else 0)
