# DESIGN.md

Sistema adotado: **IBM Carbon**, implementado em HTML, CSS e JavaScript puros.
Valores: `design/tokens.css`. Componentes e layout: `design/base.css`.

## 1. Por que Carbon

| Critério | Situação | Consequência |
|---|---|---|
| Uso | Ferramentas clínicas e de pesquisa | Tabelas, formulários e medidas ocupam a tela; decoração atrapalha |
| Público | Médicos, pesquisadores e, em alguns casos, pacientes | Leitura rápida, rótulos explícitos, contraste e toque confortáveis |
| Stack | HTML/CSS/JS no navegador, PWA, sem framework | Os tokens do Carbon são CSS simples; Ant Design e Atlassian são centrados em React |
| Fonte | IBM Plex, licença aberta (OFL) | Fica no projeto e funciona sem internet |

O Carbon define **todos os valores visuais**. As outras cinco especificações só entram como regra de
comportamento onde o Carbon não decide, e nunca trazem tokens próprios:

- Fluent 2: alvo de toque mínimo de 44 × 44 px na web.
- Material 3: um painel em telas estreitas e médias, dois a partir de telas largas.
- Apple HIG: área segura do aparelho, decisão pelo espaço disponível e não pelo modelo do aparelho.
- Atlassian: só contêineres se alinham à grade; botões e ícones usam espaçamento.
- Ant Design: calha fixa, coluna elástica; painel lateral fixo com área de trabalho elástica.

## 2. Regra central

Valor literal de espaço, raio, fonte, dimensão ou cor só existe em `design/tokens.css`.
Em qualquer outro arquivo, use `var(--token)`. São aceitos `0`, `auto`, `%` em dimensões, `fr` e unidades de
viewport em largura e altura. Não redefina tokens e não importe tokens de outro sistema.
Se nenhum token servir, use o mais próximo. Exceção técnica real (impressão, por exemplo) leva
`/* design-ok: motivo */` na mesma linha e aparece no relatório.

## 3. Espaçamento

| Token | px | Uso |
|---|---|---|
| `--space-01` | 2 | Ajuste fino |
| `--space-02` | 4 | Ícone e texto, filete de aviso |
| `--space-03` | 8 | Rótulo e campo, título e subtítulo |
| `--space-04` | 12 | Célula de tabela no celular |
| `--space-05` | 16 | Interior de bloco, itens de um grupo |
| `--space-06` | 24 | Entre grupos próximos |
| `--space-07` | 32 | Calha da grade, campos de formulário, blocos |
| `--space-08` | 40 | Margem da grade em tela ampla |
| `--space-09` | 48 | Entre seções |
| `--space-10` a `--space-13` | 64, 80, 96, 160 | Fim de página e aberturas |

A distância entre irmãos vem do `gap` do contêiner (`l-stack`, `l-cluster`, `l-grid`), não da margem do filho.

## 4. Grade e breakpoints

Mobile-first: apenas `min-width`, sempre com estes valores.

| Nome | A partir de | Colunas | Margem lateral | Painéis |
|---|---|---|---|---|
| sm | 20rem (320px) | 4 | 16 | 1 |
| md | 42rem (672px) | 8 | 32 | 1 |
| lg | 66rem (1056px) | 16 | 32 | 2 |
| xlg | 82rem (1312px) | 16 | 32 | 2 |
| max | 99rem (1584px) | 16 | 40 | 2 ou 3 |

- A margem lateral soma a margem e o padding do Carbon. A calha é de 32px; `l-grid--narrow` usa 16px para blocos aparentados.
- Largura por coluna: `class="l-col" style="--col-sm:4;--col-md:4;--col-lg:5"`.
- Principal e apoio: 11 + 5 colunas em lg.
- Trocar de tamanho reorganiza a tela, mas não remove função.
- Nada rola para o lado, exceto tabela dentro de `c-table-wrap`. No celular (390px), a coluna essencial deve aparecer sem rolar.

## 5. Alinhamento

- Título, texto, blocos e tabela compartilham a mesma borda esquerda. Diferença entre 1 e 7px é erro.
- O que se alinha é o **texto**: botão sem fundo na ponta da grade compensa o próprio padding.
- Texto à esquerda; número à direita com algarismos tabulares; cabeçalho segue a coluna.
- Controles na mesma linha têm a mesma altura.
- Dentro de um bloco, tudo começa no mesmo padding de 16px.

## 6. Hierarquia

| Papel | Classe | Estilo |
|---|---|---|
| Título da página (um `h1`) | `t-h1` | 28px; 32px em lg |
| Seção (`h2`) | `t-h2` | 20px |
| Subseção (`h3`) | `t-h3` | 16px, 600 |
| Número em destaque | `t-figure` | 32px |
| Texto longo | `t-body-lg` | 16px |
| Texto da interface | `t-body` | 14px |
| Rótulo e ajuda | `t-label`, `t-helper` | 12px |

- A ordem de importância vem de tamanho, peso e espaço, nessa sequência. Cor sinaliza ação ou estado.
- O mais importante fica no alto e à esquerda.
- Um botão primário por tela; os demais são `--secondary` ou `--ghost`.
- Estado nunca depende só de cor: leva texto.

## 7. Espaço em branco

- Dentro do grupo < entre grupos < entre seções: 8 ou 16, depois 32, depois 48.
- Separe por espaço antes de recorrer a linha, caixa ou sombra.
- Uma seção pode ser densa; a página inteira, não.
- Texto corrido usa `t-measure` (cerca de 60 caracteres por linha).

## 8. Componentes

| Item | Token | Valor |
|---|---|---|
| Botão e campo | `--size-control` | 40px com mouse, 48px em toque |
| Linha de tabela, cabeçalho | `--size-lg` | 48px |
| Etiqueta | `--size-xs` | 24px |
| Ícone | `--size-icon-01`, `-02` | 16 e 20px |

- Raio: `--radius-00` em botões, campos e blocos; `--radius-max` em etiquetas. É decisão deste projeto. Os outros raios existem na escala, mas pedem mudança aqui antes do uso.
- Em toque, a fonte do campo é 16px, o que evita o zoom automático do iOS.
- Sem sombra decorativa: a profundidade vem de `--layer-01` e `--layer-02`.
- Todo campo tem rótulo visível. O erro aparece abaixo do campo e diz como resolver.
- Temas claro e escuro usam os mesmos nomes de token.

## 9. Pronto quando

1. `lint_tokens.py` termina sem erros.
2. `verificar_visual.py` termina sem erros no estado inicial e nos estados principais (erro, vazio, aberto).
3. As capturas de 390 e 1312px, claras e escuras, foram abertas e olhadas.
4. O que não foi corrigido está dito na entrega.
