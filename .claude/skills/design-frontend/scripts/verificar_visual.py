#!/usr/bin/env python3
"""Renderiza a página em Chromium, fotografa e mede alinhamento, espaço, hierarquia e uso no celular.
Uso: python3 verificar_visual.py <pagina.html | http://...> [--raiz pasta] [--saida pasta] [--clicar SELETOR] [--esperar SELETOR]
Requer: pip install playwright && python3 -m playwright install chromium
Saída: 0 sem erros, 1 com erros, 2 não foi possível renderizar."""
import argparse, functools, http.server, json, sys, threading
from pathlib import Path
from urllib.parse import quote
try: from playwright.sync_api import sync_playwright
except ImportError: print('Falta o Playwright: pip install playwright && python3 -m playwright install chromium'); sys.exit(2)

# nome, largura, altura, toque, tema
CENARIOS = [('320-minimo', 320, 640, True, 'light'), ('390-celular', 390, 844, True, 'light'), ('390-celular-escuro', 390, 844, True, 'dark'),
            ('672-tablet', 672, 960, True, 'light'), ('1056-notebook', 1056, 768, False, 'light'),
            ('1312-desktop', 1312, 820, False, 'light'), ('1312-desktop-escuro', 1312, 820, False, 'dark'), ('1584-amplo', 1584, 900, False, 'light')]

MEDIR = r"""(toque)=>{
const E=[],W=[],vw=document.documentElement.clientWidth,all=[...document.body.querySelectorAll('*')];
const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0&&(!e.checkVisibility||e.checkVisibility())};
const id=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).join('.'):'')+(e.textContent.trim()?' "'+e.textContent.trim().replace(/\s+/g,' ').slice(0,30)+'"':'');
const add=(a,t,e,d)=>a.push({tipo:t,onde:e?id(e):'página',detalhe:d});
const V=all.filter(e=>vis(e)&&!e.closest('svg,.u-sr-only'));
const rola=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){if(/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX))return true}return false};
const px=v=>{const m=/^(-?[\d.]+)px$/.exec(v);return m?+m[1]:null};
// 1. rolagem lateral e texto cortado
if(document.documentElement.scrollWidth>vw+1)add(E,'rolagem lateral',null,`${document.documentElement.scrollWidth}px em tela de ${vw}px`);
for(const e of V){const r=e.getBoundingClientRect();if((r.right>vw+1||r.left<-1)&&!rola(e)&&getComputedStyle(e).position!=='fixed')add(E,'sai da tela',e,`esquerda ${Math.round(r.left)}, direita ${Math.round(r.right)}`);
 const s=getComputedStyle(e);if(/hidden|clip/.test(s.overflow+s.overflowX+s.overflowY)&&e.textContent.trim()&&s.textOverflow!=='ellipsis'&&(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2))add(E,'texto cortado',e,`${e.scrollWidth}×${e.scrollHeight} em ${e.clientWidth}×${e.clientHeight}`)}
for(const e of V)if(/auto|scroll/.test(getComputedStyle(e).overflowX)&&e.scrollWidth>e.clientWidth+2)add(W,'conteúdo escondido na rolagem lateral',e,`${e.scrollWidth-e.clientWidth}px fora de vista; conferir se há coluna essencial ali`);
// 2. valores computados dentro da escala
const probe=document.createElement('div');document.body.append(probe);const root=getComputedStyle(document.documentElement);
const names=[...new Set([...document.styleSheets].flatMap(s=>{try{return[...s.cssRules]}catch{return[]}}).filter(r=>r.selectorText===':root').flatMap(r=>[...r.style]).filter(n=>n.startsWith('--')))];
const res=(p,re)=>new Set(names.filter(n=>re.test(n)).map(n=>{probe.style.cssText=`position:absolute;${p}:var(${n})`;return Math.round(px(getComputedStyle(probe)[p])*100)/100}));
const sp=res('width',/^--(space|border)-/),rad=res('border-top-left-radius',/^--radius-/);
const fs=new Set(names.filter(n=>/^--type-/.test(n)).map(n=>{probe.style.cssText=`font:var(${n})`;return px(getComputedStyle(probe).fontSize)}));probe.remove();
if(!sp.size||!fs.size)add(E,'tokens ausentes',null,'design/tokens.css não foi carregado');
else for(const e of V){const s=getComputedStyle(e);
 for(const p of['paddingTop','paddingRight','paddingBottom','paddingLeft','rowGap','columnGap']){const v=px(s[p]);if(v&&![...sp].some(x=>Math.abs(x-v)<.6))add(E,'espaço fora da escala',e,`${p} ${v}px`)}
 const b=px(s.borderTopLeftRadius);if(b&&b<1e5&&![...rad].some(x=>Math.abs(x-b)<.6))add(E,'raio fora da escala',e,`${b}px`);
 if([...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())){const f=px(s.fontSize);if(![...fs].some(x=>Math.abs(x-f)<.1))add(E,'fonte fora da escala',e,`${f}px`)}}
// 3. alvos de toque
const inter=V.filter(e=>e.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[tabindex="0"]'));
if(toque)for(const e of inter){if(e.matches('[tabindex="0"]:not(button,a,input,select,textarea,[role])'))continue;let r=e.getBoundingClientRect();
 if(e.matches('a')&&getComputedStyle(e).display==='inline'&&e.parentElement.textContent.trim().length>e.textContent.trim().length)continue;
 if(e.matches('input[type=checkbox],input[type=radio]')){const l=e.closest('label')||(e.id&&document.querySelector(`label[for="${CSS.escape(e.id)}"]`));if(l)r=l.getBoundingClientRect()}
 if(r.width<43.5||r.height<43.5)add(E,'alvo de toque menor que 44px',e,`${Math.round(r.width)}×${Math.round(r.height)}`);
 if(e.matches('input:not([type=checkbox],[type=radio],[type=range]),select,textarea')&&px(getComputedStyle(e).fontSize)<16)add(E,'fonte de campo abaixo de 16px (zoom no iOS)',e,getComputedStyle(e).fontSize)}
// 4. alinhamento: quase alinhado é erro de execução, não intenção
for(const p of [document.body,...V]){const k=[...p.children].filter(e=>vis(e)&&!/absolute|fixed/.test(getComputedStyle(e).position)&&!/^inline/.test(getComputedStyle(e).display)&&!e.closest('svg,table,.u-sr-only'));
 for(let i=1;i<k.length;i++){const a=k[i-1].getBoundingClientRect(),b=k[i].getBoundingClientRect();
  if(b.top>=a.bottom-1){const d=Math.abs(a.left-b.left);if(d>.6&&d<8)add(E,'borda esquerda quase alinhada',k[i],`diferença de ${d.toFixed(1)}px do irmão anterior`)}
  else if(getComputedStyle(p).alignItems!=='baseline'){const ta=Math.abs(a.top-b.top),mid=Math.abs((a.top+a.bottom-b.top-b.bottom)/2),bt=Math.abs(a.bottom-b.bottom);if(Math.min(ta,mid,bt)>.6&&Math.min(ta,mid,bt)<8)add(W,'linha quase alinhada',k[i],`topo ${ta.toFixed(1)}, centro ${mid.toFixed(1)}, base ${bt.toFixed(1)}px`)}}
 const c=k.filter(e=>e.matches('button,.c-btn,input:not([type=checkbox],[type=radio]),select'));for(let i=1;i<c.length;i++){const a=c[i-1].getBoundingClientRect(),b=c[i].getBoundingClientRect();if(Math.abs(a.top-b.top)<a.height&&Math.abs(a.height-b.height)>1)add(E,'controles vizinhos com alturas diferentes',c[i],`${a.height}px e ${b.height}px`)}}
for(let i=0;i<inter.length;i++)for(let j=i+1;j<inter.length;j++){const a=inter[i],b=inter[j];if(a.contains(b)||b.contains(a)||a.closest('label')?.contains(b)||rola(a)||rola(b)||a.closest('.c-header')||b.closest('.c-header'))continue;const r=a.getBoundingClientRect(),q=b.getBoundingClientRect();if(Math.min(r.right,q.right)-Math.max(r.left,q.left)>1&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>1)add(E,'controles sobrepostos',a,'com '+id(b))}
// 5. hierarquia
const H=V.filter(e=>/^H[1-6]$/.test(e.tagName)),n1=H.filter(e=>e.tagName==='H1').length;if(n1!==1)add(E,'hierarquia',null,`${n1} h1 visível(is); deve haver 1`);
H.forEach((h,i)=>{if(i&&+h.tagName[1]>+H[i-1].tagName[1]+1)add(E,'hierarquia',h,'pula nível de título')});
const mx={};H.forEach(h=>{const n=+h.tagName[1],f=px(getComputedStyle(h).fontSize);mx[n]=mx[n]||[f,f];mx[n]=[Math.min(mx[n][0],f),Math.max(mx[n][1],f)]});
Object.keys(mx).map(Number).sort().forEach((n,i,a)=>{if(i&&mx[n][1]>mx[a[i-1]][0])add(E,'hierarquia',null,`h${n} (${mx[n][1]}px) maior que h${a[i-1]} (${mx[a[i-1]][0]}px)`)});
const prim=V.filter(e=>e.matches('.c-btn')&&!/--(secondary|ghost|danger)/.test(e.className)).length;if(prim>1)add(W,'hierarquia',null,`${prim} botões primários visíveis; o usual é 1 por tela`);
// 6. linha de leitura e contraste
for(const e of V.filter(e=>e.matches('p,li,dd'))){const g=document.createRange();g.selectNodeContents(e);const n=new Set([...g.getClientRects()].map(r=>Math.round(r.top/6))).size,c=e.textContent.trim().length;if(n>1&&c/n>80)add(W,'linha de leitura longa',e,`cerca de ${Math.round(c/n)} caracteres`)}
const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});cv.canvas.width=cv.canvas.height=1;const rgba=c=>{cv.clearRect(0,0,1,1);cv.fillStyle=c;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;return[d[0],d[1],d[2],d[3]/255]};
const mix=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1),L=c=>{const f=c.slice(0,3).map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*f[0]+.7152*f[1]+.0722*f[2]};
for(const e of V){if(![...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||e.matches(':disabled,option'))continue;const cam=[];let img=false;for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);if(s.backgroundImage!=='none')img=true;const c=rgba(s.backgroundColor);cam.push(c);if(c[3]===1)break}
 if(img){add(W,'contraste não verificável',e,'há imagem ou gradiente no fundo; conferir na captura');continue}
 let bg=[255,255,255,1];for(const c of cam.reverse())bg=mix(c,bg);const s=getComputedStyle(e),fg=mix(rgba(s.color),bg),a=L(fg),b=L(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05),f=px(s.fontSize),min=f>=24||(f>=18.66&&+s.fontWeight>=700)?3:4.5;if(k<min)add(E,'contraste',e,`${k.toFixed(2)}:1, mínimo ${min}:1`)}
// 7. base
if(!document.documentElement.lang)add(E,'acessibilidade',null,'falta lang em <html>');if(!document.querySelector('meta[name=viewport]'))add(E,'acessibilidade',null,'falta meta viewport');
for(const e of V.filter(e=>e.matches('input,select,textarea')))if(!e.labels?.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby'))add(E,'acessibilidade',e,'campo sem rótulo');
for(const e of document.images)if(!e.hasAttribute('alt'))add(E,'acessibilidade',e,'imagem sem alt');
return{E,W}}"""

ap = argparse.ArgumentParser(); ap.add_argument('pagina'); ap.add_argument('--raiz'); ap.add_argument('--saida', default='verificacao-visual')
ap.add_argument('--clicar', action='append', default=[], help='seletor a clicar antes de medir (repetível)'); ap.add_argument('--esperar')
a = ap.parse_args(); out = Path(a.saida); out.mkdir(parents=True, exist_ok=True)
srv = None
if a.pagina.startswith(('http://', 'https://')): url = a.pagina
else:
    pg = Path(a.pagina).resolve()
    if not pg.is_file(): print(f'não encontrado: {pg}'); sys.exit(2)
    raiz = Path(a.raiz).resolve() if a.raiz else next((d for d in pg.parents if (d / 'design/tokens.css').exists()), pg.parent)
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(raiz)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}/{quote(pg.relative_to(raiz).as_posix())}'
rel, tot = {}, 0
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, w, h, toque, tema in CENARIOS:
            cx = b.new_context(viewport={'width': w, 'height': h}, has_touch=toque, is_mobile=toque, color_scheme=tema, device_scale_factor=1, reduced_motion='reduce', service_workers='block')
            g = cx.new_page(); falhas = []
            g.on('pageerror', lambda e: falhas.append(f'JavaScript: {e}'))
            g.on('console', lambda m: falhas.append(f'console: {m.text}') if m.type == 'error' and 'favicon' not in (m.location or {}).get('url', '') else None)
            g.on('requestfailed', lambda r: falhas.append(f'não carregou: {r.url}'))
            g.goto(url, wait_until='load', timeout=30000)
            if a.esperar: g.wait_for_selector(a.esperar, timeout=15000)
            for s in a.clicar: g.click(s, timeout=5000)
            g.evaluate('document.fonts.ready.then(()=>1)'); g.wait_for_timeout(150)
            r = g.evaluate(MEDIR, toque); r['E'] += [{'tipo': 'carregamento', 'onde': 'página', 'detalhe': f} for f in dict.fromkeys(falhas)]
            g.evaluate('scrollTo(0,0)')
            g.screenshot(path=str(out / f'{nome}.png'), full_page=True)
            rel[nome] = {'erros': r['E'], 'avisos': r['W']}; tot += len(r['E']); cx.close()
        b.close()
except Exception as e: print(f'Não foi possível renderizar: {e}'); sys.exit(2)
finally:
    if srv: srv.shutdown()
(out / 'relatorio.json').write_text(json.dumps(rel, ensure_ascii=False, indent=1), 'utf-8')
junto = {}
for nome, r in rel.items():
    for k, rot in (('erros', 'ERRO'), ('avisos', 'AVISO')):
        for x in r[k]: junto.setdefault((rot, x['tipo'], x['onde'], x['detalhe']), []).append(nome)
for (rot, t, o, d), n in sorted(junto.items(), key=lambda x: x[0][0], reverse=True): print(f'{rot} [{t}] {o}: {d}  ({", ".join(n)})')
print(f'{len(rel)} capturas em {out}/, {tot} erro(s). Abra as imagens: a medição não substitui o olhar.')
sys.exit(1 if tot else 0)
