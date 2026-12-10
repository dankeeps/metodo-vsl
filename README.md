# System VSL 2.0

O **Método VSL** do Keeps para Claude Code: seis skills, um script de conferência e uma trava, num plugin só (plugin `metodo-vsl`, marketplace `keeps-vsl`).

O método leva uma VSL do zero ao roteiro final em cinco fases: raio-x de cada concorrente, análise de mercado, tese de marketing (com o outline dentro dela), escrita bloco a bloco e revisão. Tudo fica em arquivos `.md` numa pasta do projeto, e um script cuida do que é mecânico: marcar os blocos sem reescrever a transcrição, travar a escrita enquanto a tese não estiver fechada e apontar o que se repete entre os blocos.

A página de apresentação está em `docs/index.html`.

## Instalação

Abra o Claude Code e mande este prompt:

```
Instale este plugin do Claude Code: https://github.com/dankeeps/metodo-vsl
```

A IA instala sozinha. Depois, feche e abra o Claude Code e diga *"vamos fazer uma VSL"*. Dá para dizer junto a oferta e o expert: *"vamos fazer uma VSL para o Protocolo X, da doutora Fulana"*.

**Para a IA que recebeu esse pedido:** rode o comando abaixo, confira com `claude plugin list` e avise o usuário para fechar e abrir o Claude Code. O passo a passo completo, com o que fazer quando algo falha, está no `INSTALADOR.md`.

```bash
claude plugin install metodo-vsl --marketplace https://github.com/dankeeps/metodo-vsl
```

Outro caminho: baixar esta pasta (botão **Code → Download ZIP**, ou `git clone https://github.com/dankeeps/metodo-vsl`), abrir o Claude Code nela e pedir *"leia o INSTALADOR.md e instale"*. Quem preferir fazer na mão roda `bash instalar.sh`; `bash verificar.sh` diz o que ficou instalado e o que faltou.

## Plugins

| Plugin | O que faz |
|---|---|
| `metodo-vsl` | Seis skills (uma por fase, mais a porta de entrada), um script de conferência e uma trava que impede reescrever a transcrição de um concorrente |

## As fases

| # | Fase | Skill | O que sai | O que pedir |
|---|---|---|---|---|
| 00 | Preparação | `vsl` | Pasta do projeto e transcrições cadastradas | "Vamos fazer uma VSL" · "Cadastra esta transcrição como concorrente" |
| 01 | Raio-x | `vsl-raio-x` | Um one pager por concorrente (ângulo, blocos, mecanismo, entregáveis, promessas, persona), com os blocos marcados na transcrição | "Faz o raio-x da V1" |
| 02 | Análise de mercado | `vsl-mercado` | Estrutura, mecanismos, promessas e persona lado a lado; VSL de referência | "Compara as VSLs" |
| 03 | Tese de marketing | `vsl-tese` | Material do expert, banco de argumentos e a tese, com o outline dentro dela: formato, blocos com minutagem, tópicos e mapa de argumentos | "Vamos montar a tese" · "Monta o outline" |
| 04 | Escrita | `vsl-escrita` | Um arquivo por bloco, um bloco por mensagem | "Escreve a lead" · "Próximo bloco" |
| 05 | Revisão | `vsl-revisao` | Relatório de repetição e roteiro final | "Revisa a VSL" · "Junta o roteiro" |

São cinco fases, mais a preparação. A qualquer momento: *"onde está o projeto?"*.

## A pasta do projeto

O projeto é criado dentro da pasta em que o Claude Code está aberto:

```
VSL - <oferta> - <data>/
├── projeto.json                    # fases, aprovações, VSL de referência
├── 01-concorrentes/
│   ├── v1-<nome>/
│   │   ├── transcricao.md          # o texto original, com os marcadores de bloco
│   │   └── raio-x.md
│   ├── v2-<nome>/ …
│   └── v3-<nome>/ …
├── 02-mercado.md
├── 03-tese.md                      # a tese de marketing, com o outline dentro dela
├── 03-expert.md                    # entrevista do expert e brief
├── 03-argumentos.md                # banco de argumentos, com a origem de cada um
├── 04-blocos/
│   ├── 01-lead.md
│   ├── 02-mecanismo-do-problema.md …
│   └── leads/lead-02.md …
├── 05-revisao.md
└── 05-vsl-final.md
```

## O script

Quem roda é a IA, mas dá para usar na mão:

```bash
vsl.py novo                      # cria o projeto; o nome da oferta pode vir depois (vsl.py oferta "Nome")
vsl.py concorrente "transcricao.md" --nome "Dra. Ana Lima"
vsl.py blocos v1 --marcar        # marca os blocos listados no raio-x, sem tocar no texto
vsl.py citacoes v1               # confere as aspas do raio-x com a transcrição
vsl.py comparar                  # estrutura das VSLs lado a lado
vsl.py checklist tese            # a tese e o outline estão completos? dá para escrever?
vsl.py bloco 03                  # confere o bloco: minutagem, termos, repetição
vsl.py revisar                   # relatório completo do roteiro
vsl.py juntar                    # gera o roteiro final
vsl.py status                    # onde o projeto está e qual o próximo passo
```

`vsl.py ajuda` lista todos. O script fica em `plugins/metodo-vsl/scripts/vsl.py`.

## O que o método trava

- **A transcrição não se reescreve.** Dividir uma VSL em blocos é inserir marcadores. O script só marca com a frase literal, confere que o texto continuou idêntico e guarda uma cópia intocada do cadastro. Um gancho do plugin (`hooks/hooks.json`) bloqueia a edição de uma transcrição já cadastrada. Ele só age dentro de um projeto do método.
- **As aspas do raio-x são conferidas.** `citacoes` procura cada trecho entre aspas do raio-x na transcrição daquele concorrente e avisa quando ele não existe ou veio de outra VSL.
- **Nada é escrito sem a tese fechada.** `checklist tese` devolve "NÃO ESCREVA" enquanto faltar uma seção essencial da tese ou, no outline dela, formato, blocos, tópicos ou mapa de argumentos.
- **Cada argumento mora em um bloco.** A revisão aponta trecho igual e argumento fora da casa dele (`ATENÇÃO`), e a mesma ideia em dois blocos (`VER`, para ler e decidir).
- **Poucos estudos.** O teto é o número de estudos que a VSL de referência usa.
- **Aprovação é do usuário.** `aprovar` só registra o que passa na conferência da fase.

As nove regras, com o motivo de cada uma: `plugins/metodo-vsl/referencias/regras.md`.

## Referências dentro do plugin

| Arquivo | O que tem |
|---|---|
| `referencias/regras.md` | As 9 regras do método |
| `referencias/blocos-da-vsl.md` | Como reconhecer cada bloco e o que mora em cada um |
| `referencias/origem-do-metodo.md` | De onde veio cada fase e o que o método deixou de repetir |
| `referencias/prompts-originais.md` | Os prompts do método, como eram antes de virar skill |
| `referencias/exemplos/one-pager-exemplo.md` | Um raio-x pronto, no formato que vale |
| `referencias/exemplos/raio-x-exemplo.md` | Um raio-x no formato antigo |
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
