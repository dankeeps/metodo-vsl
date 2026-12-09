---
name: vsl-escrita
description: "Etapa #05 do Método VSL: escreve o roteiro da VSL bloco a bloco, um bloco por mensagem, seguindo o outline aprovado. Cada bloco sai em um arquivo, passa pela conferência do script (minutagem, colchetes, palavras proibidas, números, repetição com os blocos anteriores, estudos) e espera a revisão do usuário antes do próximo. Também escreve as leads alternativas. Use quando pedirem para escrever a VSL, a lead, o próximo bloco, um bloco específico (mecanismo, história, oferta, fechamento, FAQ), ajustar ou reescrever um bloco, ou criar leads alternativas."
---

# #05 — Escrita, bloco a bloco

**Entra:** `04-outline.md` aprovado.
**Sai:** um arquivo por bloco em `05-blocos/`, cada um aprovado pelo usuário.

Um bloco por mensagem. Escreveu, conferiu, mostrou, parou.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

`referencias/` e `modelos/` ficam na pasta do método, duas pastas acima desta skill. O `vsl.py status` imprime o caminho dela na última linha.

## Antes de escrever o primeiro bloco da conversa

Vale também quando o roteiro já tem blocos escritos e você está retomando o trabalho.

1. `vsl.py status` e `vsl.py checklist outline`. Se o checklist devolver `NÃO ESCREVA` ou o outline não estiver aprovado, **não escreva**. Diga o que falta. Se o usuário pedir para seguir mesmo assim, avise o retrabalho que isso costuma dar e siga só se ele confirmar.
2. Leia `referencias/regras.md`.
3. Leia inteiros: `03-tese.md`, `03-argumentos.md`, `03-expert.md`, `04-outline.md` e a seção PERSONA DO MERCADO do `02-mercado.md`.
4. Leia os blocos já escritos. A voz deles é a que vale para os próximos.
5. `vsl.py referencia` (sem nada depois) mostra qual é a VSL de referência, o arquivo da transcrição marcada e a linha em que começa cada bloco dela. Com `vN` depois, o comando troca a referência: não use aqui.

## Para cada bloco

### 1. Releia o que é deste bloco

- No outline: a **função** do bloco, os **tópicos**, a **minutagem**, e no MAPA DE ARGUMENTOS o que **mora aqui**, o que só pode aparecer como **lembrete** e o que **mora em outro bloco** (isso não entra).
- No banco de argumentos: os grupos dos pontos lógicos que moram aqui. Se não houver grupo para eles, ou se o banco trouxer um aviso sobre um dado deste bloco, escreva com a tese e o expert e diga isso nas Notas.
- No `03-expert.md`: os fatos, as falas e os números do expert para este bloco.
- O fim do bloco anterior (o arquivo dele): o gancho que este bloco precisa pegar.
- O bloco de mesma função na VSL de referência, na transcrição marcada: o **ritmo**. Quantas frases até a virada, o tamanho das frases, onde ela faz pergunta. Do concorrente vem o ritmo, e não as frases. Se a referência não tiver um bloco com essa função (o de mesmo nome faz outra coisa), siga o ritmo dos blocos já aprovados e diga isso nas Notas.

### 2. Escreva no arquivo

Arquivo: `05-blocos/NN-nome-do-bloco.md`, com o número que o bloco tem no outline, em minúsculas, sem acento e com hífen (por exemplo `05-blocos/02-mecanismo-do-problema.md`). Modelo em `modelos/bloco.md`.

```markdown
# 02 — Mecanismo do problema

<!-- alvo: 750 palavras · 5:00 -->

Uma frase por linha.

Do jeito que vai ser falado.

---

## Notas

- **Colchetes:** …
- **Detalhes de cena sugeridos (confirmar com o expert):** …
- **Conferência do script:** …
- **Avisos (mapa, dado suspeito, o que ficou de fora):** …
- **Gancho para o próximo bloco:** …
```

O alvo no comentário do cabeçalho é só um lembrete para quem abre o arquivo. O script lê o alvo no outline: a coluna de palavras da SEQUÊNCIA DE BLOCOS ou, se ela estiver vazia, a minutagem vezes 150 palavras por minuto (1:10 dá 175).

Como escrever:

- **Uma frase por linha**, linha em branco entre elas. É texto para ser falado.
- **Frase curta, uma ideia por frase, ritmo de fala.** Sem enrolação. É gente falando, e não redação.
- **A língua do público:** as dores, os desejos e as situações com as palavras da persona do mercado.
- **Na voz do expert:** se o material dele mostra como ele fala (tu ou você, expressões, bordões), siga. Se não mostra, siga a voz dos blocos já aprovados.
- **Só os argumentos que moram neste bloco.** Se sentir falta de um que mora em outro, o problema é do mapa: avise nas Notas, não resolva repetindo.
- **Números:** só os que estão na tese, no banco ou no expert, e escritos igual. Se a tese diz 25%, o texto não diz 50%.
- **Estudos:** só os que o outline reservou para este bloco. Nem tudo precisa de estudo.
- **Argumento de concorrente:** entra como o mercado usa. Não corrija o dado em silêncio. Se desconfiar dele, avise uma vez nas Notas.
- **Termos oficiais** sempre na mesma grafia. **Palavra proibida** não entra.
- **Nada de frase copiada do concorrente**, a não ser que o usuário peça.

Colchetes:

- Dado que falta: `[PREÇO CHEIO]`, `[FALTA: nome da doença do marido]`. Nunca preencha com um valor plausível. Use o mesmo rótulo curto que já está na tese ou no material do expert: o `pendencias` junta os iguais.
- Indicação de gravação: `[CENA: tira os panos de cima do prato]`. Não entra na lista de pendências.
- Nenhum colchete entra na contagem de palavras: ela é só da fala. Por isso um bloco com dado pendente fica mais curto do que vai ser gravado. O script mostra "abaixo, com N dado(s) ainda por entrar" e não cobra a minutagem dele. Diga nas Notas o que ainda vai entrar.
- Detalhe de cena que você sugeriu e o expert não contou (o horário, o lugar): pode ficar no texto, mas vai nas Notas com a troca pronta. Exemplo: *"5 da manhã": detalhe para dar cena; o briefing não diz o horário. Se não for verdade, troque por "todo santo dia".*

### 3. Confira com o script

```bash
vsl.py bloco 02
```

Ele mostra: minutagem contra o alvo (tolerância de 10%), colchetes, palavra proibida e termo fora do oficial, número que não está em nenhuma fonte, trecho repetido de bloco anterior, a mesma ideia dita em dois blocos, argumento fora da casa dele, estudos contra o teto e trecho idêntico ao de um concorrente.

Leia o relatório inteiro, e não só a linha `RESULTADO`. Ele marca duas coisas:

- **`ATENÇÃO`:** corrija, ou explique nas Notas por que fica (uma chamada para a ação que se repete de propósito, por exemplo). Contam como atenção: minutagem fora da tolerância, palavra proibida (na fala ou dentro de `[CENA: …]`), termo fora do oficial, número que não está em nenhuma fonte, trecho repetido, argumento fora do bloco dele, estudos acima do teto e frase igual à de um concorrente.
- **`VER`:** a mesma ideia apareceu em dois blocos, e o script não sabe se é repetição ou o lembrete que o mapa prevê. Leia os dois trechos. Lembrete de uma ou duas frases, previsto no mapa, fica (diga nas Notas). O mesmo argumento contado de novo sai.

Rode de novo depois de corrigir. Não mostre ao usuário um bloco com atenção que você não leu.

### 4. Mostre no chat

Sempre nesta forma:

```
BLOCO 02 — MECANISMO DO PROBLEMA
(~760 palavras, cerca de 5 minutos de vídeo)

<o texto do bloco>

Notas:
- [DOENÇA]: continua em colchete; depende do expert.
- "5 da manhã": detalhe de cena. Se não for verdade, troque por "todo santo dia".
- Script: 760 palavras para um alvo de 750. Nenhuma repetição com o bloco 01.
- Termina abrindo a história ("só que tem uma coisa que eu nunca contei…").

Aguardo sua revisão para seguir com o Background.
```

No último bloco do outline, a última linha muda: `Aguardo sua revisão. É o último bloco do outline; a revisão final (etapa #06) começa quando você pedir.`

E pare. **Não escreva o bloco seguinte na mesma mensagem.**

### 5. Depois da revisão

- **Ele aprovou:** `vsl.py aprovar bloco 02`. Se o script responder `NÃO APROVADO`, diga ao usuário o motivo que o script deu e o que resolve. `--mesmo-assim` só depois de ele dizer que quer seguir assim. Só então o próximo bloco, quando ele pedir.
- **Ele pediu ajuste:** mexa no mesmo arquivo, só no que foi pedido. Rode `vsl.py bloco 02` de novo e mostre o bloco inteiro atualizado.
- **Ele não gostou e mandou uma referência** ("quero mais parecido com esta"): leia a referência, diga em duas linhas o que muda (estrutura, ritmo, ângulo) e reescreva. Se a mudança for grande, mostre **os tópicos** antes do texto.
- **Ele vetou uma palavra ou uma imagem:** siga "Veto", logo abaixo.
- **Ele mudou uma decisão da tese** (nome, promessa, número): mude na tese primeiro, depois nos blocos. A tese continua sendo a fonte. Mexer na tese ou no outline desfaz a aprovação deles: mostre o que mudou e peça a aprovação de novo antes de seguir.
- **Ele fez uma pergunta:** responda a pergunta. Não reescreva nada que ele não pediu.

### Veto de palavra ou de imagem

1. Acrescente em PALAVRAS PROIBIDAS do outline na hora, uma por linha. `incend*` pega incêndio, incendiar e incendeia; sem o asterisco, a palavra vale no singular e no plural. Essa lista é a única parte do outline que pode crescer sem desfazer a aprovação dele.
2. Rode `vsl.py bloco NN` em cada bloco já escrito. Ele acusa a palavra na fala e dentro de `[CENA: …]`.
3. Troque só a frase que tem a palavra, em todos os blocos, inclusive os aprovados. Rode `vsl.py bloco NN` de novo em cada um que mudou.
4. Bloco aprovado que teve o texto mexido perde a aprovação, e o `status` lista cada um como "ALTERADO depois de aprovado". Em uma mensagem só, mostre de cada bloco a frase antiga e a frase nova e peça a aprovação de novo. Aqui não precisa mostrar o bloco inteiro.
5. Se a palavra também estiver no texto do outline, da tese ou do banco (na descrição do formato, por exemplo), não troque por conta própria: diga onde está e pergunte.

Mexer só nas Notas de um bloco não desfaz a aprovação dele.

Se a conferência de um bloco **já aprovado** mostrar uma atenção que não veio da sua mudança, não corrija: conte ao usuário em uma linha e deixe a decisão com ele.

## Leads alternativas

Quando o usuário pedir, depois que o roteiro estiver de pé.

- Arquivo: `05-blocos/leads/lead-02.md`, `lead-03.md`…
- **Antes de escrever, mostre o ângulo e os tópicos** de cada lead e espere o ok. Cada uma bate em um ângulo diferente da principal: outra dor, outra situação, outra curiosidade. Lead que só muda as palavras não é alternativa.
- Respeite a duração que ele pediu para a lead.
- A lead desemboca no bloco 02 que já existe. Ela não pode adiantar o que mora lá.

Confira cada uma:

```bash
vsl.py revisar --lead 2
```

O relatório mostra, para cada lead, o que ela repete do corpo da VSL, o que ela adianta de outro bloco e o quanto ela se parece com as outras leads. Uma lead por mensagem, com as mesmas Notas e o mesmo "Aguardo sua revisão". Aprovada: `vsl.py aprovar lead 02`.

## Não faça

- Não escreva dois blocos na mesma mensagem.
- Não siga para o próximo bloco sem aprovação.
- Não invente depoimento, número, estudo, credencial ou fala do expert.
- Não use mais estudos do que o teto.
- Não "melhore" bloco aprovado por conta própria.
- Não junte o roteiro aqui: isso é a etapa #06.
