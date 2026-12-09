---
name: vsl-revisao
description: "Etapa #06 do Método VSL: revisa o roteiro inteiro depois que todos os blocos foram escritos e gera o arquivo final. Procura o que se repete entre blocos (o mesmo trecho, a mesma ideia, o mesmo argumento em mais de um lugar), números que não batem com a tese, palavras proibidas, estudos acima do teto e dados ainda entre colchetes; propõe os cortes, aplica os que o usuário aprovar e junta tudo em um roteiro só. Use quando pedirem para revisar a VSL, achar repetição ou redundância, enxugar o roteiro, listar pendências para o expert, testar uma lead alternativa no roteiro, ou juntar e fechar o roteiro final."
---

# #06 — Revisão e roteiro final

**Entra:** todos os blocos escritos e aprovados (etapa #05).
**Sai:** `06-revisao.md` (o relatório e as decisões) e `06-vsl-final.md` (o roteiro).

Bloco a bloco, cada parte parece boa. A repetição só aparece quando se lê tudo junto. Esta etapa lê tudo junto.

## O script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vsl.py" <comando>
```

Se `${CLAUDE_PLUGIN_ROOT}` não estiver definido: `<pasta desta skill>/../../scripts/vsl.py`.

## Passo a passo

### 1. Rode o relatório

```bash
vsl.py status
vsl.py revisar
```

`revisar` grava `06-revisao.md` com oito seções. A primeira linha do arquivo traz o resultado: quantos pontos de `ATENÇÃO`, por tipo, e quantos pares para `VER`.

1. **Minutagem:** cada bloco contra o alvo do outline, e o total.
2. **Pendências entre colchetes.**
3. **Palavras proibidas e termos oficiais.**
4. **Números:** os que não estão na tese, no banco, no expert nem no outline; e valores parecidos na mesma unidade ("20 anos" num bloco e "21 anos" em outro).
5. **Repetição entre blocos:** trechos iguais, a mesma ideia em dois blocos, e argumento fora da casa dele no mapa.
6. **Estudos e fontes** contra o teto. Conta como estudo cada fonte nomeada e cada vez que o roteiro cita estudo sem dizer de quem é.
7. **Trechos idênticos aos dos concorrentes.**
8. **Leads alternativas.**

`ATENÇÃO` é o que o script considera problema: entra na lista de decisões. `VER` é a mesma ideia em dois blocos, que ele não sabe se é repetição ou o lembrete previsto no mapa: leia os dois trechos antes de decidir.

### 2. Leia o roteiro inteiro, na ordem

O script aponta; quem julga é você. Leia os blocos em sequência, como quem assiste, e marque o que ele não pega:

- a mesma explicação com outras palavras;
- o mesmo depoimento ou a mesma frase de efeito em dois lugares;
- promessa que muda de um bloco para outro (o prazo, o número);
- transição que não pega o gancho do bloco anterior;
- trecho que só existe porque estava na VSL de referência.

### 3. Monte a lista de decisões

Para cada ponto, uma linha com a sua proposta. Não aplique nada ainda.

| # | O que | Onde | Proposta |
|---|---|---|---|
| 1 | Lista dos alimentos dita por inteiro duas vezes | blocos 01 e 02 | Fica no 02, que é a casa dela. No 01 vira uma frase. |
| 2 | "82% recuperam 50% do peso" | bloco 06 | A tese diz 25%. Corrigir para o número da tese, ou conferir com o expert. |
| 3 | "Clica no botão aqui embaixo" | blocos 08, 09 e 10 | Manter: é chamada para a ação, repetida de propósito. |

Como decidir:

- **Argumento repetido:** fica no bloco em que ele mora, pelo mapa de argumentos. Nos outros, corta ou vira lembrete de uma frase.
- **Repetição de propósito** (chamada para a ação, bordão, o nome do mecanismo): pode ficar. Diga que é de propósito.
- **Número que diverge:** vale o da tese. Se o do bloco é que está certo, corrige-se a tese primeiro.
- **Número sem fonte:** ou o dado é real e vai para a tese ou para o `03-expert.md`, ou vira colchete.
- **Estudo acima do teto:** proponha qual sai. Fica o que sustenta ponto lógico; sai o que só enfeita.
- **Bloco fora da minutagem em mais de 10%:** diga quanto, e o que cortaria ou acrescentaria.

Mostre a lista ao usuário, agrupada do que mais pesa para o que menos pesa, e espere. Ele pode aceitar tudo, parte ou nada.

### 4. Aplique o que ele aprovou

- Mexa só nos trechos decididos, nos arquivos dos blocos.
- Depois de mexer num bloco: `vsl.py bloco NN`.
- Bloco alterado perde a aprovação. Mostre o que mudou (o antes e o depois do trecho) e registre de novo quando ele confirmar: `vsl.py aprovar bloco NN`.
- Rode `vsl.py revisar` outra vez. O relatório é reescrito; a seção **Decisões** no fim do arquivo é preservada. Anote ali o que foi cortado, de onde, e o que ficou de propósito.

### 5. Pendências para o expert

```bash
vsl.py pendencias
```

Entregue ao usuário a lista do que ainda está entre colchetes, pronta para ele mandar ao expert. Roteiro com colchete de dado não vai para a gravação.

### 6. Leads alternativas

Para cada lead alternativa, veja como o roteiro fica com ela no lugar da principal:

```bash
vsl.py revisar --lead 2
```

Se a lead adianta o que mora no bloco 02, o ajuste é **na lead**, e não no bloco 02, que serve a todas.

### 7. Junte o roteiro

```bash
vsl.py juntar
vsl.py juntar --lead 2
```

Gera `06-vsl-final.md` com o total de palavras, a duração e todos os blocos em ordem, sem as Notas. O script avisa se ainda há colchete ou bloco sem aprovação.

Mostre ao usuário o total, a duração, o que ficou pendente e onde está o arquivo. Quando ele aprovar:

```bash
vsl.py aprovar final
```

`aprovar final` só passa com todos os blocos aprovados, o arquivo final atualizado (rode `juntar` depois da última mudança) e nenhum dado entre colchetes. Se o usuário decidir fechar com pendência, conte a ele o que ficou e use `--mesmo-assim`.

## Depois da gravação (opcional)

Se o usuário trouxer a transcrição do vídeo gravado e quiser saber o que mudou em relação ao roteiro:

```bash
vsl.py contar "<transcrição do vídeo>"
```

Compare com o total do roteiro e leia os dois lado a lado. O que costuma mudar na gravação: lead trocada, número dito de outro jeito, trecho improvisado que repete outro bloco. Reporte só as diferenças.

## Não faça

- Não aplique corte sem o usuário aprovar.
- Não reescreva bloco inteiro para "melhorar o fluxo". Revisão é corte e ajuste pontual.
- Não troque número por conta própria: mostre a divergência.
- Não junte o roteiro escondendo os avisos do script.
