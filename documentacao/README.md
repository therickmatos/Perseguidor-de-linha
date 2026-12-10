# Documentação da confecção

| Arquivo | O que é |
|---|---|
| [`confeccao.md`](confeccao.md) | processo de confecção do robô, etapa por etapa. Rascunho iniciado em 10/12/2026: o que falta está marcado como **Pendente** |
| `figuras/` | figuras do documento, com nomes sem acento para o LaTeX |

O texto é escrito em Markdown e vai virar PDF no Overleaf. Os detalhes de cada etapa continuam nos READMEs das pastas (`hardware/placa_base/README.md`, `mecânica/README.md`, `firmware/README.md`); o documento conta o processo e aponta para eles.

## Gerar o LaTeX para o Overleaf
Com o [pandoc](https://pandoc.org) (testado com a versão 3.1), dentro desta pasta:

```bash
pandoc confeccao.md -s -N --toc -V papersize=a4 -V geometry:margin=2.5cm -o confeccao.tex
```

Subir o `.tex` gerado e a pasta `figuras/` para um projeto novo no Overleaf, com o compilador padrão (pdfLaTeX). Conferido em 10/12/2026: compila sem erro, 13 páginas.

Para usar um modelo próprio (por exemplo, o abnTeX2), gerar só o corpo e colar no modelo:

```bash
pandoc confeccao.md -o corpo.tex
```

O corpo precisa, no preâmbulo do modelo, dos pacotes `longtable`, `booktabs`, `array`, `calc`, `graphicx` e `hyperref`, e da linha `\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}`. O título, o autor e a data vêm do bloco do início do `confeccao.md` e, nesse caso, vão para o modelo à mão.

## Regras para o texto continuar convertendo
- **Símbolos:** o pdfLaTeX não aceita ≈, − (sinal de menos), Ω, →, ≤, ≥ nem ✓. Escrever "cerca de", "-", "ohms", e assim por diante. `×`, `±`, `°`, `µ`, `Ø` e `³` funcionam.
- **Seções:** sem número no título; o LaTeX numera.
- **Figuras:** em `figuras/`, com nome sem acento e sem espaço. A imagem fica sozinha no parágrafo, e o texto entre colchetes vira a legenda: `![Legenda com ponto final.](figuras/corte_presilha.png)`. Como o LaTeX pode mudar a figura de lugar, o texto não deve dizer "a figura abaixo".
- **Pendências:** em citação, `> **Pendente:** ...`, dizendo o que registrar (fotos, medidas, datas).
- **Caminhos do repositório:** entre crases, a partir da raiz. No PDF não viram link.
- Sem HTML e sem caixas de seleção (`- [ ]`).

## Origem das figuras
| Arquivo | Origem |
|---|---|
| `figuras/montagem_vista_de_cima.png` | cópia de `mecânica/conferencia/montagem_vista_de_cima.png` |
| `figuras/corte_presilha.png` | cópia de `mecânica/conferencia/corte_presilha.png` |
| `figuras/corte_longitudinal.png` | cópia de `mecânica/conferencia/corte_longitudinal.png` |
| `figuras/eva-rt_fotos_montagem.jpg` | cópia de `mecânica/conferencia/eva-rt_fotos_montagem.jpg` (fotos da EXOTIC TEAM MX, EVA-RT, AGPL-3.0) |

As três primeiras são desenhadas por `ferramentas/pecas_3d/conferir_montagem.py`. Se a conferência 3D for refeita com outras medidas, copiar de novo para cá. As fotos da confecção entram direto em `figuras/`.
