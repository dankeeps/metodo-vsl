# Método VSL

O **Método VSL** do Keeps para Claude Code: sete skills, um script de conferência e uma trava, num plugin só (marketplace `keeps-vsl`).

O método leva uma VSL do zero ao roteiro final em etapas: raio-x de cada concorrente, análise de mercado, tese de marketing, outline, escrita bloco a bloco e revisão. Tudo fica em arquivos `.md` numa pasta do projeto, e um script cuida do que é mecânico: marcar os blocos sem reescrever a transcrição, conferir citações, travar a escrita enquanto não houver outline e apontar o que se repete entre os blocos.

A página que apresenta o método, com as etapas, as travas do script e o link de cada skill, está em `docs/index.html`.

## Instalação (para os alunos)

Baixe esta pasta (botão **Code → Download ZIP** aqui no GitHub, ou `git clone https://github.com/dankeeps/metodo-vsl`), abra o Claude Code nela e escreva:

> Leia o arquivo INSTALADOR.md, onde tem todas as instruções, e instale.

O `INSTALADOR.md` é o passo a passo completo, escrito para a IA seguir sozinha.
Quem preferir fazer na mão roda `bash instalar.sh`; `bash verificar.sh` diz o
que ficou instalado e o que faltou.

Depois é só pedir em linguagem natural: *"vamos começar uma VSL para o Protocolo X, da doutora Fulana"*.

Quem já usa o Claude Code pode instalar direto do GitHub, sem baixar a pasta (Claude Code 2.1.275 ou mais novo). No terminal:

```bash
claude plugin install metodo-vsl --marketplace dankeeps/metodo-vsl
```

## Plugins

| Plugin | O que faz |
|---|---|
| `metodo-vsl` | Sete skills (uma por etapa, mais a porta de entrada), um script de conferência e uma trava que impede reescrever a transcrição de um concorrente |

## As etapas

| # | Etapa | Skill | O que sai | O que pedir |
|---|---|---|---|---|
| 00 | Preparação | `vsl` | Pasta do projeto e transcrições cadastradas | "Começa uma VSL para a oferta X" · "Cadastra esta transcrição como concorrente" |
| 01 | Raio-X | `vsl-raio-x` | Um raio-x por concorrente, com os blocos marcados e a minutagem | "Faz o raio-x da V1" |
| 02 | Análise de mercado | `vsl-mercado` | Estrutura, mecanismos, promessas e persona lado a lado; VSL de referência | "Compara as VSLs" |
| 03 | Tese de marketing | `vsl-tese` | Material do expert, tese e banco de argumentos | "Vamos montar a tese" |
| 04 | Outline | `vsl-outline` | Formato, sequência com minutagem, tópicos e mapa de argumentos | "Monta o outline" |
| 05 | Escrita | `vsl-escrita` | Um arquivo por bloco, um bloco por mensagem | "Escreve a lead" · "Próximo bloco" |
| 06 | Revisão | `vsl-revisao` | Relatório de repetição e roteiro final | "Revisa a VSL" · "Junta o roteiro" |

A qualquer momento: *"onde está o projeto?"*.

## A pasta do projeto

O projeto é criado dentro da pasta em que o Claude Code está aberto:

```
VSL - <oferta> - <data>/
├── projeto.json                    # etapas, aprovações, VSL de referência
├── 01-concorrentes/
│   ├── v1-<nome>/
│   │   ├── transcricao.md          # o texto original, com os marcadores de bloco
│   │   └── raio-x.md
│   ├── v2-<nome>/ …
│   └── v3-<nome>/ …
├── 02-mercado.md
├── 03-expert.md                    # entrevista do expert e brief
├── 03-tese.md
├── 03-argumentos.md                # banco de argumentos, com a origem de cada um
├── 04-outline.md
├── 05-blocos/
│   ├── 01-lead.md
│   ├── 02-mecanismo-do-problema.md …
│   └── leads/lead-02.md …
├── 06-revisao.md
└── 06-vsl-final.md
```

## O script

Quem roda é a IA, mas dá para usar na mão:

```bash
vsl.py novo "Reset Intestinal" --expert "Simara"
vsl.py concorrente "transcricao.md" --nome "Zanon 40+" --duracao 52:10
vsl.py blocos v1 --marcar        # marca os blocos listados no raio-x, sem tocar no texto
vsl.py citacoes v1               # toda frase entre aspas existe na transcrição?
vsl.py comparar                  # estrutura das VSLs lado a lado
vsl.py checklist tese            # a tese está completa?
vsl.py checklist outline         # dá para começar a escrever?
vsl.py bloco 03                  # confere o bloco: minutagem, números, repetição
vsl.py revisar                   # relatório completo do roteiro
vsl.py juntar                    # gera o roteiro final
vsl.py status                    # onde o projeto está e qual o próximo passo
```

`vsl.py ajuda` lista todos. O script fica em `plugins/metodo-vsl/scripts/vsl.py`.

## O que o método trava

- **A transcrição não se reescreve.** Dividir uma VSL em blocos é inserir marcadores. O script só marca com a frase literal, confere que o texto continuou idêntico e guarda uma cópia intocada do cadastro. Um gancho do plugin (`hooks/hooks.json`) bloqueia a edição de uma transcrição já cadastrada. Ele só age dentro de um projeto do método.
- **Entre aspas, só frase que existe.** `citacoes` procura cada trecho entre aspas do raio-x na transcrição daquele concorrente, trava o que não existe e avisa quando ele veio de outra VSL.
- **Nada é escrito sem outline.** `checklist outline` devolve "NÃO ESCREVA" enquanto faltar formato, sequência, tópicos ou mapa de argumentos.
- **Cada argumento mora em um bloco.** A revisão aponta trecho igual e argumento fora da casa dele (`ATENÇÃO`), e a mesma ideia em dois blocos (`VER`, para ler e decidir).
- **Número do roteiro tem de estar na tese.** O que não estiver na tese, no banco ou no material do expert aparece no relatório.
- **Poucos estudos.** O teto é o número de estudos que a VSL de referência usa.
- **Aprovação é do usuário.** `aprovar` só registra o que passa na conferência da etapa.

As dez regras, com o motivo de cada uma: `plugins/metodo-vsl/referencias/regras.md`.

## Referências dentro do plugin

| Arquivo | O que tem |
|---|---|
| `referencias/regras.md` | As 10 regras do método |
| `referencias/blocos-da-vsl.md` | Como reconhecer cada bloco e o que mora em cada um |
| `referencias/origem-do-metodo.md` | De onde veio cada etapa e o que o método deixou de repetir |
| `referencias/prompts-originais.md` | Os prompts do método, como eram antes de virar skill |
| `referencias/exemplos/raio-x-exemplo.md` | Um raio-x pronto |
| `referencias/exemplos/tese-exemplo.md` | Uma tese de marketing pronta |
| `modelos/` | O modelo de cada arquivo do projeto |

## Requisitos

- **Claude Code**, no terminal ou no aplicativo. Não funciona no claude.ai pelo navegador: o método trabalha com arquivos numa pasta do computador.
- Python 3.9+. O script usa só a biblioteca padrão; não instala nada.
- As transcrições das VSLs dos concorrentes, uma por arquivo (`.md`, `.txt`, `.srt` ou `.vtt`). O plugin não baixa nem transcreve vídeo.

## Atualizando

Os plugins não declaram `version` de propósito. O Claude Code usa o SHA do commit,
então todo push chega nos alunos sem precisar bumpar nada.

```
/plugin marketplace update keeps-vsl
```

## Testando antes de publicar

```bash
claude plugin validate .
claude plugin marketplace add "$PWD"
claude plugin install metodo-vsl@keeps-vsl
```
