---
name: design-frontend
description: Sistema de design e verificação visual para front-end em HTML, CSS e JavaScript, baseado no IBM Carbon. Use sempre que for criar, alterar ou revisar qualquer página, tela, PWA, painel, formulário, landing page ou componente web, mesmo que o pedido não fale em design, e quando o usuário citar DESIGN.md, design tokens, grid, espaçamento, breakpoints, responsivo, "ficou desalinhado" ou "arruma o layout". Lê o DESIGN.md antes, proíbe valores arbitrários e, ao final, renderiza a página, tira capturas e corrige os problemas. Não use para slides, documentos ou figuras científicas.
---

# Design front-end

O objetivo é que toda página do projeto pareça do mesmo produto e que ninguém descubra um defeito
visual que uma captura de tela teria mostrado. Por isso o fluxo tem três partes: ler as regras,
construir só com tokens e olhar o resultado de fato.

`SKILL` abaixo é a pasta deste arquivo.

## 1. Antes de escrever código

1. Ache a raiz do projeto e leia `DESIGN.md` por inteiro.
2. Se não existir, instale: `python3 SKILL/scripts/instalar.py <raiz>`. O script cria `DESIGN.md`, `design/`,
   uma cópia da skill em `.claude/skills/` e a regra em `CLAUDE.md`, sem sobrescrever o que já existe.
3. Se o projeto já tem outro sistema de design (tokens próprios, Tailwind, Material, antd), não instale por cima.
   Mostre o conflito e pergunte se é para migrar ou manter. Dois sistemas juntos é o problema que esta skill evita.
4. Se a pessoa pedir outro sistema, ou o produto não for uma ferramenta web, leia `references/comparacao-sistemas.md`.

## 2. Construir

- Carregue `design/tokens.css` e depois `design/base.css`. Comece de `SKILL/assets/exemplo.html` se a página for nova.
- Use as classes prontas: `l-*` para layout, `t-*` para tipografia, `c-*` para componentes. CSS novo só quando nenhuma servir.
- Componente novo usa só `var(--token)`. Se faltar valor, escolha o token mais próximo; não crie token por conta própria.
- Em página existente, altere o que foi pedido e o que estiver quebrando a regra no mesmo trecho. Se o restante
  estiver fora do padrão, informe em vez de refazer a página inteira sem pedido.
- Em PWA, inclua `design/` na lista de cache do service worker e suba a versão do cache; sem isso o usuário vê o estilo antigo.
- Imagem médica, canvas e gráficos têm dimensão ditada pelo dado. O contêiner segue a grade; o conteúdo, não.

## 3. Verificar

```bash
python3 SKILL/scripts/lint_tokens.py <arquivos ou pasta>
python3 SKILL/scripts/verificar_visual.py <pagina.html ou URL local> --saida verificacao-visual
```

Repita o segundo comando para cada estado importante, com outra `--saida`: `--clicar '#salvar'` mostra o erro de
formulário, `--clicar '#menu'` mostra o menu aberto. `--esperar SELETOR` serve para conteúdo que carrega depois.

O script mede oito cenários, de 320 a 1584px, com tema escuro em 390 e 1312: rolagem lateral, texto cortado,
valores fora da escala, alvos de toque, alinhamento, sobreposição, ordem dos títulos, contraste, rótulos e erros de JavaScript.

**Depois abra as imagens com a ferramenta de leitura.** Zero erros não significa página boa: na criação desta skill
a medição passou limpa enquanto o texto do seletor estava 4px fora dos outros campos e uma coluna
da tabela sumia no celular. Olhe pelo menos 390 e 1312, claro e escuro, e pergunte:

- **Alinhamento:** os textos começam na mesma linha vertical, inclusive dentro de campos e botões? A borda direita fecha com a grade?
- **Espaço:** o grupo está mais junto do que os vizinhos? Há buraco ou aperto sem razão?
- **Hierarquia:** de olhos semicerrados, o primeiro elemento que salta é o mais importante?
- **Celular:** a informação essencial aparece sem rolar para o lado? O botão principal é fácil de alcançar?
- **Tema escuro:** bordas, etiquetas e estados continuam visíveis?

## 4. Corrigir

Corrija a causa, no componente ou no layout, e não a ocorrência com um ajuste local. Rode os dois scripts de novo e
reabra as capturas afetadas. Repita até não haver erros. Avisos pedem julgamento: corrija ou explique.
Se depois de três voltas o mesmo erro persistir, pare e diga o que o impede.

Não use `design-ok` para fazer o verificador passar. Ele existe para exceção técnica com motivo.

Se o Playwright faltar: `pip install playwright && python3 -m playwright install chromium`. Se não for possível
renderizar, diga claramente que a verificação visual não foi feita.

## 5. Entregar

Informe o que mudou, o resultado dos dois scripts, quantas capturas foram olhadas e o que ficou pendente.
Mostre a captura de celular e a de desktop.
