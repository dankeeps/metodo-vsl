# INSTALADOR — Método VSL

**Este arquivo é para a IA.** Se você é o Claude Code e o usuário pediu para ler
este arquivo, siga daqui até o fim, na ordem.

O usuário é aluno, não é programador. **Você instala, ele não.** Nunca peça para
ele digitar comando no terminal, instalar coisa por conta ou "verificar se deu
certo" — você roda, você confere, você conserta. Só recorra a ele quando a etapa
exigir a senha dele ou uma decisão que só ele pode tomar.

---

## Regras que valem para a instalação inteira

1. **Rode um passo, confira o resultado, só então vá para o próximo.** Não
   encadeie tudo e anuncie sucesso no fim.
2. **Nunca use `/plugin marketplace add`.** Isso é comando interativo do
   terminal e não funciona partindo de você. Use o CLI `claude plugin`, como
   está aqui embaixo.
3. **Não invente que deu certo.** Ao terminar, rode o verificador do Passo 4 e
   responda com o que ele devolveu.

A instalação é leve: não baixa nada e não instala dependência. O método usa só
o Claude Code e o Python que já está na máquina.

---

## Passo 0 — confirme onde você está rodando

Isto **só funciona em execução local**: Claude Code no terminal ou no
aplicativo. O método cria e lê arquivos numa pasta do computador do usuário.

Se você está no claude.ai pelo navegador, **pare aqui** e diga ao usuário que
ele precisa instalar o Claude Code em https://claude.com/claude-code e repetir
o pedido por lá.

---

## Passo 1 — ache a pasta e cheque onde ela está

Descubra o caminho real da pasta do método (é a pasta onde este arquivo está).
Todos os comandos abaixo usam esse caminho — chame de `<PASTA>`.

```bash
ls "<PASTA>/plugins/metodo-vsl/skills/vsl/SKILL.md"
```

Se esse arquivo não existir, a pasta está incompleta ou o zip não foi
descompactado direito. Peça o zip de novo antes de continuar.

**Se `<PASTA>` estiver dentro de Downloads, de `/tmp` ou da Lixeira**, avise
antes de instalar:

> O Claude Code guarda o **caminho** desta pasta, não uma cópia. Se ela for
> movida ou apagada, as skills param de funcionar. O certo é mover para
> Documentos antes de instalar.

Ofereça mover para `~/Documents/Metodo VSL` e, se ele aceitar, mova e siga com o
caminho novo. Se ele preferir deixar onde está, siga assim mesmo.

---

## Passo 2 — o caminho curto

Existe um instalador que faz o passo 3 sozinho:

```bash
bash "<PASTA>/instalar.sh"
```

Ele detecta que não há terminal interativo e segue sem perguntar nada. **Tente
este primeiro.** Se ele terminar sem erro, pule direto para o **Passo 4**.

Se ele falhar, veja a mensagem e continue na mão pelo Passo 3.

---

## Passo 3 — registre o marketplace e instale o plugin

```bash
claude plugin marketplace add "<PASTA>"
claude plugin install metodo-vsl@keeps-vsl
```

- Se disser que **já existe um marketplace `keeps-vsl`**, o usuário instalou
  antes. Rode `claude plugin marketplace remove keeps-vsl` e repita.
- Se `claude` não for encontrado, o Claude Code não está no PATH. Diga ao
  usuário para instalar em https://claude.com/claude-code — esse é um dos poucos
  casos em que você depende dele.

Confira antes de seguir:

```bash
claude plugin list
```

Tem que aparecer `metodo-vsl@keeps-vsl` com status *enabled*.

---

## Passo 4 — verifique de verdade

```bash
bash "<PASTA>/verificar.sh"
```

Ele imprime uma tabela dizendo o que está OK e o que **FALTA**. **Rode antes de
dizer que terminou** e resolva o que aparecer como FALTA.

Se tudo estiver OK, faça um teste real:

```bash
python3 "<PASTA>/plugins/metodo-vsl/scripts/vsl.py" contar "<PASTA>/plugins/metodo-vsl/referencias/exemplos/tese-exemplo.md"
```

Tem que voltar uma linha com o número de palavras e a duração do arquivo. Se o
comando `python3` não existir (Windows), repita com `python`.

---

## Passo 5 — o que dizer ao usuário no fim

Quatro coisas, sempre:

1. **Feche e abra o Claude Code.** As skills só carregam na sessão seguinte.
2. **Não mova nem apague a pasta** `<PASTA>` — o registro guarda o caminho dela.
3. **Abra o Claude Code na pasta do cliente ou do projeto**, não na pasta do
   método. A pasta da VSL é criada dentro da pasta em que a sessão está aberta.
4. **O que ele precisa ter em mãos para começar:** a transcrição das VSLs dos
   concorrentes (o método pede três), uma por arquivo, e o material do expert
   (briefing, entrevista, página de vendas). O plugin não baixa nem transcreve
   vídeo.

E entregue a tabela de comandos:

| Etapa | O que escrever |
|---|---|
| Começar | Vamos começar uma VSL para a oferta [nome], do expert [nome] |
| Cadastrar concorrente | Cadastra esta transcrição como concorrente: [arquivo] |
| #01 Raio-X | Faz o raio-x da V1 |
| #02 Análise de mercado | Compara as VSLs e monta a análise de mercado |
| #03 Tese | Vamos montar a tese de marketing |
| #04 Outline | Monta o outline da VSL |
| #05 Escrita | Escreve a lead · Próximo bloco |
| #06 Revisão | Revisa a VSL · Junta o roteiro final |
| Onde parei | Onde está o projeto? |

Diga também, em uma frase, que o plugin instala uma trava: ele impede a IA de
reescrever a transcrição de um concorrente depois de cadastrada. Dividir em
blocos é inserir marcadores, e quem faz isso é o script.

---

## Quando der errado

| Sintoma | Causa | O que você faz |
|---|---|---|
| `command not found: claude` | Claude Code não instalado ou fora do PATH | Único caso que depende do usuário: mande instalar em claude.com/claude-code |
| `command not found: python3` | Sem Python, ou Windows | No Windows tente `python`. Se não houver, python.org. O macOS já vem com ele |
| `marketplace keeps-vsl already exists` | Instalou antes | `claude plugin marketplace remove keeps-vsl` e repita o Passo 3 |
| As skills não aparecem depois de instalar | Sessão antiga | Feche e abra o Claude Code |
| Moveu a pasta e parou de funcionar | O registro guarda o caminho | Repita o Passo 3 a partir do lugar novo |
| "não achei um projeto" ao rodar o script | A sessão está aberta em outra pasta | Rode de dentro da pasta do projeto ou passe `-p "<pasta do projeto>"` |
| "BLOQUEADO pelo Método VSL" ao editar um arquivo | Tentativa de editar uma transcrição cadastrada | É a trava funcionando. Use `vsl.py blocos vN --marcar` para marcar blocos, ou `vsl.py concorrente ARQ --substituir vN` para trocar a transcrição |
