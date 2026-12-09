# INSTALADOR — System VSL 2.0 (Método VSL)

**Este arquivo é para a IA.** Se você é o Claude Code e o usuário pediu para
instalar este plugin (mandou o link do repositório ou pediu para ler este
arquivo), siga daqui até o fim, na ordem.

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
3. **Não diga que deu certo sem conferir.** Ao terminar, rode a verificação do
   Passo 3 e responda com o que ela devolveu.

A instalação é leve: não instala dependência. O método usa só o Claude Code e o
Python que já está na máquina.

---

## Passo 0 — confirme onde você está rodando

Isto **só funciona em execução local**: Claude Code no terminal ou no
aplicativo. O método cria e lê arquivos numa pasta do computador do usuário.

Se você está no claude.ai pelo navegador, **pare aqui** e diga ao usuário que
ele precisa instalar o Claude Code em https://claude.com/claude-code e repetir
o pedido por lá.

---

## Passo 1 — instale direto do GitHub

```bash
claude plugin install metodo-vsl --marketplace https://github.com/dankeeps/metodo-vsl
```

Esse comando registra o marketplace `keeps-vsl` e instala o plugin
`metodo-vsl`. O Claude Code guarda a própria cópia: o usuário não precisa
baixar nem guardar pasta nenhuma.

Confira:

```bash
claude plugin list
```

Tem que aparecer `metodo-vsl@keeps-vsl` com status *enabled*. Apareceu: vá para
o **Passo 3**.

Se não deu:

- **O comando não conhece `--marketplace`** (Claude Code antigo): rode em dois
  passos.

  ```bash
  claude plugin marketplace add dankeeps/metodo-vsl
  claude plugin install metodo-vsl@keeps-vsl
  ```

- **Já existe um marketplace `keeps-vsl`:** o usuário instalou antes. Rode
  `claude plugin marketplace update keeps-vsl` e depois
  `claude plugin install metodo-vsl@keeps-vsl`.
- **Sem rede, sem `git` ou sem acesso ao repositório:** vá para o Passo 2.
- **`claude` não foi encontrado:** o Claude Code não está no PATH. Diga ao
  usuário para instalar em https://claude.com/claude-code — esse é um dos poucos
  casos em que você depende dele.

---

## Passo 2 — só se o GitHub não funcionou: instale a partir da pasta

Serve para quem recebeu a pasta do método (um zip descompactado ou um
`git clone`). Descubra o caminho real dela (é a pasta onde este arquivo está) e
chame de `<PASTA>`.

```bash
ls "<PASTA>/plugins/metodo-vsl/skills/vsl/SKILL.md"
```

Se esse arquivo não existir, a pasta está incompleta ou o zip não foi
descompactado direito. Peça o zip de novo antes de continuar.

**Se `<PASTA>` estiver dentro de Downloads, de `/tmp` ou da Lixeira**, avise
antes de instalar:

> Instalando pela pasta, o Claude Code guarda o **caminho** dela, não uma cópia.
> Se ela for movida ou apagada, as skills param de funcionar. O certo é mover
> para Documentos antes de instalar.

Ofereça mover para `~/Documents/Metodo VSL` e, se ele aceitar, mova e siga com o
caminho novo. Se ele preferir deixar onde está, siga assim mesmo.

O instalador faz o resto sozinho (ele detecta que não há terminal interativo e
segue sem perguntar nada):

```bash
bash "<PASTA>/instalar.sh"
```

Se ele falhar, veja a mensagem e faça na mão:

```bash
claude plugin marketplace add "<PASTA>"
claude plugin install metodo-vsl@keeps-vsl
claude plugin list
```

Se disser que já existe um marketplace `keeps-vsl`, rode
`claude plugin marketplace remove keeps-vsl` e repita.

---

## Passo 3 — verifique de verdade

Ache o script do método onde o Claude Code instalou o plugin e rode um teste
real:

```bash
find ~/.claude/plugins -name vsl.py -path "*metodo-vsl*" 2>/dev/null | head -1
python3 "<o caminho que o find devolveu>" ajuda
```

Tem que voltar a lista de comandos do método. Se o comando `python3` não
existir (Windows), repita com `python`. O script precisa do Python 3.9 ou mais
novo.

Se você instalou pela pasta (Passo 2), rode também o verificador, que imprime
uma tabela com o que está OK e o que **FALTA**:

```bash
bash "<PASTA>/verificar.sh"
```

**Rode a verificação antes de dizer que terminou** e resolva o que faltar.

---

## Passo 4 — o que dizer ao usuário no fim

Três coisas, sempre:

1. **Feche e abra o Claude Code.** As skills só carregam na sessão seguinte.
2. **Abra o Claude Code na pasta do cliente ou do projeto.** A pasta da VSL é
   criada dentro da pasta em que a sessão está aberta.
3. **O que ele precisa ter em mãos para começar:** a transcrição das VSLs dos
   concorrentes (o método pede três), uma por arquivo, e o material do expert
   (briefing, entrevista, página de vendas). O plugin não baixa nem transcreve
   vídeo.

Se a instalação foi pela pasta (Passo 2), diga também: **não mova nem apague a
pasta** `<PASTA>` — o registro guarda o caminho dela.

E entregue a tabela de comandos:

| Fase | O que escrever |
|---|---|
| Começar | Vamos fazer uma VSL (dá para dizer junto a oferta e o expert) |
| Cadastrar concorrente | Cadastra esta transcrição como concorrente: [arquivo] |
| #01 Raio-x | Faz o raio-x da V1 |
| #02 Análise de mercado | Compara as VSLs e monta a análise de mercado |
| #03 Tese de marketing | Vamos montar a tese de marketing (o outline é montado junto, no mesmo arquivo) |
| #04 Escrita | Escreve a lead · Próximo bloco |
| #05 Revisão | Revisa a VSL · Junta o roteiro final |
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
| O repositório não é encontrado ou pede senha | Sem acesso ao repositório no GitHub | Peça ao usuário a pasta do método (zip) e siga pelo Passo 2 |
| `marketplace keeps-vsl already exists` | Instalou antes | `claude plugin marketplace update keeps-vsl` e instale de novo; pela pasta, `claude plugin marketplace remove keeps-vsl` e repita o Passo 2 |
| As skills não aparecem depois de instalar | Sessão antiga | Feche e abra o Claude Code |
| Instalou pela pasta, moveu a pasta e parou de funcionar | O registro guarda o caminho | Repita o Passo 2 a partir do lugar novo |
| "não achei um projeto" ao rodar o script | A sessão está aberta em outra pasta | Rode de dentro da pasta do projeto ou passe `-p "<pasta do projeto>"` |
| "BLOQUEADO pelo Método VSL" ao editar um arquivo | Tentativa de editar uma transcrição cadastrada | É a trava funcionando. Use `vsl.py blocos vN --marcar` para marcar blocos, ou `vsl.py concorrente ARQ --substituir vN` para trocar a transcrição |
