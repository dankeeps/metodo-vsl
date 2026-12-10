---
name: vsl
description: "Método VSL: leva uma VSL (vídeo de vendas) do zero ao roteiro final em etapas, com tudo salvo em arquivos .md: raio-x de cada concorrente, análise de mercado, tese de marketing (com o outline dentro dela), escrita bloco a bloco e revisão. Esta é a porta de entrada: cria o projeto, cadastra as transcrições, mostra em que etapa o projeto está e chama a skill da etapa certa. Use quando disserem 'vamos fazer uma VSL' ou pedirem para criar, planejar ou escrever uma VSL, começar um projeto de VSL, cadastrar a transcrição de um concorrente, ou perguntarem onde o projeto parou e qual o próximo passo. Não é para anúncio curto."
---

# Método VSL

Copy é montada, não escrita. A maior parte do que uma VSL diz já existe: está nas VSLs que estão rodando no mercado e na cabeça do expert. O método junta essas peças em ordem, uma etapa por vez, e só escreve o roteiro depois que a estrutura está fechada.

Esta skill é o maestro. Ela prepara o projeto e diz qual etapa vem agora. São cinco fases, mais a preparação, e cada fase tem a própria skill.

## As etapas

| # | Etapa | Skill | O que sai | Só segue quando |
|---|---|---|---|---|
| 00 | Preparação | `vsl` (esta) | Pasta do projeto e a VSL do concorrente cadastrada | Há uma transcrição cadastrada |
| 01 | Raio-X | `vsl-raio-x` | `01-concorrentes/vN-nome/raio-x.md`, um por concorrente | Citações conferidas e raio-x aprovado |
| 02 | Análise de mercado | `vsl-mercado` | `02-mercado.md` | Aprovada, com a VSL de referência escolhida |
| 03 | Tese de marketing | `vsl-tese` | `03-tese.md` (a tese, com o outline dentro dela), mais `03-expert.md` e `03-argumentos.md` | `checklist tese` passa e a tese é aprovada |
| 04 | Escrita | `vsl-escrita` | `04-blocos/NN-nome.md`, um por bloco | Cada bloco aprovado, um por vez |
| 05 | Revisão | `vsl-revisao` | `05-revisao.md` e `05-vsl-final.md` | Roteiro final aprovado |

O outline (formato, blocos com minutagem, tópicos e mapa de argumentos) não é uma etapa à parte: faz parte da tese e fica no mesmo arquivo.

## O script

Tudo que é mecânico roda por um script só:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido, o script fica duas pastas acima desta skill: `<pasta desta skill>/../../scripts/vsl.py`. Daqui para baixo, `vsl.py <comando>` quer dizer o comando completo acima.

O script acha o projeto sozinho quando roda dentro da pasta dele ou da pasta de cima. Se houver mais de um projeto, passe `-p "<pasta do projeto>"`.

Se o comando `python3` não existir (acontece no Windows), use `python`. O script só precisa do Python 3.9 ou mais novo, sem nenhuma instalação.

## Sempre comece assim

1. Rode `vsl.py status`.
2. Se não existe projeto, ou se o usuário pediu para começar uma VSL nova, vá para a Preparação, logo abaixo.
3. Se existe, leia o que o status devolveu. Ele mostra cada etapa e a linha `PRÓXIMO PASSO`.
4. Leia as regras em `${CLAUDE_PLUGIN_ROOT}/referencias/regras.md` (ou `<pasta desta skill>/../../referencias/regras.md`).
5. Se o usuário já pediu uma etapa ("faz o raio-x da V2"), abra a skill dela e siga. Se ele só perguntou onde o projeto está, responda em duas ou três linhas com a etapa atual e o próximo passo, e pare aí.

Não pule etapa. Se o usuário pedir para escrever a lead sem a tese fechada, diga o que falta e quanto retrabalho isso costuma dar. Se ele quiser seguir mesmo assim, siga: a decisão é dele.

## #00 — Preparação

Quando o usuário pede para começar uma VSL nova, **peça só a VSL do concorrente**, com uma frase:

> Me mande a transcrição da VSL do concorrente (o arquivo, o caminho dele ou o texto colado aqui).

Não pergunte mais nada: nem nome da oferta, nem expert, nem nicho, nem a duração do vídeo, nem outras transcrições, nem arquivos de padrão de escrita. Se ele já mandou a transcrição junto com o pedido, não pergunte nada e siga.

Com a transcrição na mão, faça tudo de uma vez:

1. Crie o projeto, sem nome de oferta:

   ```bash
   vsl.py novo
   ```

   Isso cria, dentro da pasta em que a sessão está aberta, a pasta `VSL - <data>` com os arquivos do método já no modelo. Não crie essa estrutura à mão. O nome da oferta, o expert e o nicho ficam para a tese (`vsl.py oferta "Nome" --expert "Nome" --nicho "nicho"`).

2. Se o usuário colou o texto, grave exatamente o que ele colou, sem mexer, em `<pasta do projeto>/transcricao-colada.md`, e use esse arquivo no passo seguinte.

3. Leia o começo da transcrição para achar o nome do expert que apresenta a VSL, e cadastre:

   ```bash
   vsl.py -p "<pasta do projeto>" concorrente "<arquivo>" --nome "Dra. Ana Lima"
   ```

   Se a transcrição não deixar claro, use o nome do arquivo. O concorrente vira a V1, com uma pasta e um `raio-x.md` em branco. A transcrição cadastrada vira leitura: o texto dela não se edita (regra 2). Se o usuário disser a duração do vídeo, acrescente `--duracao 38:20`; não pergunte.

4. Abra a skill `vsl-raio-x` e faça o raio-x da V1, nesta mesma resposta.

Se o usuário só tem o vídeo, ele precisa transcrever antes. Este plugin não transcreve.

**Os outros concorrentes** entram depois, um por vez, do mesmo jeito (`concorrente`), quando o usuário mandar. Para a análise de mercado o método pede 3. Se ele pedir ajuda para escolher, o critério é anúncio ativo há mais de 7 dias; não invente concorrente.

## As regras, em uma linha cada

1. Tudo vive em arquivo .md, na pasta do projeto.
2. Transcrição não se reescreve: dividir em blocos é inserir marcadores, e quem marca é o script.
3. Responda como briefing. Nada de "a VSL diz que". Sem encher linguiça.
4. Faça só o que foi pedido. Não avance etapa, não crie arquivo extra, não reescreva o aprovado.
5. Opções antes de decisão. Quem escolhe mecanismo, nome e promessa é o usuário.
6. Estrutura antes do texto. Nenhum bloco antes da tese aprovada, com o outline dentro dela.
7. Um bloco por mensagem, terminando em "Aguardo sua revisão".
8. Cada argumento mora em um bloco só.
9. Poucos estudos: no máximo o que a VSL de referência usa.

O texto completo, com o porquê de cada uma, está em `referencias/regras.md`.

## Comandos

```
vsl.py ajuda
```

| Quando | Comando |
|---|---|
| Ver onde o projeto está | `status` |
| Cadastrar ou trocar uma transcrição | `concorrente ARQ --nome "Nome"` · `concorrente ARQ --substituir vN` |
| Registrar a oferta, o expert e o nicho | `oferta "Nome" --expert "Nome" --nicho "nicho"` |
| Conferir se nenhuma transcrição foi alterada | `integridade` |
| Registrar uma aprovação dita pelo usuário | `aprovar raio-x v1` · `mercado` · `tese` · `bloco 03` · `lead 02` · `final` |
| Contar palavras e minutagem de qualquer arquivo | `contar ARQ --alvo N` |

`aprovar` só registra o que passa na conferência da etapa. Se não passar, ele diz o que falta. Nunca registre aprovação que o usuário não deu com as próprias palavras nesta conversa.

## Referências

- `referencias/regras.md`: as 9 regras, com o motivo de cada uma.
- `referencias/blocos-da-vsl.md`: como reconhecer cada bloco e o que mora em cada um.
- `referencias/origem-do-metodo.md`: de onde veio cada etapa e o que o método deixou de repetir.
- `referencias/exemplos/`: um one pager (raio-x) e uma tese de marketing prontos, para ver o formato. O raio-x segue o `one-pager-exemplo.md`.
