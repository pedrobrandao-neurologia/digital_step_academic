# Os seis sistemas, lado a lado

Leia ao reavaliar a escolha do sistema ou quando DESIGN.md não cobrir um caso.
Consulta em 25/12/2026. Valores do Carbon conferidos nos pacotes npm oficiais.

| | Apple HIG | Material 3 | Fluent 2 | Carbon | Atlassian | Ant Design |
|---|---|---|---|---|---|---|
| Unidade base | não informada na página de layout | não informada nas páginas lidas | 4 | 8 (com 2 e 4) | 8 | 8 |
| Escala (px) | — | — | 0 2 4 6 8 10 12 16 20 24 28 32 36 40 48 52 56 | 2 4 8 12 16 24 32 40 48 64 80 96 160 | 0 2 4 6 8 12 16 20 24 32 40 48 64 80 | 4 16 24 40 64 104 168… e 8 12 20 32 48 80 128… |
| Colunas | por classe de tamanho | painéis (1 a 3) | 12 | 4 / 8 / 16 | 2 / 6 / 12 | 24 |
| Calha | — | — | múltiplo de 4 | 32 (16 estreita) | 12 / 16 | fixa |
| Breakpoints (px) | compacto e regular | 600 840 1200 1600 | 320 480 640 1024 1366 1920 | 320 672 1056 1312 1584 | 480 768 1024 1440 1768 | telas de 1280 a 1920 |
| Toque | — | — | 44 web e iOS, 48 Android | altura 48 (lg) | — | — |
| Leitura | guia de largura legível | 40 a 60 caracteres | grade de coluna única | — | contêiner de 864 | — |

"—" significa que a página consultada não traz o dado, não que o sistema não o tenha.

## Quando trocar de sistema

- App nativo para iPhone, iPad ou Mac: Apple HIG.
- App Android ou produto voltado ao consumidor, com navegação por painéis: Material 3.
- Suplemento do Microsoft 365: Fluent 2.
- Extensão de Jira ou Confluence: Atlassian.
- Painel administrativo já feito em React com antd: Ant Design.
- Ferramenta web densa em dados, sem framework: Carbon (padrão desta skill).

Trocar significa substituir `design/tokens.css` inteiro, reescrever as seções 1 a 8 de DESIGN.md e ajustar
`BREAKPOINTS` em `lint_tokens.py` e `CENARIOS` em `verificar_visual.py`. Nunca conviver com dois sistemas.

## Fontes

- https://developer.apple.com/design/human-interface-guidelines/layout (versão `.md`)
- https://m3.material.io/foundations/layout/canonical-examples/overview e /foundations/layout/breakpoints/overview
- https://fluent2.microsoft.design/layout
- https://carbondesignsystem.com/building-blocks/foundations/spacing/overview, /elements/2x-grid/overview, /elements/typography/overview, /components/button/style
- https://atlassian.design/foundations/spacing/ e /foundations/grid
- https://ant.design/docs/spec/layout/

Tokens derivados do Carbon (Apache 2.0, IBM). Fontes IBM Plex sob OFL 1.1 (`design/fonts/LICENSE.txt`).
