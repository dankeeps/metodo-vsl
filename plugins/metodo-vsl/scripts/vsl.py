#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vsl.py — a parte mecânica do Método VSL.

O que não pode depender de "confiar no chat" fica aqui:

  - marcar os blocos na transcrição SEM reescrever o texto;
  - conferir, frase por frase, se cada citação existe mesmo na transcrição;
  - medir palavras e minutagem de cada bloco;
  - comparar a estrutura dos concorrentes lado a lado;
  - travar a escrita enquanto a tese (com o outline dentro dela) não está completa;
  - achar repetição entre blocos, palavra proibida e estudo acima do teto;
  - listar o que ficou entre [COLCHETES];
  - juntar o roteiro final.

Só biblioteca padrão. Python 3.9 ou mais novo.

    python3 vsl.py ajuda
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import re
import shutil
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

PPM = 150.0  # palavras por minuto (o mesmo padrão da skill de modelagem)

MANIFESTO = "projeto.json"
DIR_CONC = "01-concorrentes"
ARQ_ORIGINAL = ".original.md"  # cópia intocada da transcrição, guardada no cadastro (para desfazer marcação)
ARQ_MERCADO = "02-mercado.md"
ARQ_EXPERT = "03-expert.md"
ARQ_TESE = "03-tese.md"  # a tese de marketing, com o outline dentro dela
ARQ_ARGS = "03-argumentos.md"
DIR_BLOCOS = "04-blocos"
DIR_LEADS = "leads"
ARQ_REVISAO = "05-revisao.md"
ARQ_FINAL = "05-vsl-final.md"

RAIZ_PLUGIN = Path(__file__).resolve().parent.parent
DIR_MODELOS = RAIZ_PLUGIN / "modelos"


# --------------------------------------------------------------------------
# utilidades de texto
# --------------------------------------------------------------------------

def erro(msg: str, codigo: int = 1):
    sys.stderr.write("ERRO: " + msg.rstrip() + "\n")
    sys.exit(codigo)


def sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


RE_TOK = re.compile(r"[^\W_]+", re.UNICODE)
RE_PALAVRA = re.compile(r"\w+(?:[-'’]\w+)*")  # mesma regra do contar.py da skill de modelagem


def tokeniza(texto: str):
    """(tokens normalizados, início de cada token no texto, fim de cada token)."""
    toks, ini, fim = [], [], []
    for m in RE_TOK.finditer(texto):
        t = re.sub(r"[^a-z0-9]", "", sem_acento(m.group(0)).lower())
        if t:
            toks.append(t)
            ini.append(m.start())
            fim.append(m.end())
    return toks, ini, fim


def norm(texto: str) -> str:
    return " ".join(tokeniza(texto)[0])


def conta_palavras(texto: str) -> int:
    return len(RE_PALAVRA.findall(texto))


def mmss(segundos: float) -> str:
    segundos = int(round(segundos))
    return "%d:%02d" % (segundos // 60, segundos % 60)


def dur(palavras: int, ppm: float = PPM) -> str:
    return mmss(palavras / ppm * 60.0)


def milhar(n: int) -> str:
    return ("%d" % n) if n < 1000 else format(n, ",d").replace(",", ".")


def slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", sem_acento(s).lower()).strip("-")
    return s[:40] or "sem-nome"


def corta(s: str, n: int = 110) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def tira_escapes(s: str) -> str:
    """Tira as barras que o Google Docs / Markdown põe antes de pontuação (R\\$ 297, 1\\.)."""
    return re.sub(r"\\([\\`*_{}\[\]()#+\-.!$>~|])", r"\1", s)


STOP = set("""
a o as os um uma uns umas de da do das dos em no na nos nas por para pra pro pras pros com sem sob sobre
entre ate apos desde que e ou mas porque pois se como quando onde quem qual quais nao sim ja so tambem
muito muita muitos muitas mais menos tao bem mal eu tu voce voces ele ela eles elas me te lhe meu minha
meus minhas seu sua seus suas teu tua nosso nossa dele dela deles delas esse essa esses essas este esta
estes estas isso isto aquilo aquele aquela aqueles aquelas la aqui ai ali entao agora depois antes hoje
ainda sempre nunca todo toda todos todas tudo nada cada outro outra outros outras mesmo mesma mesmos
mesmas ser sou era foi sao eram foram seja sendo estar estou estao estava estavam ter tenho tem tinha
tinham teve vai vou vao ir fazer faz fiz fez feito pode podem posso poder quer quero queria dizer disse
diz ver vi veja vem vir dar deu ha existe coisa coisas gente ne ta to num numa dum duma ao aos pelo pela
pelos pelas the of and to in for is es sera seria vez vezes dia dias so ate dele nisso nesse nessa neste
nesta desse dessa deste desta disso daqui dai tipo assim algo alguem alguma algum alguns algumas qualquer
""".split())


# --------------------------------------------------------------------------
# markdown
# --------------------------------------------------------------------------

RE_H = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RE_COMENT = re.compile(r"<!--.*?-->", re.S)


def titulo_norm(t: str) -> str:
    t = re.sub(r"[*_`]", "", tira_escapes(t))
    return " ".join(sem_acento(t).upper().split())


def casa_titulo(tn: str, alias: str) -> bool:
    if tn == alias:
        return True
    if tn.startswith(alias):
        resto = tn[len(alias):]
        return resto[:1] in (" ", "(", ",", "-", "–", "—") and not resto.lstrip().startswith(":")
    return False


def classifica(tn: str, spec) -> str:
    """Devolve a chave da seção (pelo alias mais longo que casar) ou ''."""
    melhor, tam = "", 0
    for item in spec:
        for alias in item[1]:
            if len(alias) > tam and casa_titulo(tn, alias):
                melhor, tam = item[0], len(alias)
    return melhor


def divide_secoes(md: str, spec) -> dict:
    """chave -> corpo (até o próximo título que também seja uma seção conhecida)."""
    out, atual, buf = {}, None, []
    for linha in md.splitlines():
        m = RE_H.match(linha)
        if m:
            chave = classifica(titulo_norm(m.group(2)), spec)
            if chave:
                if atual is not None:
                    out.setdefault(atual, "")
                    out[atual] += "\n".join(buf) + "\n"
                atual, buf = chave, []
                continue
        if atual is not None:
            buf.append(linha)
    if atual is not None:
        out.setdefault(atual, "")
        out[atual] += "\n".join(buf) + "\n"
    return out


RE_COLCHETE = re.compile(r"\[([^\[\]\n]{1,160})\](?!\()")
# indicação de gravação: [CENA: mostra o prato], [TELA: gráfico], [B-ROLL …]. Não é dado pendente.
RE_CENA = re.compile(r"(?:CENA|TELA|MOSTRAR?|B-?ROLL|CORTE|CORTA|GRAVACAO|DIRECAO|VISUAL|IMAGEM|VIDEO|AUDIO|SOM|"
                     r"PAUSA|LETTERING|LEGENDA|TRILHA|INSERT|INSERIR)\b")


def colchetes(texto: str):
    """[(conteúdo, tipo, posição)] — tipo: 'falta', 'campo' (dado que falta) ou 'cena' (indicação de gravação)."""
    achados = []
    for m in RE_COLCHETE.finditer(texto):
        c = m.group(1).strip()
        if c in ("", "x", "X", "...", "…"):
            continue
        if re.fullmatch(r"(?:BLOCO )?\d+(?:\.\d+)*", c):
            continue
        letras = [ch for ch in c if ch.isalpha()]
        if not letras:
            continue
        maius = sum(1 for ch in letras if ch.isupper())
        if sem_acento(c).upper().startswith("FALTA"):
            tipo = "falta"
        elif RE_CENA.match(sem_acento(c).upper()):
            tipo = "cena"
        elif maius / float(len(letras)) >= 0.6:
            tipo = "campo"
        else:
            tipo = "cena"
        achados.append((c, tipo, m.start()))
    return achados


def sem_cena(txt: str) -> str:
    """O texto falado: tira as indicações de gravação ([CENA: …]). Os dados pendentes ([PREÇO]) ficam."""
    def troca(mm):
        achado = colchetes(mm.group(0))
        return "" if (achado and achado[0][1] == "cena") else mm.group(0)
    out = RE_COLCHETE.sub(troca, txt)
    out = re.sub(r"[ \t]+\n", "\n", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def so_fala(txt: str) -> str:
    """Só o que é dito em voz alta: sem indicação de gravação e sem dado pendente entre colchetes."""
    def troca(mm):
        return "" if colchetes(mm.group(0)) else mm.group(0)
    out = RE_COLCHETE.sub(troca, txt)
    out = re.sub(r"[ \t]+\n", "\n", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def conteudo_util(txt: str) -> str:
    """O que sobra de uma seção tirando títulos, comentários, rótulos vazios e cabeçalho de tabela."""
    txt = RE_COMENT.sub("", txt)
    util, em_tabela = [], False
    for linha in txt.splitlines():
        s = linha.strip()
        if not s:
            em_tabela = False
            continue
        if s.startswith("|"):
            if not em_tabela:  # primeira linha da tabela = cabeçalho
                em_tabela = True
                continue
            if re.fullmatch(r"\|?[\s:|-]+\|?", s):
                continue
            cels = [c.strip() for c in s.strip("|").split("|")]
            util.extend(c for c in cels[1:] if c)
            continue
        em_tabela = False
        if s.startswith("#") or re.fullmatch(r"[-*_]{3,}", s):
            continue
        s2 = re.sub(r"^(?:[-*>+]|\d+[.)])\s+", "", s)
        s2 = re.sub(r"^\*\*[^*]{1,80}:\*\*", "", s2).strip()  # rótulo "**Ângulo:**"
        s2 = re.sub(r"^\*\*[^*]{1,80}\*\*:?$", "", s2).strip()  # subtítulo em negrito sozinho
        if s2:
            util.append(s2)
    return " ".join(util)


def preenchida(txt: str, minimo: int = 25) -> str:
    """'ok', 'falta' (só tem [FALTA]/[CAMPO]) ou 'vazia'."""
    util = conteudo_util(txt)
    limpo = RE_COLCHETE.sub("", util)
    if len(norm(limpo)) >= minimo:
        return "ok"
    if any(t in ("falta", "campo") for _, t, _ in colchetes(util)):
        return "falta"
    return "vazia"


def tabelas(txt: str):
    """Lista de tabelas; cada tabela é uma lista de dicts {coluna normalizada: valor}."""
    txt = RE_COMENT.sub("", txt)
    out, cab, linhas = [], None, []
    for linha in txt.splitlines() + [""]:
        s = linha.strip()
        if s.startswith("|"):
            if re.fullmatch(r"\|?[\s:|-]+\|?", s):
                continue
            cels = [tira_escapes(c.strip()) for c in s.strip("|").split("|")]
            if cab is None:
                cab = [norm(c) or "c%d" % i for i, c in enumerate(cels)]
            else:
                cels += [""] * (len(cab) - len(cels))
                linhas.append(dict(zip(cab, cels)))
        else:
            if cab is not None:
                out.append(linhas)
            cab, linhas = None, []
    return out


def coluna(linha: dict, *pistas: str) -> str:
    for p in pistas:
        for k, v in linha.items():
            if k == p:
                return v
    for p in pistas:
        for k, v in linha.items():
            if p in k:
                return v
    return ""


def limpa_md(s: str) -> str:
    s = re.sub(r"\*\*|__|`", "", tira_escapes(s))
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s).strip()


# --------------------------------------------------------------------------
# projeto
# --------------------------------------------------------------------------

def acha_projeto(arg) -> Path:
    if arg:
        p = Path(arg).expanduser().resolve()
        if p.is_file():
            p = p.parent
        if not (p / MANIFESTO).exists():
            erro("não achei %s em %s" % (MANIFESTO, p))
        return p
    aqui = Path.cwd()
    for cand in [aqui] + list(aqui.parents)[:3]:
        if (cand / MANIFESTO).exists():
            return cand
    filhos = sorted(x.parent for x in aqui.glob("*/" + MANIFESTO))
    if len(filhos) == 1:
        return filhos[0]
    if not filhos:
        erro("não achei nenhum projeto aqui. Crie um com:  vsl.py novo \"Nome da oferta\"  "
             "ou aponte a pasta com -p.")
    erro("há mais de um projeto nesta pasta. Diga qual com -p:\n  " + "\n  ".join(str(f) for f in filhos))


def le_manifesto(p: Path) -> dict:
    try:
        m = json.loads((p / MANIFESTO).read_text(encoding="utf-8"))
    except Exception as e:  # noqa
        erro("não consegui ler %s: %s" % (p / MANIFESTO, e))
    if m.get("metodo") != "vsl":
        erro("%s não é um projeto do Método VSL." % (p / MANIFESTO))
    m.setdefault("concorrentes", [])
    m.setdefault("aprovacoes", {})
    m.setdefault("ppm", PPM)
    return m


def grava_manifesto(p: Path, m: dict):
    (p / MANIFESTO).write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def le(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8") if caminho.exists() else ""


def acha_conc(m: dict, ref: str) -> dict:
    r = sem_acento(ref).lower().strip()
    for c in m["concorrentes"]:
        if r in (c["tag"].lower(), c["pasta"].lower(), slug(c["nome"])):
            return c
    for c in m["concorrentes"]:
        if r and (r in c["pasta"].lower() or r in sem_acento(c["nome"]).lower()):
            return c
    erro("concorrente '%s' não existe. Cadastrados: %s"
         % (ref, ", ".join("%s (%s)" % (c["tag"], c["nome"]) for c in m["concorrentes"]) or "nenhum"))


def copia_modelo(nome: str, destino: Path, campos: dict):
    origem = DIR_MODELOS / nome
    if not origem.exists():
        erro("modelo não encontrado: %s" % origem)
    txt = origem.read_text(encoding="utf-8")
    for k, v in campos.items():
        txt = txt.replace("{{%s}}" % k, v)
    destino.write_text(txt, encoding="utf-8")


def digital_arquivos(*caminhos: Path) -> str:
    h = hashlib.sha256()
    for c in caminhos:
        h.update(c.read_bytes() if c.exists() else b"")
    return h.hexdigest()[:16]


def linhas_da_tese(md: str):
    """Cada linha do 03-tese.md com a seção a que pertence: [(linha, chave, é o título da seção)].

    O arquivo tem a tese e, no mesmo lugar, o outline. Dentro de TÓPICOS POR BLOCO, um título mais fundo que o
    da seção é um grupo de tópicos ("### 04 Oferta"), e não o começo de outra seção.
    """
    out, atual, nivel = [], None, 0
    for linha in md.splitlines():
        mh = RE_H.match(linha)
        if mh and not (atual == "topicos" and len(mh.group(1)) > nivel):
            chave = classifica(titulo_norm(mh.group(2)), SEC_ARQ_TESE)
            if chave:
                atual, nivel = chave, len(mh.group(1))
                out.append((linha, atual, True))
                continue
        out.append((linha, atual, False))
    return out


def secoes_da_tese(md: str) -> dict:
    """chave -> corpo, para as seções da tese e do outline que mora no mesmo arquivo."""
    out = {}
    for linha, chave, titulo in linhas_da_tese(md):
        if chave is None:
            continue
        out.setdefault(chave, "")
        if not titulo:
            out[chave] += linha + "\n"
    return out


def tese_sem_proibidas(md: str) -> str:
    """A tese sem o corpo da seção PALAVRAS PROIBIDAS (a lista cresce durante a escrita, a cada veto)."""
    return "\n".join(l.rstrip() for l, chave, titulo in linhas_da_tese(md) if titulo or chave != "proibidas").strip()


def digital_de(chave: str, arqs) -> str:
    """Impressão do que foi aprovado.

    Tese: a lista de PALAVRAS PROIBIDAS (no outline) fica de fora, para um veto no meio da escrita não desfazer
    a aprovação.
    Bloco e lead: vale o roteiro (a fala e as indicações de gravação). Mexer só nas Notas não desfaz a aprovação.
    """
    if chave == "tese":
        h = hashlib.sha256(tese_sem_proibidas(le(arqs[0])).encode("utf-8"))
        for c in arqs[1:]:
            h.update(b"\0" + (c.read_bytes() if c.exists() else b""))
        return h.hexdigest()[:16]
    if chave.startswith(("bloco:", "lead:")):
        return hashlib.sha256(texto_do_bloco(le(arqs[0])).encode("utf-8")).hexdigest()[:16]
    return digital_arquivos(*arqs)


# --------------------------------------------------------------------------
# transcrição e marcadores
# --------------------------------------------------------------------------

RE_MARCADOR = re.compile(r"^#{2,6} \[(?:BLOCO )?(\d+(?:\.\d+)*)\] ?(.*)$")


def remove_marcadores(texto: str) -> str:
    return "\n".join(l for l in texto.splitlines() if not RE_MARCADOR.match(l))


def impressao(texto: str) -> str:
    """Digital do texto falado: ignora marcadores e diferença de espaço/quebra de linha, e só isso."""
    return hashlib.sha256(" ".join(remove_marcadores(texto).split()).encode("utf-8")).hexdigest()


def segmenta(texto: str):
    """[((num, nome) ou None, trecho)] na ordem do arquivo. O trecho vai até o próximo marcador."""
    segs, atual, buf = [], None, []
    for linha in texto.splitlines():
        m = RE_MARCADOR.match(linha)
        if m:
            segs.append((atual, "\n".join(buf)))
            atual, buf = (m.group(1), m.group(2).strip()), []
        elif linha.startswith("# "):
            continue  # título do arquivo não é fala
        else:
            buf.append(linha)
    segs.append((atual, "\n".join(buf)))
    return [(cab, t) for cab, t in segs if cab is not None or t.strip()]


def blocos_principais(texto: str):
    """[{num, nome, palavras, subs:[{num,nome,palavras}], texto}] só do nível 1, na ordem."""
    blocos, por_num = [], {}
    for cab, trecho in segmenta(texto):
        if cab is None:
            if conta_palavras(trecho):
                b = {"num": "0", "nome": "(antes do primeiro bloco)", "palavras": 0, "subs": [], "texto": ""}
                blocos.append(b)
                por_num["0"] = b
                b["palavras"] += conta_palavras(trecho)
                b["texto"] += trecho + "\n"
            continue
        num, nome = cab
        topo = num.split(".")[0]
        if "." not in num:
            b = {"num": num, "nome": nome, "palavras": 0, "subs": [], "texto": ""}
            blocos.append(b)
            por_num[num] = b
        else:
            b = por_num.get(topo)
            if b is None:
                b = {"num": topo, "nome": "(sem nome)", "palavras": 0, "subs": [], "texto": ""}
                blocos.append(b)
                por_num[topo] = b
            b["subs"].append({"num": num, "nome": nome, "palavras": conta_palavras(trecho)})
        b["palavras"] += conta_palavras(trecho)
        b["texto"] += trecho + "\n"
    return blocos


def indice(toks):
    d = defaultdict(list)
    for i, t in enumerate(toks):
        d[t].append(i)
    return d


def acha_exato(toks, q, inicio: int = 0) -> int:
    n = len(q)
    if not n:
        return -1
    prim = q[0]
    for i in range(max(0, inicio), len(toks) - n + 1):
        if toks[i] == prim and toks[i:i + n] == q:
            return i
    return -1


def melhor_janela(toks, idx, q, inicio: int = 0):
    """Melhor trecho parecido com q. Devolve (semelhança 0..1, posição)."""
    n = len(q)
    if n == 0 or not toks:
        return 0.0, -1
    raros = sorted(set(q), key=lambda t: len(idx[t]) if t in idx else 10 ** 9)[:5]
    cands = set()
    for t in raros:
        if t not in idx:
            continue
        offs = [i for i, x in enumerate(q) if x == t][:2]
        for pt in idx[t][:400]:
            for off in offs:
                for delta in (-1, 0, 1):
                    s = pt - off + delta
                    if inicio <= s < len(toks):
                        cands.add(max(0, s))
    melhor, qset = (0.0, -1), set(q)
    minimo = max(2, int(0.5 * len(qset)))
    for s in cands:
        w = toks[s:s + n]
        if len(qset & set(w)) < minimo:
            continue
        r = difflib.SequenceMatcher(None, q, w, autojunk=False).ratio()
        if r > melhor[0]:
            melhor = (r, s)
    return melhor


RE_NUM_LINHA = re.compile(r"^(\d+(?:\.\d+)*)[.):]?\s+(.*)$")
RE_ASPAS = re.compile(r"[“\"«]([^“”\"«»\n]{2,600})[”\"»]")


def mapa_do_texto(txt: str):
    """Lê uma lista de blocos: número, nome e a primeira frase (âncora) entre aspas.

    Aceita o formato do raio-x:
        #### 1. LEAD
        > “primeira frase do bloco”
        - **1.1 Regras do desafio:** “primeira frase”
    e o formato enxuto, uma linha por bloco:
        1 | LEAD | primeira frase do bloco
    """
    entradas, atual = [], None
    for bruta in RE_COMENT.sub("", txt).splitlines():
        if "|" in bruta and not bruta.strip().startswith("|"):
            cels = [c.strip() for c in bruta.split("|")]
            if len(cels) >= 3 and re.fullmatch(r"\d+(?:\.\d+)*", cels[0]):
                anc = "|".join(cels[2:]).strip().strip("“”\"«»")
                atual = {"num": cels[0], "nome": limpa_md(cels[1]), "ancora": anc}
                entradas.append(atual)
                continue
        limpa = limpa_md(re.sub(r"^[\s#>*+-]+", "", bruta))
        tn = sem_acento(limpa).upper()
        if tn.startswith(("PONTOS DE ATENCAO", "MINUTAGEM")):
            break
        m = RE_NUM_LINHA.match(limpa)
        if m and not bruta.strip().startswith("|"):
            resto = m.group(2)
            dois_pontos = re.search(r":\s*(?=[“\"«])", resto)  # o nome pode ter aspas: Teste do “atropelada”: “Quer ver?…”
            if dois_pontos:
                nome = resto[: dois_pontos.start()]
                asp = RE_ASPAS.search(resto, dois_pontos.end())
            else:
                asp = RE_ASPAS.search(resto)
                nome = resto[: asp.start()] if asp else resto
            nome = nome.strip().rstrip(":").strip()
            atual = {"num": m.group(1), "nome": nome, "ancora": asp.group(1).strip() if asp else ""}
            entradas.append(atual)
        elif atual is not None and not atual["ancora"]:
            asp = RE_ASPAS.search(limpa)
            if asp:
                atual["ancora"] = asp.group(1).strip()
    return entradas


def linha_marcador(e: dict) -> str:
    prof = e["num"].count(".")
    nome = " ".join(e["nome"].split())
    if prof == 0:
        return "## [BLOCO %s] %s" % (e["num"], nome.upper())
    return "%s [%s] %s" % ("#" * min(6, 2 + prof), e["num"], nome)


def texto_sem_marcadores(pasta: Path, c: dict, atual: str) -> str:
    """A transcrição sem marcador nenhum, com as quebras de linha do cadastro.

    Sai da cópia guardada quando a VSL foi cadastrada. Em projeto antigo, sem a cópia, sai do arquivo atual
    (aí as linhas em branco deixadas por uma marcação anterior continuam lá)."""
    orig = le(pasta / ARQ_ORIGINAL)
    if orig and impressao(orig) == c.get("impressao"):
        return orig
    return remove_marcadores(atual)


def marca(texto: str, entradas, base=None):
    """Insere os marcadores. Devolve (texto novo, relatório, problemas)."""
    if base is None:
        base = remove_marcadores(texto)
    toks, ini, _ = tokeniza(base)
    primeiro = 0
    m = re.match(r"\s*#[^\n]*\n", base)
    if m:
        primeiro = sum(1 for x in ini if x < m.end())
    idx = indice(toks)
    cursor, problemas, relatorio = primeiro, [], []
    for e in entradas:
        if not e["ancora"]:
            continue
        q = tokeniza(e["ancora"])[0]
        if len(q) < 3:
            problemas.append("%s %s: âncora curta demais (“%s”). Use a primeira frase inteira do bloco."
                             % (e["num"], e["nome"], e["ancora"]))
            continue
        k = acha_exato(toks, q[:12], cursor)
        if k < 0:  # só vale frase literal: marcador em trecho "parecido" pode cair no meio de uma frase
            antes = acha_exato(toks, q[:12], primeiro)
            if antes >= 0:
                problemas.append("%s %s: a frase existe, mas ANTES do bloco anterior — a ordem dos blocos "
                                 "no raio-x não bate com a do vídeo. No raio-x: “%s”"
                                 % (e["num"], e["nome"], corta(e["ancora"], 90)))
            else:
                r2, s2 = melhor_janela(toks, idx, q[:14], primeiro)
                dica = ""
                if s2 >= 0 and r2 >= 0.45:
                    dica = " Na transcrição, o mais parecido (%d%%) é: “%s”" % (
                        round(r2 * 100), corta(base[ini[s2]: ini[min(s2 + 14, len(ini) - 1)]], 110))
                problemas.append("%s %s: a frase não está assim na transcrição. No raio-x: “%s”.%s"
                                 % (e["num"], e["nome"], corta(e["ancora"], 90), dica))
            continue
        e["tok"], e["modo"] = k, "exata"
        cursor = k
    for i, e in enumerate(entradas):
        if "tok" in e or e["ancora"]:
            continue
        filhos = [x for x in entradas[i + 1:] if x["num"].startswith(e["num"] + ".") and "tok" in x]
        if filhos:
            e["tok"], e["modo"] = filhos[0]["tok"], "do sub-bloco " + filhos[0]["num"]
        else:
            problemas.append("%s %s: sem a primeira frase entre aspas." % (e["num"], e["nome"]))
    if problemas:
        return None, relatorio, problemas
    marcados = [e for e in entradas if "tok" in e]
    if not marcados:
        return None, relatorio, ["nenhum bloco com primeira frase entre aspas foi encontrado."]
    ins = defaultdict(list)
    for e in marcados:
        off = ini[e["tok"]]
        while off > 0 and base[off - 1] in "\"“‘«([¿¡":
            off -= 1
        antes_ = base[:off].rstrip(" \t")
        if antes_ and antes_[-1] not in ".!?…:;\n\"”’»)]":
            e["modo"] += " · MEIO DE FRASE: “…%s ▸ %s…”" % (
                antes_[-40:].replace("\n", " "), base[off:off + 40].replace("\n", " "))
        ins[off].append(linha_marcador(e))
        relatorio.append("%-8s %-34s %s" % (e["num"], corta(e["nome"], 34), e["modo"]))
    partes, ant = [], 0
    for off in sorted(ins):
        partes.append(base[ant:off].rstrip())
        partes.append("\n\n" + "\n\n".join(ins[off]) + "\n\n")
        ant = off
        while ant < len(base) and base[ant] in " \t\r\n":
            ant += 1
    partes.append(base[ant:].rstrip() + "\n")
    novo = "".join(partes).lstrip("\n")
    return novo, relatorio, []


def srt_para_texto(bruto: str) -> str:
    linhas = []
    for l in bruto.splitlines():
        s = l.strip()
        if not s or s.isdigit() or "-->" in s or s.upper().startswith(("WEBVTT", "NOTE", "KIND:", "LANGUAGE:")):
            continue
        s = re.sub(r"<[^>]+>", "", s).strip()
        if s and (not linhas or linhas[-1] != s):
            linhas.append(s)
    frases = re.split(r"(?<=[.!?…])\s+", " ".join(linhas))
    paragrafos = [" ".join(frases[i:i + 5]) for i in range(0, len(frases), 5)]
    return "\n\n".join(p for p in paragrafos if p.strip())


# --------------------------------------------------------------------------
# fontes (transcrições prontas para busca)
# --------------------------------------------------------------------------

def prepara_fonte(texto: str, nome: str = "") -> dict:
    fala, toks, ini, fim, marcas = "", [], [], [], []
    for cab, trecho in segmenta(texto):
        if cab is not None:
            marcas.append((len(toks), cab[0], cab[1]))
        base = len(fala)
        t, i, f = tokeniza(trecho)
        toks.extend(t)
        ini.extend(x + base for x in i)
        fim.extend(x + base for x in f)
        fala += trecho + "\n"
    return {"nome": nome, "fala": fala, "toks": toks, "ini": ini, "fim": fim,
            "str": " " + " ".join(toks) + " ", "idx": indice(toks), "marcas": marcas}


def fontes_concorrentes(p: Path, m: dict) -> dict:
    out = {}
    for c in m["concorrentes"]:
        t = p / DIR_CONC / c["pasta"] / "transcricao.md"
        if t.exists():
            out[c["tag"]] = prepara_fonte(le(t), c["nome"])
    return out


def procura(fonte: dict, q):
    """('exata' | 'quase' | 'nao', posição do token, semelhança)."""
    s = " " + " ".join(q) + " "
    i = fonte["str"].find(s)
    if i >= 0:
        return "exata", fonte["str"].count(" ", 0, i + 1) - 1, 1.0
    if len(q) < 5:
        return "nao", -1, 0.0
    r, st = melhor_janela(fonte["toks"], fonte["idx"], q)
    if r >= 0.85:
        return "quase", st, r
    return "nao", st, r


def onde(fonte: dict, pos: int) -> str:
    topo = ""
    for ini_tok, num, nome in fonte["marcas"]:
        if ini_tok <= pos and "." not in num:
            topo = "bloco %s %s" % (num, nome)
    return topo or "sem bloco marcado"


def trecho_original(fonte: dict, pos: int, n: int) -> str:
    if pos < 0 or pos >= len(fonte["toks"]):
        return ""
    ultimo = min(pos + n, len(fonte["toks"])) - 1
    return fonte["fala"][fonte["ini"][pos]: fonte["fim"][ultimo]]


def citacoes_de(linha: str):
    """Citações entre aspas de uma linha, já quebradas em partes onde há reticências."""
    linha = tira_escapes(linha)
    out = []
    for m in RE_ASPAS.finditer(linha):
        bruto = m.group(1).strip()
        partes = [x for x in re.split(r"\s*(?:\[\.\.\.\]|\(\.\.\.\)|\.\.\.|…)\s*", bruto) if x.strip()]
        out.append((bruto, partes or [bruto]))
    return out


# --------------------------------------------------------------------------
# especificação dos arquivos
# --------------------------------------------------------------------------

SEC_RAIOX = [
    ("angulo", ["ANGULO DE MERCADO", "ANGULO"], "ÂNGULO DE MERCADO"),
    ("sofisticacao", ["NIVEL DE SOFISTICACAO", "SOFISTICACAO"], "NÍVEL DE SOFISTICAÇÃO"),
    ("formato", ["FORMATO"], "FORMATO"),
    ("blocos", ["BLOCOS DA VSL", "OUTLINE DA VSL"], "BLOCOS DA VSL (ORDEM)"),
    ("mec_problema", ["MECANISMO DO PROBLEMA"], "MECANISMO DO PROBLEMA"),
    ("mec_solucao", ["MECANISMO DA SOLUCAO"], "MECANISMO DA SOLUÇÃO"),
    ("pontos", ["PONTOS LOGICOS"], "PONTOS LÓGICOS"),
    ("provas", ["PROVAS"], "PROVAS"),
    ("entregaveis", ["ENTREGAVEIS"], "ENTREGÁVEIS"),
    ("one_belief", ["ONE BELIEF", "ONE BELIEVE"], "ONE BELIEVE"),
    ("promessas", ["PROMESSAS"], "PROMESSAS"),
    ("dores", ["DORES"], "DORES"),
    ("desejos", ["DESEJOS"], "DESEJOS"),
    ("crencas", ["CRENCAS"], "CRENÇAS, OBJEÇÕES E PRECONCEITOS"),
    ("solucoes", ["SOLUCOES COMUNS"], "SOLUÇÕES COMUNS"),
    ("situacoes", ["SITUACOES"], "SITUAÇÕES DE CONEXÃO"),
]
RAIOX_OPCIONAL = {"formato", "provas"}  # de raio-x antigos: lidas se existirem, não cobradas
RAIOX_OBRIG = [x for x in SEC_RAIOX if x[0] not in RAIOX_OPCIONAL]
PARAFRASE_OK = {"crencas", "one_belief"}  # seções em que aspas costumam ser a voz do público, não a fala literal

SEC_MERCADO = [
    ("estrutura", ["ESTRUTURA"], "ESTRUTURA"),
    ("sofisticacao", ["SOFISTICACAO DO MERCADO", "SOFISTICACAO"], "SOFISTICAÇÃO DO MERCADO"),
    ("mecanismos", ["MECANISMOS LADO A LADO", "MECANISMOS"], "MECANISMOS LADO A LADO"),
    ("promessas", ["PROMESSAS DO MERCADO", "PROMESSAS"], "PROMESSAS DO MERCADO"),
    ("ofertas", ["ENTREGAVEIS E OFERTAS", "OFERTAS"], "ENTREGÁVEIS E OFERTAS"),
    ("provas", ["PROVAS QUE O MERCADO USA", "PROVAS"], "PROVAS QUE O MERCADO USA"),
    ("persona", ["PERSONA DO MERCADO", "PERSONA"], "PERSONA DO MERCADO"),
    ("voc", ["VOZ DO CLIENTE"], "VOZ DO CLIENTE (opcional)"),
    ("brechas", ["BRECHAS"], "BRECHAS"),
    ("decisoes", ["DECISOES"], "DECISÕES"),
]
MERCADO_OBRIG = ["estrutura", "sofisticacao", "mecanismos", "promessas", "persona", "decisoes"]

# A tese de marketing: (chave, aliases, rótulo, tipo). 'essencial' trava a escrita; 'dado' não trava.
SEC_TESE = [
    ("angulo", ["ANGULO DE MERCADO"], "ÂNGULO DE MERCADO", "essencial"),
    ("one_belief", ["ONE BELIEF", "ONE BELIEVE", "TESE DE MARKETING"], "ONE BELIEF", "essencial"),
    ("mec_problema", ["MECANISMO DO PROBLEMA"], "MECANISMO DO PROBLEMA", "essencial"),
    ("mec_solucao", ["MECANISMO DA SOLUCAO"], "MECANISMO DA SOLUÇÃO", "essencial"),
    ("pontos", ["PONTOS LOGICOS"], "PONTOS LÓGICOS", "essencial"),
    ("promessas", ["PROMESSAS"], "PROMESSAS", "essencial"),
    ("historia", ["HISTORIA DO EXPERT", "HISTORIA"], "HISTÓRIA DO EXPERT", "essencial"),
    ("dores", ["DORES"], "DORES", "essencial"),
    ("desejos", ["DESEJOS"], "DESEJOS", "essencial"),
    ("entregaveis", ["ENTREGAVEIS"], "ENTREGÁVEIS", "dado"),
    ("oferta", ["OFERTA"], "OFERTA", "dado"),
    ("provas_sociais", ["PROVAS SOCIAIS"], "PROVAS SOCIAIS", "dado"),
]

# O outline, que mora no mesmo arquivo da tese: (chave, aliases, rótulo)
SEC_OUTLINE = [
    ("formato", ["FORMATO"], "FORMATO"),
    ("sequencia", ["BLOCOS DA VSL", "OUTLINE DA VSL", "SEQUENCIA DE BLOCOS", "SEQUENCIA"], "BLOCOS DA VSL"),
    ("topicos", ["TOPICOS POR BLOCO", "TOPICOS"], "TÓPICOS POR BLOCO"),
    ("mapa", ["MAPA DE ARGUMENTOS"], "MAPA DE ARGUMENTOS"),
    ("termos", ["TERMOS OFICIAIS"], "TERMOS OFICIAIS"),
    ("proibidas", ["PALAVRAS PROIBIDAS"], "PALAVRAS PROIBIDAS"),
    ("teto", ["TETO DE ESTUDOS"], "TETO DE ESTUDOS"),
    ("pendencias", ["PENDENCIAS ACEITAS", "PENDENCIAS"], "PENDÊNCIAS ACEITAS"),
]

# Todas as seções do 03-tese.md. O título "OUTLINE" só separa as duas partes do arquivo.
SEC_ARQ_TESE = [x[:3] for x in SEC_TESE] + SEC_OUTLINE + [("divisor", ["OUTLINE"], "OUTLINE")]


# --------------------------------------------------------------------------
# outline e blocos escritos
# --------------------------------------------------------------------------

def segundos_de(s: str):
    s = s.replace("~", "").strip().lower()
    m = re.search(r"(\d+):(\d{1,2})", s)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.search(r"(\d+(?:[.,]\d+)?)", s)
    if m:
        return int(round(float(m.group(1).replace(",", ".")) * 60))
    return None


def le_outline(p: Path, ppm: float) -> dict:
    md = le(p / ARQ_TESE)
    secs = secoes_da_tese(md)
    out = {"secs": secs, "blocos": [], "mapa": [], "termos": [], "proibidas": [], "teto": None, "existe": bool(md)}
    for tab in tabelas(secs.get("sequencia", "")):
        for linha in tab:
            num = coluna(linha, "c0", "n", "num", "bloco n")
            if not num:
                num = list(linha.values())[0] if linha else ""
            if not re.fullmatch(r"\d+(?:\.\d+)?", num.strip()):
                continue
            nome = limpa_md(coluna(linha, "bloco", "nome"))
            seg = segundos_de(coluna(linha, "min", "duracao", "tempo"))
            pal = re.sub(r"\D", "", coluna(linha, "palavras"))
            pal = int(pal) if pal else None
            if pal is None and seg is not None:
                pal = int(round(seg / 60.0 * ppm))
            if seg is None and pal is not None:
                seg = int(round(pal / ppm * 60))
            out["blocos"].append({"num": num.strip(), "nome": nome, "seg": seg, "palavras": pal,
                                  "funcao": limpa_md(coluna(linha, "funcao"))})
    for tab in tabelas(secs.get("mapa", "")):
        for linha in tab:
            ident = limpa_md(coluna(linha, "id", "c0"))
            arg = limpa_md(coluna(linha, "argumento"))
            if not (ident or arg):
                continue
            chaves = [norm(x) for x in re.split(r"[,;]", coluna(linha, "palavras chave", "chave")) if norm(x)]
            out["mapa"].append({
                "id": ident, "arg": arg,
                "mora": re.findall(r"\d+", coluna(linha, "mora")),
                "chaves": chaves,
                "lembrete": re.findall(r"\d+", coluna(linha, "lembrete")),
            })
    for tab in tabelas(secs.get("termos", "")):
        for linha in tab:
            vals = list(linha.values())
            oficial = limpa_md(vals[0]) if vals else ""
            evitar = [limpa_md(x) for x in re.split(r"[,;]", vals[1] if len(vals) > 1 else "") if limpa_md(x)]
            if oficial:
                out["termos"].append({"oficial": oficial, "evitar": evitar})
    for linha in RE_COMENT.sub("", secs.get("proibidas", "")).splitlines():
        s = re.sub(r"^[\s*+-]+", "", linha).strip()
        if not s or s.startswith("#"):
            continue
        s = re.split(r"\s+[—–]\s+|\s+\(|:\s", limpa_md(s))[0]
        out["proibidas"].extend(x.strip() for x in re.split(r"[,;]", s) if x.strip())
    mt = re.search(r"teto[^\d\n]{0,40}(\d+)", sem_acento(RE_COMENT.sub("", secs.get("teto", ""))).lower())
    if mt:
        out["teto"] = int(mt.group(1))
    return out


def texto_do_bloco(md: str) -> str:
    md = RE_COMENT.sub("", md)
    linhas = md.splitlines()
    i = 0
    while i < len(linhas) and not linhas[i].strip():
        i += 1
    if i < len(linhas) and linhas[i].startswith("#"):
        i += 1
    corpo = []
    for l in linhas[i:]:
        m = RE_H.match(l)
        if m and titulo_norm(m.group(2)).startswith(("NOTAS", "RASTREABILIDADE")):
            break
        if re.match(r"^\s*\*{0,2}Notas:?\*{0,2}\s*$", l, re.I):
            break
        corpo.append(l)
    txt = "\n".join(corpo).strip()
    txt = re.sub(r"\n\s*-{3,}\s*$", "", txt).strip()
    txt = re.sub(r"^\(~?[^)\n]{0,120}(palavras|minutos?|min)[^)\n]{0,120}\)\s*\n", "", txt).strip()
    return txt


def titulo_do_bloco(md: str, reserva: str) -> str:
    for l in md.splitlines():
        if l.startswith("#"):
            t = limpa_md(l.lstrip("#").strip())
            return re.sub(r"^(?:bloco\s+)?\d+\s*[—–\-.:)]\s*", "", t, flags=re.I) or t
        if l.strip():
            break
    return re.sub(r"^\d+[-_ .]+", "", reserva).replace("-", " ")


def le_blocos(p: Path):
    """Blocos escritos, na ordem: [{num, arquivo, titulo, texto, lead}] + leads alternativas."""
    pasta = p / DIR_BLOCOS
    blocos, leads = [], []
    if pasta.exists():
        for f in sorted(pasta.glob("*.md")):
            m = re.match(r"^(\d+)[-_ .]", f.name)
            if not m:
                continue
            md = le(f)
            cru = texto_do_bloco(md)
            blocos.append({"num": int(m.group(1)), "arquivo": f, "titulo": titulo_do_bloco(md, f.stem),
                           "texto": sem_cena(cru), "fala": so_fala(cru), "cru": cru, "md": md})
        if (pasta / DIR_LEADS).exists():
            for f in sorted((pasta / DIR_LEADS).glob("*.md")):
                m = re.search(r"(\d+)", f.name)
                md = le(f)
                cru = texto_do_bloco(md)
                leads.append({"num": int(m.group(1)) if m else 0, "arquivo": f,
                              "titulo": titulo_do_bloco(md, f.stem), "texto": sem_cena(cru),
                              "fala": so_fala(cru), "cru": cru, "md": md})
    blocos.sort(key=lambda b: b["num"])
    return blocos, leads


def frases(txt: str):
    partes = re.split(r"(?<=[.!?…])[\"”’)]*\s+|\n+", txt)
    return [s.strip() for s in partes if s.strip()]


# --------------------------------------------------------------------------
# números
# --------------------------------------------------------------------------

UNI = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6,
       "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13, "quatorze": 14,
       "catorze": 14, "quinze": 15, "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19}
DEZ = {"vinte": 20, "trinta": 30, "quarenta": 40, "cinquenta": 50, "sessenta": 60, "setenta": 70,
       "oitenta": 80, "noventa": 90}
CEN = {"cem": 100, "cento": 100, "duzentos": 200, "duzentas": 200, "trezentos": 300, "trezentas": 300,
       "quatrocentos": 400, "quatrocentas": 400, "quinhentos": 500, "quinhentas": 500, "seiscentos": 600,
       "seiscentas": 600, "setecentos": 700, "setecentas": 700, "oitocentos": 800, "oitocentas": 800,
       "novecentos": 900, "novecentas": 900}
NUMERAIS = set(UNI) | set(DEZ) | set(CEN) | {"mil"}

UNID = {
    "quilo": "kg", "quilos": "kg", "kg": "kg", "kgs": "kg", "kilo": "kg", "kilos": "kg", "quilinhos": "kg",
    "dia": "dias", "dias": "dias", "semana": "semanas", "semanas": "semanas", "mes": "meses", "meses": "meses",
    "ano": "anos", "anos": "anos", "hora": "horas", "horas": "horas", "minuto": "min", "minutos": "min",
    "segundo": "seg", "segundos": "seg", "caloria": "kcal", "calorias": "kcal", "kcal": "kcal",
    "litro": "litros", "litros": "litros", "grama": "g", "gramas": "g", "cm": "cm", "centimetros": "cm",
    "mulher": "pessoas", "mulheres": "pessoas", "pessoa": "pessoas", "pessoas": "pessoas",
    "aluna": "pessoas", "alunas": "pessoas", "aluno": "pessoas", "alunos": "pessoas",
    "paciente": "pessoas", "pacientes": "pessoas", "cliente": "pessoas", "clientes": "pessoas",
    "brasileiros": "pessoas", "brasileiras": "pessoas", "atendimento": "atendimentos",
    "atendimentos": "atendimentos", "fase": "fases", "fases": "fases", "etapa": "fases", "etapas": "fases",
    "passo": "passos", "passos": "passos", "estudo": "estudos", "estudos": "estudos",
    "citacoes": "citações", "parcelas": "vezes", "vez": "vezes", "vezes": "vezes", "bonus": "bônus",
    "alimentos": "alimentos", "vagas": "vagas", "vaga": "vagas",
}
UNID_FORTE = set(UNID.values()) | {"%", "R$"}

RE_NUMTOK = re.compile(
    r"R\$|\d+(?:[.,]\d+)*\s?%|\d+(?:[.,]\d+)*x\b|\d+(?:[.,]\d+)*|[^\W\d_]+(?:[-'’][^\W\d_]+)*|%", re.UNICODE)


def parse_digitos(s: str) -> float:
    s = s.strip()
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return float(s.replace(".", ""))
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d+", s):
        return float(s.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+,\d+", s):
        return float(s.replace(",", "."))
    try:
        return float(s)
    except ValueError:
        return float(re.sub(r"\D", "", s) or 0)


def numeros(texto: str):
    """[(valor, unidade, posição, por_extenso)] — números do texto, com a palavra que vem depois como unidade."""
    texto = tira_escapes(texto)
    toks = [(m.group(0), m.start(), m.end()) for m in RE_NUMTOK.finditer(texto)]
    n = len(toks)

    def nt(k):
        return norm(toks[k][0]) if 0 <= k < n else ""

    def colado(k):
        """True se entre o token k-1 e o k não há pontuação (o número e a palavra estão na mesma expressão)."""
        if k <= 0 or k >= n:
            return False
        return not re.search(r"[,.;:!?()\[\]\n—–]", texto[toks[k - 1][2]: toks[k][1]])

    out, i = [], 0
    while i < n:
        bruto, pos, _ = toks[i]
        val, j, unidade, extenso, mult = None, i + 1, None, False, False
        if bruto[0].isdigit():
            b = bruto.strip()
            if b.endswith("%"):
                unidade = "%"
                b = b[:-1]
            elif b.endswith("x"):
                unidade = "vezes"
                b = b[:-1]
            val = parse_digitos(b)
        else:
            w = nt(i)
            if w in NUMERAIS and not (w == "cento" and nt(i - 1) == "por"):
                total, parcial, k, usou = 0, 0, i, False
                while k < n:
                    if k > i and not colado(k):
                        break
                    t = nt(k)
                    if t in CEN:
                        parcial += CEN[t]
                    elif t in DEZ:
                        parcial += DEZ[t]
                    elif t in UNI:
                        parcial += UNI[t]
                    elif t == "mil":
                        total += (parcial or 1) * 1000
                        parcial = 0
                        mult = True
                    elif t == "e" and usou and nt(k + 1) in NUMERAIS and nt(k + 1) != "mil" and colado(k + 1):
                        k += 1
                        continue
                    else:
                        break
                    usou = True
                    k += 1
                if usou:
                    val, j, extenso = float(total + parcial), k, True
        if val is None:
            i += 1
            continue
        if bruto[0].isdigit() and nt(j) == "mil" and colado(j):
            val *= 1000
            j += 1
            mult = True
        if nt(j) in ("milhao", "milhoes") and colado(j):
            val *= 1e6
            j += 1
            mult = True
        elif nt(j) in ("bilhao", "bilhoes") and colado(j):
            val *= 1e9
            j += 1
            mult = True
        if unidade is None:
            if i > 0 and toks[i - 1][0] == "R$":
                unidade = "R$"
            elif j < n and toks[j][0] == "%":
                unidade = "%"
            elif not colado(j):
                unidade = ""
            elif nt(j) == "por" and nt(j + 1) == "cento":
                unidade = "%"
            elif nt(j) in ("reais", "real"):
                unidade = "R$"
            else:
                u, crua = nt(j), (toks[j][0].lower() if j < n else "")
                if u == "de" and colado(j + 1):
                    u, crua = nt(j + 1), toks[j + 1][0].lower()
                unidade = UNID.get(u, "" if (u in STOP or u in NUMERAIS or not u) else crua)
        out.append([val, unidade, pos, extenso, mult])
        i = max(j, i + 1)
    # "5 a 15 quilos", "de 9 a 24 mil reais": o primeiro herda a unidade (e o "mil") do segundo
    for k in range(len(out) - 1):
        a_, b_ = out[k], out[k + 1]
        if a_[1] == "" and b_[1] and b_[2] - a_[2] <= 14:
            a_[1] = b_[1]
            if b_[4] and not a_[4] and a_[0] < 1000 and b_[0] >= 1000:
                a_[0] *= 1000
    # "de 75 quilos para 69": o segundo herda do primeiro
    for k in range(1, len(out)):
        a_, b_ = out[k - 1], out[k]
        if b_[1] == "" and a_[1] in UNID_FORTE and 0 < b_[2] - a_[2] <= 26:
            if re.search(r"\b(para|pra|a|ou|até|ate)\s*$", texto[a_[2]: b_[2]]):
                b_[1] = a_[1]
    res = []
    for val, unidade, pos, extenso, _ in out:
        if extenso and (val <= 2 or (val <= 10 and unidade not in UNID_FORTE)):
            continue  # "uma coisa", "duas opções", "três motivos": contagem de fala, não dado
        if (round(val), unidade) in MODO_DE_DIZER:
            continue
        res.append((val, unidade, pos, extenso))
    return res


SINGULAR = {"anos": "ano", "dias": "dia", "meses": "mês", "horas": "hora", "semanas": "semana", "pessoas": "pessoa",
            "fases": "fase", "passos": "passo", "estudos": "estudo", "atendimentos": "atendimento",
            "litros": "litro", "vezes": "vez"}
MODO_DE_DIZER = {(24, "horas"), (100, "%")}  # "24 horas por dia", "100% seguro": jeito de falar, não dado


def fmt_num(val: float, unidade: str) -> str:
    v = ("%d" % val) if abs(val - round(val)) < 1e-9 else ("%.2f" % val).replace(".", ",")
    if abs(val) >= 1000 and abs(val - round(val)) < 1e-9:
        v = milhar(int(round(val)))
    if unidade == "%":
        return v + "%"
    if unidade == "R$":
        return "R$ " + v
    if not unidade and 1900 <= val <= 2100 and abs(val - round(val)) < 1e-9:
        return "%d" % val
    if val == 1:
        unidade = SINGULAR.get(unidade, unidade)
    return (v + " " + unidade).strip()


def chave_num(val: float, unidade: str):
    return (round(val, 2), unidade if unidade in UNID_FORTE else None)


# --------------------------------------------------------------------------
# estudos e fontes
# --------------------------------------------------------------------------

CONHECIDAS = ("harvard", "stanford", "oxford", "cambridge", "yale", "mit", "usp", "unicamp", "unifesp", "ufrj",
              "ufmg", "oms", "who", "anvisa", "fda", "nih", "cdc", "jama", "lancet", "nature", "science", "bmj",
              "fiocruz", "ibge", "embrapa", "cochrane", "pubmed", "nasa", "onu", "unesco", "sbd", "sbem")
PISTAS_ESTUDO = set("""estudo estudos pesquisa pesquisas pesquisador pesquisadores pesquisadora pesquisadoras
cientista cientistas universidade universidades university publicado publicada publicados publicadas publicaram
publicou revista journal instituto institute cientifico cientifica cientificos cientificas cientificamente
metanalise clinic levantamento literatura medido medidos mediram""".split()) | set(CONHECIDAS)
RE_INSTIT = re.compile(
    r"\b(?:Universidade|University|Instituto|Institute|Cl[ií]nica|Clinic|Hospital|Faculdade|School|Centro|"
    r"Center|Centre|Associação|Association|Sociedade|Society|Journal|Organização|Ministério|Agência|College|"
    r"Laboratório|Fundação|Foundation|Conselho)\b")
_CON = r"(?:de|da|do|das|dos|of|for|and|e|em|in|the)"
_NOME = r"[A-ZÀ-Ý][\wÀ-ÿ\-]*(?:\s+(?:" + _CON + r"\s+)*[A-ZÀ-Ý][\wÀ-ÿ\-]*)*"
RE_NOME = re.compile(_NOME)
RE_APOS_PISTA = re.compile(
    r"(?:(?:publicad\w+|documentad\w+|divulgad\w+)\s+(?:em|no|na|nos|nas|pelo|pela)\s+(?:(?:revista|jornal|periódico)\s+)?"
    r"|(?:revista|jornal|periódico)\s+(?:científic[oa]\s+)?(?:d[aeo]s?\s+)?"
    r"|(?:estudos?|pesquisas?|levantamentos?|dados|relatórios?)\s+(?:d[aeo]s?|n[ao]s?|pel[ao]s?)\s+"
    r"|(?:pesquisador\w*|cientistas?)\s+(?:d[aeo]s?|n[ao]s?)\s+"
    r"|[Ss]egundo\s+(?:[oa]s?\s+)?)(" + _NOME + r")")
NAO_FONTE = set("""segundo e um uma o a os as em no na mas so isso esse essa agora entao porque voce eu ela ele
se quando como de para por nao sim ja la aqui ai olha veja sabe ou que quer imagina pensa foi tem depois antes
hoje ate tudo cada todo toda nem numa num pesquisadores cientistas estudos estudo pesquisa eles elas isto aquilo
deus brasil fase bloco dia semana estados unidos eua europa""".split())


def nomes_de_fonte(fr: str) -> list:
    """Instituições, revistas e órgãos nomeados numa frase (não entra nome de pessoa)."""
    achados = []
    for m in RE_NOME.finditer(fr):
        nome = m.group(0).strip(" .,-")
        tn = norm(nome).split()
        if not tn:
            continue
        conhecida = bool(set(tn) & set(CONHECIDAS))
        if (RE_INSTIT.search(nome) and len(tn) >= 2) or conhecida:
            if tn[0] in NAO_FONTE and len(tn) > 1:  # "Segundo Harvard", "E Universidade de…"
                nome = nome.split(None, 1)[1]
            achados.append(nome)
    for m in RE_APOS_PISTA.finditer(fr):
        nome = m.group(1).strip(" .,-")
        if norm(nome) and norm(nome) not in NAO_FONTE and len(norm(nome)) >= 3:
            achados.append(nome)
    unicos = []
    for a in achados:
        if norm(a) not in [norm(u) for u in unicos]:
            unicos.append(a)
    return unicos


def mencoes_estudo(txt: str):
    """[(frase, [fontes nomeadas], nº da frase)] — frases que citam estudo, pesquisa, revista ou instituição."""
    out = []
    for i, fr in enumerate(frases(txt)):
        tn = set(tokeniza(fr)[0])
        fontes = nomes_de_fonte(fr)
        if not fontes and not (tn & PISTAS_ESTUDO) and not ("meta" in tn and "analise" in tn):
            continue
        if not fontes and re.search(r"(?i)\banos de (?:estudo|pesquisa)", fr):
            continue  # "18 anos de estudo": é a história do expert, não uma prova
        out.append((fr, fontes, i))
    return out


def momentos_de_estudo(mencoes) -> int:
    """Quantas vezes o texto para para citar estudo (frases vizinhas contam como um momento só)."""
    n, ant = 0, None
    for _, _, i in mencoes:
        if ant is None or i - ant > 2:
            n += 1
        ant = i
    return n


def sem_fonte_nomeada(mencoes) -> int:
    """Em quantos momentos o texto cita estudo sem dizer de quem é (frases vizinhas contam como um momento só)."""
    grupos, ant = [], None
    for _, fs, i in mencoes:
        if ant is None or i - ant > 2:
            grupos.append([])
        grupos[-1].append(bool(fs))
        ant = i
    return sum(1 for g in grupos if not any(g))


def fontes_distintas(mencoes) -> list:
    """Fontes sem repetição: “Nature” dentro de “Nature Medicine” conta uma vez só."""
    vistos = {}
    for item in mencoes:
        for f in item[1]:
            vistos.setdefault(norm(f), f)
    chaves = sorted(vistos, key=len, reverse=True)
    finais = []
    for k in chaves:
        if any((" " + k + " ") in (" " + maior + " ") for maior in finais):
            continue
        finais.append(k)
    return sorted((vistos[k] for k in finais), key=lambda x: sem_acento(x).lower())


# --------------------------------------------------------------------------
# repetição
# --------------------------------------------------------------------------

def trechos_comuns(A, B, n: int = 6):
    """[(i, j, L)] — trechos iguais de pelo menos n palavras entre A e B, sem sub-trechos."""
    ind = defaultdict(list)
    for j in range(len(B) - n + 1):
        ind[tuple(B[j:j + n])].append(j)
    achados, visto = [], {}
    for i in range(len(A) - n + 1):
        js = ind.get(tuple(A[i:i + n]))
        if not js:
            continue
        for j in js:
            d = i - j
            if visto.get(d, -1) >= i:
                continue
            L = n
            while i + L < len(A) and j + L < len(B) and A[i + L] == B[j + L]:
                L += 1
            visto[d] = i + L - 1
            achados.append((i, j, L))
    return achados


def conteudo(toks):
    return [t for t in toks if t not in STOP and len(t) > 2 and not t.isdigit()]


def repeticoes_exatas(unidades, n: int = 6):
    """unidades: [(rotulo, texto)]. Devolve [(texto original, [rótulos], palavras)] ordenado pelo tamanho."""
    prep = []
    for rot, txt in unidades:
        t, i, f = tokeniza(txt)
        prep.append((rot, txt, t, i, f))
    bruto = {}
    for a in range(len(prep)):
        for b in range(a + 1, len(prep)):
            ra, ta, A, ia, fa = prep[a]
            rb, _, B, _, _ = prep[b]
            for i, j, L in trechos_comuns(A, B, n):
                if len(conteudo(A[i:i + L])) < 3:
                    continue
                chave = " ".join(A[i:i + L])
                item = bruto.setdefault(chave, {"txt": ta[ia[i]: fa[i + L - 1]], "onde": set(), "L": L})
                item["onde"].update([ra, rb])
    finais = []
    for chave in sorted(bruto, key=lambda k: -bruto[k]["L"]):
        item = bruto[chave]
        pai = next((f for f in finais if chave in f["chave"]), None)
        if pai:
            pai["onde"].update(item["onde"])
        else:
            finais.append({"chave": chave, "txt": item["txt"], "onde": set(item["onde"]), "L": item["L"]})
    return [(f["txt"], sorted(f["onde"]), f["L"]) for f in finais]


def mesma_ideia(unidades, largura: int = 22, passo: int = 11, minimo: int = 4, ignorar=()):
    """Janelas de blocos diferentes que dividem várias palavras pouco frequentes: a mesma ideia dita duas vezes.
    ignorar = palavras dos termos oficiais (nome do mecanismo, do produto), que se repetem de propósito."""
    ignorar = set(ignorar)
    janelas = []
    for rot, txt in unidades:
        t, i, f = tokeniza(txt)
        for s in range(0, max(1, len(t) - largura // 2), passo):
            w = t[s:s + largura]
            if len(w) < 8:
                continue
            janelas.append({"rot": rot, "s": s, "set": set(conteudo(w)) - ignorar,
                            "txt": txt[i[s]: f[min(s + largura, len(t)) - 1]]})
    if len(janelas) < 2:
        return []
    df = Counter()
    for j in janelas:
        df.update(j["set"])
    limite = max(8, int(0.03 * len(janelas)))
    for j in janelas:
        j["raras"] = set(t for t in j["set"] if df[t] <= limite)
    pares = {}
    for a in range(len(janelas)):
        ja = janelas[a]
        if len(ja["raras"]) < minimo:
            continue
        for b in range(a + 1, len(janelas)):
            jb = janelas[b]
            if jb["rot"] == ja["rot"]:
                continue
            comuns = ja["raras"] & jb["raras"]
            if len(comuns) >= minimo:
                chave = (ja["rot"], jb["rot"])
                atual = pares.get(chave)
                grupo = None
                if atual:
                    for g in atual:
                        if abs(g["sa"] - ja["s"]) <= largura * 2 and abs(g["sb"] - jb["s"]) <= largura * 2:
                            grupo = g
                            break
                if grupo:
                    grupo["comuns"] |= comuns
                else:
                    pares.setdefault(chave, []).append(
                        {"sa": ja["s"], "sb": jb["s"], "comuns": set(comuns), "ta": ja["txt"], "tb": jb["txt"]})
    out = []
    for (ra, rb), grupos in pares.items():
        for g in grupos:
            out.append((ra, rb, sorted(g["comuns"]), g["ta"], g["tb"]))
    out.sort(key=lambda x: -len(x[2]))
    return out


def conta_chave(txt: str, chaves) -> int:
    """Quantas frases do texto tocam em alguma das palavras-chave."""
    if not chaves:
        return 0
    padroes = [re.compile(r"(?:^| )" + re.escape(c) + r"[a-z0-9]*(?: |$)") for c in chaves if c]
    n = 0
    for fr in frases(txt):
        fn = norm(fr)
        if any(p.search(fn) for p in padroes):
            n += 1
    return n


def acha_termos(txt: str, termos):
    """[(termo, frase)] para cada ocorrência. Termo terminado em * casa qualquer final de palavra."""
    out = []
    regras = []
    for t in termos:
        livre = t.strip().endswith("*")
        base = norm(t)
        if not base:
            continue
        fim = r"[a-z0-9]*" if livre else r"(?:s|es)?"
        regras.append((t.strip(), re.compile(r"(?:^| )" + re.escape(base) + fim + r"(?: |$)")))
    for fr in frases(txt):
        fn = norm(fr)
        for t, rg in regras:
            if rg.search(fn):
                out.append((t, fr))
    return out


# --------------------------------------------------------------------------
# comandos: projeto
# --------------------------------------------------------------------------

OFERTA_A_DEFINIR = "(oferta a definir)"


def cmd_novo(a):
    base = Path(a.pasta).expanduser() if a.pasta else Path.cwd()
    hoje = datetime.date.today().isoformat()
    oferta = (a.oferta or "").strip()
    nome = re.sub(r"[\\/:*?\"<>|]+", " ", "VSL - %s - %s" % (oferta, hoje) if oferta else "VSL - %s" % hoje)
    nome = " ".join(nome.split())
    p, n = base / nome, 2
    while p.exists():
        if oferta:
            erro("a pasta já existe: %s" % p)
        p, n = base / ("%s (%d)" % (nome, n)), n + 1
    (p / DIR_CONC).mkdir(parents=True)
    (p / DIR_BLOCOS / DIR_LEADS).mkdir(parents=True)
    campos = {"OFERTA": oferta or OFERTA_A_DEFINIR, "DATA": hoje}
    for modelo, destino in (("mercado.md", ARQ_MERCADO), ("expert.md", ARQ_EXPERT), ("tese.md", ARQ_TESE),
                            ("argumentos.md", ARQ_ARGS)):
        copia_modelo(modelo, p / destino, campos)
    grava_manifesto(p, {"metodo": "vsl", "versao": 1, "oferta": oferta, "expert": a.expert or "",
                        "nicho": a.nicho or "", "criado": hoje, "ppm": PPM, "referencia": "",
                        "concorrentes": [], "aprovacoes": {}})
    print("Projeto criado: %s" % p)
    print("Próximo passo: cadastrar a VSL do concorrente:")
    print('  vsl.py -p "%s" concorrente "<arquivo da transcrição>" --nome "<produto ou truque (expert)>"' % p)


def cmd_oferta(a):
    """Registra (ou troca) o nome da nossa oferta, do expert e do nicho, depois de o projeto existir."""
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    if not (a.nome or a.expert or a.nicho):
        print("Oferta: %s · expert: %s · nicho: %s" % (m.get("oferta") or "(a definir)", m.get("expert") or "(a definir)",
                                                     m.get("nicho") or "(a definir)"))
        return
    if a.nome:
        velho = m.get("oferta") or OFERTA_A_DEFINIR
        for arq in (ARQ_MERCADO, ARQ_EXPERT, ARQ_TESE, ARQ_ARGS):
            f = p / arq
            txt = le(f)
            if txt:
                linhas = txt.split("\n", 1)
                if linhas[0].startswith("# ") and linhas[0].rstrip().endswith("— " + velho):
                    linhas[0] = linhas[0].rstrip()[: -len(velho)] + a.nome.strip()
                    f.write_text("\n".join(linhas), encoding="utf-8")
        m["oferta"] = a.nome.strip()
    if a.expert:
        m["expert"] = a.expert.strip()
    if a.nicho:
        m["nicho"] = a.nicho.strip()
    grava_manifesto(p, m)
    print("Registrado. Oferta: %s · expert: %s · nicho: %s" % (m.get("oferta") or "(a definir)",
                                                            m.get("expert") or "(a definir)", m.get("nicho") or "(a definir)"))


def cmd_concorrente(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    origem = Path(a.arquivo).expanduser()
    if not origem.exists():
        erro("arquivo não encontrado: %s" % origem)
    bruto = origem.read_text(encoding="utf-8", errors="replace")
    if origem.suffix.lower() in (".srt", ".vtt"):
        bruto = srt_para_texto(bruto)
    if conta_palavras(bruto) < 200:
        erro("esse arquivo tem só %d palavras. Não parece a transcrição de uma VSL." % conta_palavras(bruto))
    if a.substituir:
        c = acha_conc(m, a.substituir)
        destino = p / DIR_CONC / c["pasta"]
        if not bruto.lstrip().startswith("# "):
            bruto = "# Transcrição — %s\n\n%s" % (c["nome"], bruto.lstrip())
        (destino / "transcricao.md").write_text(bruto.rstrip() + "\n", encoding="utf-8")
        (destino / ARQ_ORIGINAL).write_text(bruto.rstrip() + "\n", encoding="utf-8")
        c["origem"], c["impressao"] = str(origem.resolve()), impressao(bruto)
        c["palavras"] = conta_palavras("\n".join(t for _, t in segmenta(bruto)))
        if a.duracao and segundos_de(a.duracao):
            c["duracao_seg"] = segundos_de(a.duracao)
        m["aprovacoes"].pop("raio-x:" + c["tag"], None)
        grava_manifesto(p, m)
        print("%s (%s): transcrição substituída — %s palavras." % (c["tag"], c["nome"], milhar(c["palavras"])))
        print("  Os marcadores de bloco saíram junto com o texto antigo. Rode de novo: blocos %s --marcar" % c["tag"].lower())
        print("  O raio-x foi mantido, mas a aprovação dele caiu: rode `citacoes %s` e confira." % c["tag"].lower())
        return
    if not (a.nome or "").strip():
        a.nome = re.sub(r"[_-]+", " ", origem.stem).strip() or "Concorrente"
    n = 1 + max([int(c["tag"][1:]) for c in m["concorrentes"]] or [0])
    tag = "V%d" % n
    pasta = "v%d-%s" % (n, slug(a.nome))
    destino = p / DIR_CONC / pasta
    destino.mkdir(parents=True)
    if not bruto.lstrip().startswith("# "):
        bruto = "# Transcrição — %s\n\n%s" % (a.nome.strip(), bruto.lstrip())
    (destino / "transcricao.md").write_text(bruto.rstrip() + "\n", encoding="utf-8")
    (destino / ARQ_ORIGINAL).write_text(bruto.rstrip() + "\n", encoding="utf-8")
    copia_modelo("raio-x.md", destino / "raio-x.md", {"NOME": a.nome.strip(), "TAG": tag,
                                                     "OFERTA": m.get("oferta", "")})
    fala = "\n".join(t for _, t in segmenta(bruto))
    c = {"tag": tag, "nome": a.nome.strip(), "pasta": pasta, "origem": str(origem.resolve()),
         "impressao": impressao(bruto), "palavras": conta_palavras(fala)}
    if a.duracao:
        seg = segundos_de(a.duracao)
        if seg:
            c["duracao_seg"] = seg
    m["concorrentes"].append(c)
    grava_manifesto(p, m)
    print("%s cadastrado: %s" % (tag, a.nome.strip()))
    print("  pasta:       %s" % destino)
    print("  transcrição: %s palavras (~%s a %d ppm)" % (milhar(c["palavras"]), dur(c["palavras"], m["ppm"]), m["ppm"]))
    if c.get("duracao_seg"):
        print("  duração real informada: %s (%.0f palavras por minuto)"
              % (mmss(c["duracao_seg"]), c["palavras"] / (c["duracao_seg"] / 60.0)))
    print("  A transcrição agora é só leitura: o texto dela não se reescreve.")


def cmd_integridade(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    ruim = 0
    for c in m["concorrentes"]:
        t = p / DIR_CONC / c["pasta"] / "transcricao.md"
        if not t.exists():
            print("FALTA   %s %s: transcricao.md sumiu" % (c["tag"], c["nome"]))
            ruim += 1
        elif impressao(le(t)) != c["impressao"]:
            guardada = le(t.parent / ARQ_ORIGINAL)
            if guardada and impressao(guardada) == c["impressao"]:
                como = "Recupere com `blocos %s --limpar` (volta ao arquivo do cadastro) e marque de novo." % c["tag"].lower()
            else:
                como = "Recupere de: %s" % c.get("origem", "(origem desconhecida)")
            print("ALTERADA %s %s: o texto não é mais o original. %s" % (c["tag"], c["nome"], como))
            ruim += 1
        else:
            print("OK      %s %s: texto idêntico ao original" % (c["tag"], c["nome"]))
    if not m["concorrentes"]:
        print("Nenhum concorrente cadastrado.")
    sys.exit(1 if ruim else 0)


def cmd_referencia(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    if a.conc:
        c = acha_conc(m, a.conc)
        m["referencia"] = c["tag"]
        grava_manifesto(p, m)
    elif m.get("referencia"):
        c = acha_conc(m, m["referencia"])
    else:
        erro("a VSL de referência ainda não foi escolhida. Quem escolhe é o usuário, na etapa #02; "
             "depois registre com:  vsl.py referencia vN")
    arq_t = p / DIR_CONC / c["pasta"] / "transcricao.md"
    t = le(arq_t)
    men, semf = [], 0
    for b in blocos_principais(t):
        mb = mencoes_estudo(b["texto"])
        men += mb
        semf += sem_fonte_nomeada(mb)
    fontes = fontes_distintas(men)
    print("VSL de referência: %s (%s)%s" % (c["tag"], c["nome"], " — registrada agora" if a.conc else ""))
    print("Transcrição marcada: %s" % arq_t)
    marc = [(i, l) for i, l in enumerate(t.splitlines(), 1) if RE_MARCADOR.match(l)]
    if marc:
        print("Blocos dela (o ritmo de cada bloco do nosso roteiro sai do bloco de mesma função):")
        for i, l in marc:
            print("  linha %4d  %s" % (i, l.lstrip("# ")))
    else:
        print("Os blocos dela ainda não foram marcados (rode: blocos %s --marcar)." % c["tag"].lower())
    print("Estudos que ela usa, pela conta do script: %d (%d fonte(s) nomeada(s): %s · %d vez(es) cita estudo sem "
          "dizer de quem é)." % (len(fontes) + semf, len(fontes), ", ".join(fontes) or "nenhuma", semf))
    print("São %d frase(s) citando estudo. A conta do script é uma pista: confira lendo as frases que `estudos %s` "
          "lista." % (len(men), c["tag"].lower()))
    print("O número que valer vira o teto na tese (seção TETO DE ESTUDOS). Pela conta do script: “Teto: %d”."
          % (len(fontes) + semf))


def cmd_aprovar(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    item = norm(" ".join(a.item))
    hoje = datetime.date.today().isoformat()
    chave, arqs = None, []
    mm = re.fullmatch(r"raio x (\S+)", item)
    if mm:
        c = acha_conc(m, mm.group(1))
        chave = "raio-x:" + c["tag"]
        arqs = [p / DIR_CONC / c["pasta"] / "raio-x.md"]
    elif item == "mercado":
        chave, arqs = "mercado", [p / ARQ_MERCADO]
    elif item == "tese":
        chave, arqs = "tese", [p / ARQ_TESE, p / ARQ_ARGS]
    elif item == "outline":
        erro("o outline faz parte da tese. Use: aprovar tese")
    elif item == "final":
        chave, arqs = "final", [p / ARQ_FINAL]
    else:
        mm = re.fullmatch(r"(bloco|lead) (\d+)", item)
        if mm:
            n = int(mm.group(2))
            blocos, leads = le_blocos(p)
            lista = blocos if mm.group(1) == "bloco" else leads
            alvo = [b for b in lista if b["num"] == n]
            if not alvo:
                erro("não achei o %s %02d em %s" % (mm.group(1), n, p / DIR_BLOCOS))
            chave, arqs = "%s:%02d" % (mm.group(1), n), [alvo[0]["arquivo"]]
    if not chave:
        erro("não entendi o que aprovar. Use: raio-x v1 | mercado | tese | bloco 03 | lead 02 | final")
    if not all(x.exists() for x in arqs):
        erro("o arquivo ainda não existe: %s" % ", ".join(str(x) for x in arqs if not x.exists()))
    if a.desfazer:
        m["aprovacoes"].pop(chave, None)
        grava_manifesto(p, m)
        print("Aprovação removida: %s" % chave)
        return
    motivos = impede_aprovar(p, m, chave)
    if motivos and not a.mesmo_assim:
        print("NÃO APROVADO: %s ainda não passa na conferência.\n" % chave)
        for mo in motivos:
            print("  - " + mo)
        print("\nCorrija e rode de novo. Se o usuário decidiu seguir assim mesmo, conte a ele o que falta e use --mesmo-assim.")
        sys.exit(1)
    if motivos:
        print("Aprovado com ressalva (--mesmo-assim). Ficou pendente:")
        for mo in motivos:
            print("  - " + mo)
    m["aprovacoes"][chave] = {"data": hoje, "digital": digital_de(chave, arqs)}
    grava_manifesto(p, m)
    print("Aprovado: %s (%s)" % (chave, hoje))
    print("Só registre aprovação que o usuário deu com as próprias palavras nesta conversa.")


def impede_aprovar(p: Path, m: dict, chave: str) -> list:
    """O que ainda falta para o item poder ser aprovado. Lista vazia = pode."""
    motivos = []
    if chave.startswith("raio-x:"):
        c = acha_conc(m, chave.split(":")[1])
        pasta = p / DIR_CONC / c["pasta"]
        secs = divide_secoes(le(pasta / "raio-x.md"), SEC_RAIOX)
        vazias = [x[2] for x in RAIOX_OBRIG if preenchida(secs.get(x[0], ""), 20) != "ok"]
        if vazias:
            motivos.append("seções vazias: " + ", ".join(vazias))
        if len([b for b in blocos_principais(le(pasta / "transcricao.md")) if b["num"] != "0"]) < 3:
            motivos.append("blocos não marcados na transcrição (rode: blocos %s --marcar)" % c["tag"].lower())
        r = confere_raiox(p, m, c, fontes_concorrentes(p, m))
        ruim = len(r["nao"]) + len(r["outra"]) + len(r["quase"])
        if ruim:
            motivos.append("%d citação(ões) entre aspas que não batem com a transcrição (rode: citacoes %s)"
                           % (ruim, c["tag"].lower()))
    elif chave == "mercado":
        secs = divide_secoes(le(p / ARQ_MERCADO), SEC_MERCADO)
        falt = [x[2] for x in SEC_MERCADO if x[0] in MERCADO_OBRIG and preenchida(secs.get(x[0], ""), 20) != "ok"]
        if falt:
            motivos.append("seções vazias: " + ", ".join(falt))
        sem_raiox = [c["tag"] for c in m["concorrentes"]
                     if estado_aprovacao(m, "raio-x:" + c["tag"], p / DIR_CONC / c["pasta"] / "raio-x.md") != "aprovado"]
        if sem_raiox:
            motivos.append("raio-x sem aprovação (ou alterado depois): " + ", ".join(sem_raiox))
        if not m.get("referencia"):
            motivos.append("VSL de referência não definida (rode: referencia vN)")
    elif chave == "tese":
        _, trava, _, _ = checa_tese(p, m)
        _, trava_o, _, _ = checa_outline(p, m)
        motivos += trava + trava_o
        rb = confere_banco(p, m, fontes_concorrentes(p, m))
        if rb["tag_errada"] or rb["nao"]:
            motivos.append("banco de argumentos com %d citação(ões) que não batem (rode: citacoes banco)"
                           % (len(rb["tag_errada"]) + len(rb["nao"])))
    elif chave.startswith(("bloco:", "lead:")):
        if estado_aprovacao(m, "tese", p / ARQ_TESE, p / ARQ_ARGS) != "aprovado":
            motivos.append("a tese não está aprovada (ou mudou depois de aprovada)")
    elif chave == "final":
        ol = le_outline(p, m["ppm"])
        blocos, leads = le_blocos(p)
        final = p / ARQ_FINAL
        usados = [dict(b, chave="bloco:%02d" % b["num"]) for b in blocos]
        ml = re.search(r"· lead (\d+)", le(final)[:600])
        if ml and usados:  # roteiro montado com uma lead alternativa no lugar do bloco 01
            troca = [x for x in leads if x["num"] == int(ml.group(1))]
            if troca:
                usados[0] = dict(troca[0], chave="lead:%02d" % int(ml.group(1)))
        escritos = set(b["num"] for b in blocos)
        faltam = [b["num"] for b in ol["blocos"] if "." not in b["num"] and int(b["num"]) not in escritos]
        if faltam:
            motivos.append("blocos do outline ainda não escritos: " + ", ".join(faltam))
        sem = [b["chave"].replace(":", " ") for b in usados if estado_aprovacao(m, b["chave"], b["arquivo"]) != "aprovado"]
        if sem:
            motivos.append("sem aprovação (ou alterado depois de aprovado): " + ", ".join(sem))
        if final.exists() and any(b["arquivo"].stat().st_mtime > final.stat().st_mtime for b in usados):
            motivos.append("%s está desatualizado: um bloco mudou depois (rode: juntar)" % ARQ_FINAL)
        pend = sum(1 for b in usados for c, t, _ in colchetes(b["texto"]) if t in ("falta", "campo"))
        if pend:
            motivos.append("%d dado(s) ainda entre colchetes no roteiro (rode: pendencias)" % pend)
    return motivos


def estado_aprovacao(m: dict, chave: str, *arqs: Path) -> str:
    ap = m["aprovacoes"].get(chave)
    if not ap:
        return ""
    if ap.get("digital") not in (digital_de(chave, arqs), digital_arquivos(*arqs)):
        return "alterado"
    return "aprovado"


# --------------------------------------------------------------------------
# comandos: blocos da transcrição
# --------------------------------------------------------------------------

def ppm_de(m: dict, c: dict) -> float:
    if c.get("duracao_seg") and c.get("palavras"):
        return c["palavras"] / (c["duracao_seg"] / 60.0)
    return float(m.get("ppm", PPM))


def tabela_blocos(texto: str, ppm: float, sub: bool = False):
    blocos = blocos_principais(texto)
    total = sum(b["palavras"] for b in blocos) or 1
    linhas = ["| # | Bloco | Palavras | Duração | Começa em | % |", "|---|---|---|---|---|---|"]
    acum = 0
    for b in blocos:
        linhas.append("| %s | %s | %s | %s | %s | %d%% |" % (
            b["num"], b["nome"], milhar(b["palavras"]), dur(b["palavras"], ppm), dur(acum, ppm),
            round(100.0 * b["palavras"] / total)))
        if sub and b["subs"]:
            abertura, pos = b["palavras"] - sum(s["palavras"] for s in b["subs"]), acum
            if abertura > 0:
                linhas.append("| | — (abertura do bloco) | %s | %s | %s | |" % (milhar(abertura), dur(abertura, ppm),
                                                                              dur(pos, ppm)))
                pos += abertura
            for s in b["subs"]:
                linhas.append("| %s | — %s | %s | %s | %s | |" % (s["num"], s["nome"], milhar(s["palavras"]),
                                                                 dur(s["palavras"], ppm), dur(pos, ppm)))
                pos += s["palavras"]
        acum += b["palavras"]
    return blocos, total, linhas


def cmd_blocos(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    c = acha_conc(m, a.conc)
    pasta = p / DIR_CONC / c["pasta"]
    tpath = pasta / "transcricao.md"
    texto = le(tpath)
    if not texto:
        erro("não achei %s" % tpath)
    if impressao(texto) != c["impressao"]:
        guardada = le(pasta / ARQ_ORIGINAL)
        tem_copia = bool(guardada) and impressao(guardada) == c["impressao"]
        if a.limpar and tem_copia:
            tpath.write_text(guardada.rstrip() + "\n", encoding="utf-8")
            print("O texto de %s tinha sido alterado desde o cadastro. Recuperei o arquivo do cadastro, sem "
                  "marcadores. Marque de novo: blocos %s --marcar" % (tpath, c["tag"].lower()))
            return
        if tem_copia:
            erro("o texto de %s foi alterado desde o cadastro. Rode `blocos %s --limpar` para voltar ao arquivo "
                 "do cadastro e marque de novo." % (tpath, c["tag"].lower()))
        erro("o texto de %s foi alterado desde o cadastro. Recupere o original (%s) com: concorrente <arquivo> "
             "--substituir %s" % (tpath, c.get("origem", "?"), c["tag"].lower()))
    if a.limpar:
        tpath.write_text(texto_sem_marcadores(pasta, c, texto).rstrip() + "\n", encoding="utf-8")
        print("Marcadores removidos de %s. O arquivo voltou a ser o do cadastro." % tpath)
        return
    if a.marcar:
        if a.mapa:
            fonte_mapa = Path(a.mapa).expanduser()
            if not fonte_mapa.exists():
                erro("mapa não encontrado: %s" % fonte_mapa)
            entradas = mapa_do_texto(le(fonte_mapa))
        else:
            fonte_mapa = pasta / "raio-x.md"
            sec = divide_secoes(le(fonte_mapa), SEC_RAIOX).get("blocos", "")
            entradas = mapa_do_texto(sec)
        if not entradas:
            erro("não achei a lista de blocos em %s. Cada bloco precisa de número, nome e a primeira frase "
                 "entre aspas (veja o modelo do raio-x)." % fonte_mapa)
        novo, relatorio, problemas = marca(texto, entradas, texto_sem_marcadores(pasta, c, texto))
        if problemas:
            print("NÃO MARQUEI. Corrija a lista de blocos em %s e rode de novo:\n" % fonte_mapa)
            for pr in problemas[:12]:
                print("  - " + pr)
            if len(problemas) > 12:
                print("  - … e mais %d bloco(s) com problema." % (len(problemas) - 12))
            com_ancora = [e for e in entradas if e["ancora"]]
            if com_ancora and not [e for e in entradas if "tok" in e and e["ancora"]]:
                print("\nNenhuma primeira frase bateu. Confira se este raio-x é mesmo desta transcrição.")
            print("\nA primeira frase de cada bloco tem de ser copiada da transcrição, sem ajuste.")
            sys.exit(1)
        if impressao(novo) != c["impressao"]:
            erro("a marcação mudaria o texto da transcrição. Nada foi gravado. (Isso é um defeito do script: avise.)")
        tpath.write_text(novo, encoding="utf-8")
        print("Blocos marcados em %s (%d marcadores). Texto conferido: idêntico ao original.\n"
              % (tpath, len(relatorio)))
        meio = [r for r in relatorio if "MEIO DE FRASE" in r]
        if meio and len(meio) <= max(2, 0.3 * len(relatorio)):  # em transcrição sem pontuação não dá para saber
            print("Confira: %d marcador(es) entraram no meio de uma frase. A primeira frase do bloco deve começar "
                  "onde a frase começa. Corrija no raio-x e rode de novo:" % len(meio))
            for r in meio:
                print("  " + r)
            print()
        texto = novo
    ppm = ppm_de(m, c)
    blocos, total, linhas = tabela_blocos(texto, ppm, a.sub)
    if not [b for b in blocos if b["num"] != "0"]:
        print("%s — %s: %s palavras (~%s). Ainda sem blocos marcados."
              % (c["tag"], c["nome"], milhar(total), dur(total, ppm)))
        print("Preencha BLOCOS DA VSL no raio-x e rode:  vsl.py blocos %s --marcar" % c["tag"].lower())
        return
    print("%s — %s · %s palavras · ~%s a %.0f ppm\n" % (c["tag"], c["nome"], milhar(total), dur(total, ppm), ppm))
    print("\n".join(linhas))
    solto = [b for b in blocos if b["num"] == "0"]
    if solto:
        print("\nAtenção: %d palavras antes do primeiro bloco ficaram sem marcador." % solto[0]["palavras"])


def cmd_comparar(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    dados = []
    for c in m["concorrentes"]:
        t = le(p / DIR_CONC / c["pasta"] / "transcricao.md")
        ppm = ppm_de(m, c)
        blocos = [b for b in blocos_principais(t) if b["num"] != "0"]
        if not blocos:
            print("AVISO: %s (%s) ainda não tem blocos marcados e ficou fora da comparação." % (c["tag"], c["nome"]))
            continue
        total = sum(b["palavras"] for b in blocos_principais(t))
        acum, linhas = 0, []
        for b in blocos_principais(t):
            if b["num"] != "0":
                linhas.append({"nome": b["nome"], "pal": b["palavras"], "ini": acum, "cat": categoria(b["nome"])})
            acum += b["palavras"]
        dados.append({"c": c, "ppm": ppm, "total": total, "blocos": linhas})
    if len(dados) < 2:
        erro("preciso de pelo menos 2 concorrentes com blocos marcados para comparar.")
    print("## Estrutura lado a lado\n")
    for d in dados:
        ref = "  ← referência" if m.get("referencia") == d["c"]["tag"] else ""
        print("- **%s — %s:** %s palavras, ~%s, %d blocos%s" % (
            d["c"]["tag"], d["c"]["nome"], milhar(d["total"]), dur(d["total"], d["ppm"]), len(d["blocos"]), ref))
    print("\n### Ordem dos blocos\n")
    print("| Posição | " + " | ".join(d["c"]["tag"] for d in dados) + " |")
    print("|---|" + "---|" * len(dados))
    for i in range(max(len(d["blocos"]) for d in dados)):
        cels = []
        for d in dados:
            if i < len(d["blocos"]):
                b = d["blocos"][i]
                cels.append("%s (%s)" % (b["nome"], dur(b["pal"], d["ppm"])))
            else:
                cels.append("")
        print("| %d | %s |" % (i + 1, " | ".join(cels)))
    print("\n### Onde cada parte começa e quanto dura\n")
    ordem = []
    for d in dados:
        for b in d["blocos"]:
            if b["cat"] not in ordem:
                ordem.append(b["cat"])
    print("| Parte | " + " | ".join(d["c"]["tag"] for d in dados) + " | Em quantas |")
    print("|---|" + "---|" * (len(dados) + 1))
    for cat in ordem:
        cels, tem = [], 0
        for d in dados:
            bs = [b for b in d["blocos"] if b["cat"] == cat]
            if not bs:
                cels.append("—")
                continue
            tem += 1
            pal = sum(b["pal"] for b in bs)
            cels.append("começa em %s (%d%%) · dura %s%s" % (
                dur(bs[0]["ini"], d["ppm"]), round(100.0 * bs[0]["ini"] / (d["total"] or 1)), dur(pal, d["ppm"]),
                " · em %d trechos" % len(bs) if len(bs) > 1 else ""))
        print("| %s | %s | %d/%d |" % (cat, " | ".join(cels), tem, len(dados)))
    print("\n### Ordem resumida\n")
    for d in dados:
        seq = []
        for b in d["blocos"]:
            if not seq or seq[-1] != b["cat"]:
                seq.append(b["cat"])
        print("- **%s:** %s" % (d["c"]["tag"], " → ".join(seq)))
    print("\n(Cole estas tabelas na seção ESTRUTURA do %s e escreva a leitura embaixo: o que é padrão, o que é "
          "exceção.)" % ARQ_MERCADO)


CATEGORIAS = [
    ("mecanismo do problema", "MECANISMO DO PROBLEMA"), ("mecanismo da solucao", "MECANISMO DA SOLUÇÃO"),
    ("product build", "PRODUCT BUILD UP"), ("build up", "PRODUCT BUILD UP"), ("future pacing", "FUTURE PACING"),
    ("lead", "LEAD"), ("background", "BACKGROUND"), ("emotional", "EMOTIONAL"), ("emocional", "EMOTIONAL"),
    ("discovery", "DISCOVERY"), ("descoberta", "DISCOVERY"), ("oferta", "OFERTA"), ("fechamento", "FECHAMENTO"),
    ("pos pitch", "FECHAMENTO"), ("close", "FECHAMENTO"), ("faq", "FAQ"), ("perguntas", "FAQ"),
    ("objec", "QUEBRA DE OBJEÇÃO"), ("inimigo", "INIMIGO COMUM"), ("depoimento", "PROVA"), ("prova", "PROVA"),
    ("identifica", "IDENTIFICAÇÃO"), ("agita", "AGITAÇÃO"), ("tese", "TESE"), ("problema", "MECANISMO DO PROBLEMA"),
    ("solucao", "MECANISMO DA SOLUÇÃO"), ("produto", "PRODUCT BUILD UP"), ("metodo", "PRODUCT BUILD UP"),
    ("historia", "EMOTIONAL"), ("credencia", "BACKGROUND"), ("garantia", "OFERTA"), ("bonus", "OFERTA"),
]


def categoria(nome: str) -> str:
    n = norm(nome)
    for pista, cat in CATEGORIAS:
        if pista in n:
            return cat
    return sem_acento(nome).upper().strip() or "OUTRO"


# --------------------------------------------------------------------------
# comandos: citações e estudos
# --------------------------------------------------------------------------

def confere_raiox(p: Path, m: dict, c: dict, fontes: dict):
    """Confere as aspas do raio-x de um concorrente. Devolve dict com listas por situação."""
    r = {"exata": [], "quase": [], "nao": [], "outra": [], "curta": [], "aviso": [], "total": 0}
    md = le(p / DIR_CONC / c["pasta"] / "raio-x.md")
    propria = fontes.get(c["tag"])
    if not md or propria is None:
        return r
    sec_atual, rot = "", ""
    for n, linha in enumerate(RE_COMENT.sub(lambda mm: "\n" * mm.group(0).count("\n"), md).splitlines(), 1):
        mh = RE_H.match(linha)
        if mh:
            k = classifica(titulo_norm(mh.group(2)), SEC_RAIOX)
            if k:
                sec_atual = k
                rot = next(x[2] for x in SEC_RAIOX if x[0] == k)
                continue
        for bruto, partes in citacoes_de(linha):
            for parte in partes:
                q = tokeniza(parte)[0]
                if not q:
                    continue
                r["total"] += 1
                tipo, pos, sem = procura(propria, q)
                if tipo == "exata":
                    r["exata"].append((n, rot, parte))
                    continue
                if len(q) < 3:  # uma ou duas palavras: costuma ser um termo, e não uma fala. Avisa e não trava.
                    r["curta"].append((n, rot, parte))
                    r["aviso"].append((n, rot, parte))
                    continue
                achou_fora = None
                for tag, f in fontes.items():
                    if tag == c["tag"]:
                        continue
                    t2, p2, _ = procura(f, q)
                    if t2 == "exata":
                        achou_fora = (tag, onde(f, p2))
                        break
                if achou_fora:
                    r["outra"].append((n, rot, parte, achou_fora[0], achou_fora[1]))
                elif tipo == "quase":
                    r["quase"].append((n, rot, parte, trecho_original(propria, pos, len(q)), sem, onde(propria, pos)))
                elif sec_atual in PARAFRASE_OK:
                    r["aviso"].append((n, rot, parte))
                else:
                    r["nao"].append((n, rot, parte, trecho_original(propria, pos, len(q)) if pos >= 0 else "", sem))
    return r


def imprime_raiox(c: dict, r: dict) -> int:
    print("CITAÇÕES — raio-x %s (%s)" % (c["tag"], c["nome"]))
    print("  %d conferidas · %d exatas · %d quase · %d não encontradas · %d de outra VSL · %d avisos"
          % (r["total"], len(r["exata"]), len(r["quase"]), len(r["nao"]), len(r["outra"]), len(r["aviso"])))
    if r["outra"]:
        print("\n  DE OUTRA VSL — contaminação. Tire do raio-x ou troque pela frase desta VSL:")
        for n, rot, parte, tag, lugar in r["outra"]:
            print("    L%d [%s] “%s”\n         → está na %s (%s), não nesta." % (n, rot, corta(parte, 100), tag, lugar))
    if r["nao"]:
        print("\n  NÃO ENCONTRADAS — ou a frase não é literal (tire as aspas), ou não está nesta VSL (tire a frase):")
        for n, rot, parte, perto, sem in r["nao"]:
            print("    L%d [%s] “%s”" % (n, rot, corta(parte, 110)))
            if perto and sem >= 0.5:
                print("         mais parecido (%d%%): “%s”" % (round(sem * 100), corta(perto, 110)))
    if r["quase"]:
        print("\n  QUASE — ajuste para ficar literal:")
        for n, rot, parte, orig, sem, lugar in r["quase"]:
            print("    L%d [%s] “%s”\n         na transcrição (%s): “%s”" % (n, rot, corta(parte, 100), lugar, corta(orig, 110)))
    if r["aviso"]:
        print("\n  AVISOS — aspas de uma ou duas palavras, ou em seção de crença/one belief, que não achei na "
              "transcrição.\n  Não travam. Se for fala da VSL, corrija; se for expressão sua ou a voz do público, "
              "tire as aspas:")
        for n, rot, parte in r["aviso"][:25]:
            print("    L%d [%s] “%s”" % (n, rot, corta(parte, 100)))
        if len(r["aviso"]) > 25:
            print("    … e mais %d." % (len(r["aviso"]) - 25))
    ruim = len(r["nao"]) + len(r["outra"]) + len(r["quase"])
    if ruim:
        print("\n  RESULTADO: %d citação(ões) para corrigir antes de aprovar este raio-x." % ruim)
    else:
        print("\n  RESULTADO: OK. %d trecho(s) entre aspas existem na transcrição%s" % (
            len(r["exata"]), "." if not r["aviso"] else
            "; %d ficaram como AVISO (acima) e são por sua conta." % len(r["aviso"])))
    print("  (O script compara as palavras, na ordem. Pontuação e maiúsculas não contam.)\n")
    return ruim


def confere_banco(p: Path, m: dict, fontes: dict):
    md = RE_COMENT.sub(lambda mm: "\n" * mm.group(0).count("\n"), le(p / ARQ_ARGS))
    expert = prepara_fonte(le(p / ARQ_EXPERT), "expert") if le(p / ARQ_EXPERT) else None
    r = {"ok": 0, "tag_errada": [], "nao": [], "sem_tag": [], "alerta": 0, "linhas": 0}
    for n, linha in enumerate(md.splitlines(), 1):
        if "⚠" in linha:
            r["alerta"] += 1
        if RE_H.match(linha):
            continue  # título do grupo: é a frase da tese, não uma citação
        cits = citacoes_de(linha)
        tags = sorted(set("V" + x for x in re.findall(r"\bV(\d+)\b", " ".join(re.findall(r"\(([^()]*)\)", linha)))))
        de_expert = bool(re.search(r"\((?:[^()]*\b)?(EXPERT|PESQUISA)\b", linha))
        if re.match(r"^\s*[-*+]\s", linha):
            r["linhas"] += 1
            if not tags and not de_expert and "⚠" not in linha:
                r["sem_tag"].append((n, corta(limpa_md(linha), 100)))
        for bruto, partes in cits:
            for parte in partes:
                q = tokeniza(parte)[0]
                if len(q) < 4:
                    continue
                em = [tag for tag, f in fontes.items() if procura(f, q)[0] in ("exata", "quase")]
                if expert and procura(expert, q)[0] in ("exata", "quase"):
                    em.append("EXPERT")
                if not em:
                    if not de_expert:
                        r["nao"].append((n, parte))
                    continue
                if tags and not (set(tags) & set(em)):
                    r["tag_errada"].append((n, parte, ", ".join(tags), ", ".join(em)))
                else:
                    r["ok"] += 1
    return r


def cmd_citacoes(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    fontes = fontes_concorrentes(p, m)
    alvo = norm(a.alvo or "todos")
    ruim = 0
    if alvo in ("todos", "tudo") or re.fullmatch(r"v\d+", alvo):
        for c in m["concorrentes"]:
            if alvo not in ("todos", "tudo") and c["tag"].lower() != alvo:
                continue
            if not le(p / DIR_CONC / c["pasta"] / "raio-x.md"):
                continue
            ruim += imprime_raiox(c, confere_raiox(p, m, c, fontes))
    if alvo in ("todos", "tudo", "banco", "argumentos") and le(p / ARQ_ARGS):
        r = confere_banco(p, m, fontes)
        print("CITAÇÕES — banco de argumentos (%s)" % ARQ_ARGS)
        print("  %d argumentos · %d citações conferidas · %d com tag errada · %d não encontradas · %d sem tag · %d ⚠️"
              % (r["linhas"], r["ok"] + len(r["tag_errada"]) + len(r["nao"]), len(r["tag_errada"]), len(r["nao"]),
                 len(r["sem_tag"]), r["alerta"]))
        if r["tag_errada"]:
            print("\n  TAG ERRADA — a frase existe, mas em outra VSL:")
            for n, parte, tags, em in r["tag_errada"]:
                print("    L%d “%s”\n         marcado (%s), está em (%s)" % (n, corta(parte, 100), tags, em))
        if r["nao"]:
            print("\n  NÃO ENCONTRADAS em nenhuma transcrição nem no material do expert (tire as aspas ou marque a origem):")
            for n, parte in r["nao"]:
                print("    L%d “%s”" % (n, corta(parte, 110)))
        if r["sem_tag"]:
            print("\n  SEM TAG de origem — todo argumento diz de onde veio: (V1), (V2 + V3), (EXPERT), (PESQUISA: link):")
            for n, txt in r["sem_tag"][:30]:
                print("    L%d %s" % (n, txt))
        if r["alerta"]:
            print("\n  %d ponto(s) com ⚠️: a tese afirma e nenhuma fonte sustenta. Resolva antes de escrever "
                  "(pedir ao expert, pesquisar ou reposicionar)." % r["alerta"])
        ruim += len(r["tag_errada"]) + len(r["nao"])
        print()
    if alvo == "tese" and le(p / ARQ_TESE):
        expert = prepara_fonte(le(p / ARQ_EXPERT), "expert")
        md = RE_COMENT.sub(lambda mm: "\n" * mm.group(0).count("\n"), le(p / ARQ_TESE))
        nao = []
        for n, linha in enumerate(md.splitlines(), 1):
            for bruto, partes in citacoes_de(linha):
                for parte in partes:
                    q = tokeniza(parte)[0]
                    if len(q) < 5:
                        continue
                    if not any(procura(f, q)[0] != "nao" for f in list(fontes.values()) + [expert]):
                        nao.append((n, parte))
        print("CITAÇÕES — tese (%s): %d frase(s) entre aspas que não estão em nenhuma transcrição nem no expert."
              % (ARQ_TESE, len(nao)))
        for n, parte in nao:
            print("    L%d “%s”" % (n, corta(parte, 110)))
        print("  (Na tese isso é aviso: frase nova sua não precisa de aspas.)\n")
    sys.exit(1 if ruim else 0)


def cmd_estudos(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    alvo = norm(a.alvo or "todos")
    if alvo in ("roteiro", "blocos"):
        blocos, _ = le_blocos(p)
        if not blocos:
            erro("ainda não há blocos escritos em %s" % (p / DIR_BLOCOS))
        tudo, mom, semf = [], 0, 0
        for b in blocos:
            men = mencoes_estudo(b["fala"])
            mom += momentos_de_estudo(men)
            semf += sem_fonte_nomeada(men)
            for fr, fs, _ in men:
                tudo.append((fr, fs))
                print("  bloco %02d: %s%s" % (b["num"], corta(fr, 120), ("  [" + ", ".join(fs) + "]") if fs else ""))
        ol = le_outline(p, m["ppm"])
        fd = fontes_distintas(tudo)
        usados = len(fd) + semf
        print("\nRoteiro: %d frase(s) citando estudo, em %d momento(s) · %d fonte(s) nomeada(s): %s · %d vez(es) sem "
              "dizer de quem é" % (len(tudo), mom, len(fd), ", ".join(fd) or "nenhuma", semf))
        if ol["teto"] is not None:
            print("Estudos usados: %d. Teto do outline: %d. %s" % (
                usados, ol["teto"], "DENTRO do teto." if usados <= ol["teto"]
                else "ACIMA do teto: corte %d." % (usados - ol["teto"])))
        return
    for c in m["concorrentes"]:
        if alvo not in ("todos", "tudo") and c["tag"].lower() != alvo:
            continue
        t = le(p / DIR_CONC / c["pasta"] / "transcricao.md")
        tudo, mom, semf = [], 0, 0
        print("%s — %s" % (c["tag"], c["nome"]))
        for b in blocos_principais(t):
            men = mencoes_estudo(b["texto"])
            mom += momentos_de_estudo(men)
            semf += sem_fonte_nomeada(men)
            for fr, fs, _ in men:
                tudo.append((fr, fs))
                print("  bloco %s: %s%s" % (b["num"], corta(fr, 120), ("  [" + ", ".join(fs) + "]") if fs else ""))
        fd = fontes_distintas(tudo)
        print("  → %d frase(s) com cara de estudo, em %d momento(s) · %d fonte(s) nomeada(s): %s · %d vez(es) sem "
              "dizer de quem é\n" % (len(tudo), mom, len(fd), ", ".join(fd) or "nenhuma", semf))
    print("(É uma pista, e não a lista. Entra frase que só anuncia o estudo, e fica de fora prova contada sem as "
          "palavras estudo, pesquisa, literatura ou o nome de uma instituição. Confira lendo.)")


# --------------------------------------------------------------------------
# comandos: travas
# --------------------------------------------------------------------------

def checa_tese(p: Path, m: dict):
    md = le(p / ARQ_TESE)
    secs = secoes_da_tese(md)
    linhas, trava, dados = [], [], []
    for k, _, rot, tipo in SEC_TESE:
        est = preenchida(secs.get(k, ""))
        if est == "ok":
            faltas = [c for c, t, _ in colchetes(secs.get(k, "")) if t in ("falta", "campo")]
            linhas.append(("OK", rot, ("com %d colchete(s): %s" % (len(faltas), ", ".join(corta(f, 30) for f in faltas[:4])))
                           if faltas else ""))
            if faltas:
                dados.extend("%s: [%s]" % (rot, f) for f in faltas)
        elif tipo == "essencial":
            linhas.append(("FALTA", rot, "vazia" if est == "vazia" else "só tem colchete"))
            trava.append(rot)
        else:
            linhas.append(("DADO", rot, "sem dado"))
            dados.append("%s: sem dado" % rot)
    pontos = secs.get("pontos", "")
    np_ = len(re.findall(r"(?m)^\s*(?:\*\*)?\d+\\?[.)]", tira_escapes(RE_COMENT.sub("", pontos))))
    nprova = len(re.findall(r"(?i)\*?prova:?\*?", RE_COMENT.sub("", pontos)))
    extras = []
    if np_:
        extras.append("Pontos lógicos: %d, %d com prova indicada." % (np_, nprova))
        if np_ < 6:
            extras.append("Poucos pontos lógicos (%d): o mecanismo costuma precisar de mais passos para ficar crível." % np_)
    sol = RE_COMENT.sub("", secs.get("mec_solucao", ""))
    if not re.search(r"(?i)nome do mecanismo:\*{0,2}\s*\S", sol):
        extras.append("Nome do mecanismo não está preenchido (linha “Nome do mecanismo:” em MECANISMO DA SOLUÇÃO).")
    if not [x for x in numeros(RE_COMENT.sub("", secs.get("promessas", ""))) if x[1] in ("dias", "semanas", "meses", "horas")]:
        extras.append("Nenhuma promessa com prazo (dias, semanas, meses).")
    banco = le(p / ARQ_ARGS)
    nargs = len(re.findall(r"(?m)^\s*[-*+]\s", RE_COMENT.sub("", banco)))
    alertas = RE_COMENT.sub("", banco).count("⚠")
    if nargs < 5:
        trava.append("BANCO DE ARGUMENTOS (%s) com menos de 5 argumentos" % ARQ_ARGS)
    extras.append("Banco de argumentos: %d argumento(s), %d com ⚠️ por resolver." % (nargs, alertas))
    return linhas, trava, dados, extras


def checa_outline(p: Path, m: dict):
    ol = le_outline(p, m["ppm"])
    trava, avisos, linhas = [], [], []
    if not ol["existe"]:
        return [("FALTA", ARQ_TESE, "arquivo não existe")], [ARQ_TESE], [], ol
    est = preenchida(ol["secs"].get("formato", ""), 15)
    linhas.append(("OK" if est == "ok" else "FALTA", "FORMATO", ""))
    if est != "ok":
        trava.append("FORMATO")
    nb = len(ol["blocos"])
    if nb < 4:
        linhas.append(("FALTA", "BLOCOS DA VSL", "%d bloco(s) na tabela" % nb))
        trava.append("BLOCOS DA VSL (tabela com número, bloco, função e minutagem)")
    else:
        sem_alvo = [b["num"] for b in ol["blocos"] if b["palavras"] is None]
        quebrado = [b["num"] for b in ol["blocos"] if "." in b["num"]]
        total = sum(b["palavras"] or 0 for b in ol["blocos"])
        linhas.append(("OK", "BLOCOS DA VSL", "%d blocos · %s palavras · ~%s" % (nb, milhar(total), dur(total, m["ppm"]))))
        if sem_alvo:
            trava.append("BLOCOS DA VSL: bloco(s) sem minutagem nem palavras: %s" % ", ".join(sem_alvo))
        if quebrado:
            trava.append("BLOCOS DA VSL: use numeração simples (01, 02, 03…), sem %s" % ", ".join(quebrado))
    top = RE_COMENT.sub("", ol["secs"].get("topicos", ""))
    com_topico = set(int(x) for x in re.findall(r"(?m)^#{2,6}\s+\D{0,12}?(\d+)", top))
    faltam_top = [b["num"] for b in ol["blocos"] if "." not in b["num"] and int(b["num"]) not in com_topico]
    if ol["blocos"] and faltam_top:
        linhas.append(("FALTA", "TÓPICOS POR BLOCO", "sem tópicos: bloco(s) %s" % ", ".join(faltam_top)))
        trava.append("TÓPICOS POR BLOCO")
    elif ol["blocos"]:
        linhas.append(("OK", "TÓPICOS POR BLOCO", ""))
    nums = set(int(b["num"]) for b in ol["blocos"] if "." not in b["num"])
    if not ol["mapa"]:
        linhas.append(("FALTA", "MAPA DE ARGUMENTOS", "vazio"))
        trava.append("MAPA DE ARGUMENTOS")
    else:
        sem_casa = [x["id"] or x["arg"] for x in ol["mapa"] if not x["mora"]]
        casa_ruim = [x["id"] or x["arg"] for x in ol["mapa"] if x["mora"] and int(x["mora"][0]) not in nums]
        duas = [x["id"] or x["arg"] for x in ol["mapa"] if len(x["mora"]) > 1]
        sem_chave = [x["id"] or x["arg"] for x in ol["mapa"] if not x["chaves"]]
        linhas.append(("OK", "MAPA DE ARGUMENTOS", "%d argumento(s)" % len(ol["mapa"])))
        if sem_casa:
            trava.append("MAPA: sem bloco em “Mora em”: %s" % ", ".join(corta(s, 30) for s in sem_casa[:8]))
        if casa_ruim:
            trava.append("MAPA: “Mora em” aponta para bloco que não existe em BLOCOS DA VSL: %s" % ", ".join(corta(s, 30) for s in casa_ruim[:8]))
        if duas:
            trava.append("MAPA: argumento morando em mais de um bloco (cada um mora em UM): %s" % ", ".join(corta(s, 30) for s in duas[:8]))
        if sem_chave:
            avisos.append("MAPA: %d argumento(s) sem palavras-chave — o script não consegue vigiar repetição deles: %s"
                          % (len(sem_chave), ", ".join(corta(s, 24) for s in sem_chave[:6])))
        # todo ponto lógico da tese tem casa?
        tese = ol["secs"].get("pontos", "")
        npl = [int(x) for x in re.findall(r"(?m)^\s*(?:\*\*)?(\d+)\\?[.)]", tira_escapes(RE_COMENT.sub("", tese)))]
        cobertos = set()
        for x in ol["mapa"]:
            for a_, b_ in re.findall(r"PL\s*(\d+)(?:\s*[-–a]\s*(?:PL\s*)?(\d+))?", sem_acento(x["id"]).upper()):
                cobertos.update(range(int(a_), int(b_ or a_) + 1))
        orfaos = sorted(set(npl) - cobertos)
        if npl and orfaos:
            avisos.append("Pontos lógicos da tese sem casa no mapa (use o ID “PL<n>”): %s" % ", ".join(str(o) for o in orfaos))
    if not ol["termos"]:
        avisos.append("TERMOS OFICIAIS vazio: defina ao menos o nome do mecanismo, do produto e das fases.")
    if ol["teto"] is None:
        avisos.append("TETO DE ESTUDOS sem número. Regra: no máximo o que a VSL de referência usa "
                      "(rode: vsl.py referencia).")
    return linhas, trava, avisos, ol


def cmd_checklist(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    if norm(a.qual or "tese") not in ("tese", "outline"):
        erro("use: checklist tese")
    linhas, trava, dados, extras = checa_tese(p, m)
    linhas_o, trava_o, avisos, ol = checa_outline(p, m)
    print("CHECKLIST DA TESE — %s\n" % ARQ_TESE)
    print("  A TESE")
    for st, rot, obs in linhas:
        print("  %-6s %-28s %s" % (st, rot, obs))
    print("\n  O OUTLINE (no mesmo arquivo)")
    for st, rot, obs in linhas_o:
        print("  %-6s %-28s %s" % (st, rot, obs))
    for av in avisos:
        print("  AVISO  " + av)
    print()
    for e in extras:
        print("  · " + e)
    if dados:
        print("\n  DADOS EM ABERTO:")
        for d in dados:
            print("    - " + d)
    trava = trava + trava_o
    if trava:
        print("\n  RESULTADO: NÃO ESCREVA nenhum bloco ainda. Falta: %s." % "; ".join(trava))
        sys.exit(1)
    est = estado_aprovacao(m, "tese", p / ARQ_TESE, p / ARQ_ARGS)
    print("\n  RESULTADO: tese completa%s" % (
        " e aprovada. Pode escrever." if est == "aprovado" else
        ", mas mudou depois de aprovada. Mostre ao usuário o que mudou e peça a aprovação de novo." if est == "alterado"
        else ". Mostre ao usuário e só registre `aprovar tese` quando ele aprovar."))


# --------------------------------------------------------------------------
# comandos: escrita e revisão
# --------------------------------------------------------------------------

def numeros_das_fontes(p: Path, m: dict):
    """As chaves dos números que existem na tese (com o outline), no banco e no material do expert."""
    chaves = set()
    for arq in (ARQ_TESE, ARQ_ARGS, ARQ_EXPERT):
        for val, unidade, _, _ in numeros(RE_COMENT.sub("", le(p / arq))):
            chaves.add(chave_num(val, unidade))
    return chaves


def analisa(p: Path, m: dict, alvo=None, lead=None):
    """Relatório da escrita. alvo = número de um bloco (confere só ele contra os anteriores) ou None (tudo)."""
    L = []
    ol = le_outline(p, m["ppm"])
    blocos, leads = le_blocos(p)
    if not blocos:
        return ["Ainda não há blocos escritos em %s." % (p / DIR_BLOCOS)], 0, 0, "nada para conferir."
    # daqui para baixo, "texto" é só a fala: sem indicação de gravação e sem dado entre colchetes
    blocos = [dict(b, texto=b["fala"]) for b in blocos]
    leads = [dict(x, texto=x["fala"]) for x in leads]
    lead_principal = blocos[0]
    if lead is not None:
        troca = [x for x in leads if x["num"] == lead]
        if not troca:
            return ["Não achei a lead %02d em %s." % (lead, p / DIR_BLOCOS / DIR_LEADS)], 0, 0, "nada para conferir."
        blocos = [dict(troca[0], num=blocos[0]["num"], titulo=troca[0]["titulo"])] + blocos[1:]
    if alvo is not None:
        foco = [b for b in blocos if b["num"] == alvo]
        if not foco:
            return ["Não achei o bloco %02d em %s." % (alvo, p / DIR_BLOCOS)], 0, 0, "nada para conferir."
        vistos = [b for b in blocos if b["num"] <= alvo]
    else:
        foco, vistos = blocos, blocos
    ppm = m["ppm"]
    alvos = dict((int(b["num"]), b) for b in ol["blocos"] if "." not in b["num"])
    cont, ver = Counter(), 0  # cont: pontos de ATENÇÃO por tipo · ver: pares "mesma ideia" para ler

    def rot(b):
        return "bloco %02d" % b["num"]

    def lembrete_previsto(ra, rb):
        na, nb = (int(re.sub(r"\D", "", x) or 0) for x in (ra, rb))
        ids = []
        for arg in ol["mapa"]:
            if not arg["mora"]:
                continue
            casa, lemb = int(arg["mora"][0]), set(int(x) for x in arg["lembrete"])
            if (casa == na and nb in lemb) or (casa == nb and na in lemb):
                ids.append(arg["id"] or corta(arg["arg"], 24))
        return (" · o mapa prevê lembrete de %s entre estes dois blocos: confira se é ele" % ", ".join(ids)) if ids else ""

    # 1. minutagem
    L.append("## 1. Minutagem\n")
    L.append("| Bloco | Palavras | Duração | Alvo | Diferença |")
    L.append("|---|---|---|---|---|")
    tot = tot_alvo = 0
    fora_min = []
    for b in foco:
        w = conta_palavras(b["texto"])
        tot += w
        al = alvos.get(b["num"])
        if al and al["palavras"]:
            tot_alvo += al["palavras"]
            d = (w - al["palavras"]) / float(al["palavras"]) * 100
            nd_b = sum(1 for _, t, _ in colchetes(b["cru"]) if t in ("falta", "campo"))
            if abs(d) <= 10:
                marca_ = "ok"
            elif d < 0 and nd_b:  # está curto, mas ainda falta entrar dado: não dá para cobrar a minutagem
                marca_ = "abaixo, com %d dado(s) ainda por entrar" % nd_b
            else:
                marca_ = "FORA (±10%)"
                cont["minutagem"] += 1
                fora_min.append("- ATENÇÃO %s: %s palavras para um alvo de %s (%+.0f%%). A tolerância é de 10%% para cima "
                                "ou para baixo." % (rot(b), milhar(w), milhar(al["palavras"]), d))
            L.append("| %02d %s | %s | %s | %s (%s) | %+.0f%% %s |" % (
                b["num"], corta(b["titulo"], 34), milhar(w), dur(w, ppm), milhar(al["palavras"]),
                dur(al["palavras"], ppm), d, marca_))
        else:
            L.append("| %02d %s | %s | %s | sem alvo no outline | |" % (b["num"], corta(b["titulo"], 34), milhar(w), dur(w, ppm)))
    if alvo is None:
        L.append("| **Total** | **%s** | **%s** | %s | |" % (milhar(tot), dur(tot, ppm),
                                                             ("%s (%s)" % (milhar(tot_alvo), dur(tot_alvo, ppm))) if tot_alvo else ""))
        faltam = [b for b in ol["blocos"] if "." not in b["num"] and int(b["num"]) not in set(x["num"] for x in blocos)]
        if faltam:
            L.append("\nBlocos do outline ainda não escritos: %s." % ", ".join("%s %s" % (b["num"], b["nome"]) for b in faltam))
    if fora_min:
        L.append("")
        L += fora_min
    ndado = sum(1 for b in foco for _, t, _ in colchetes(b["cru"]) if t in ("falta", "campo"))
    L.append("\nA contagem é só da fala (número e “R$” contam uma palavra cada)."
             + ((" %d dado(s) entre colchetes ficam de fora: quando a frase de verdade entrar, a duração sobe." % ndado)
                if ndado else ""))
    L.append("")

    # 2. pendências
    L.append("## 2. Pendências entre colchetes\n")
    npend = 0
    for b in foco:
        itens = [(c, t) for c, t, _ in colchetes(b["cru"])]
        dados_ = [c for c, t in itens if t in ("falta", "campo")]
        cena = [c for c, t in itens if t == "cena"]
        if dados_:
            npend += len(dados_)
            L.append("- **%s:** %s" % (rot(b), " · ".join("[%s]" % d for d in dados_)))
        if cena:
            L.append("- %s, indicação de gravação (não é pendência): %s" % (rot(b), " · ".join("[%s]" % c for c in cena[:6])))
    L.append(("\n%d dado(s) em aberto." % npend) if npend
             else "Nenhum dado pendente.")
    L.append("")

    # 3. termos
    L.append("## 3. Palavras proibidas e termos oficiais\n")
    achou = False
    for b in foco:
        for t, fr in acha_termos(b["texto"], ol["proibidas"]):
            L.append("- ATENÇÃO %s: palavra proibida **%s** → “%s”" % (rot(b), t, corta(fr, 100)))
            cont["palavra proibida"] += 1
            achou = True
        for c, tipo, _ in colchetes(b["cru"]):  # a imagem vetada costuma morar na indicação de gravação
            if tipo != "cena":
                continue
            for t, _ in acha_termos(c, ol["proibidas"]):
                L.append("- ATENÇÃO %s: palavra proibida **%s** na indicação de gravação → [%s]" % (rot(b), t, corta(c, 100)))
                cont["palavra proibida"] += 1
                achou = True
        for termo in ol["termos"]:
            for t, fr in acha_termos(b["texto"], termo["evitar"]):
                L.append("- ATENÇÃO %s: usou **%s**; o termo oficial é **%s** → “%s”" % (rot(b), t, termo["oficial"], corta(fr, 90)))
                cont["termo fora do oficial"] += 1
                achou = True
    if not achou:
        L.append("Nada encontrado." if (ol["proibidas"] or ol["termos"]) else
                 "O outline ainda não tem termos oficiais nem palavras proibidas.")
    L.append("")

    # 4. números: o mesmo dado dito de dois jeitos
    L.append("## 4. Números\n")
    chaves = numeros_das_fontes(p, m)
    por_unidade = defaultdict(lambda: defaultdict(set))
    nums_foco = set(b["num"] for b in foco)
    for b in vistos:
        for val, unidade, _, _ in numeros(b["texto"]):
            if unidade in UNID_FORTE:
                por_unidade[unidade][round(val, 2)].add(b["num"])
    cadeias = []
    for u, vs in sorted(por_unidade.items()):
        vals, atual = sorted(vs), []
        for v in vals:
            perto = atual and ((v - atual[-1]) / v <= 0.04 or (v - atual[-1] <= 1 and 5 <= v <= 30))
            if perto:
                atual.append(v)
            else:
                if len(atual) > 1:
                    cadeias.append((u, atual))
                atual = [v]
        if len(atual) > 1:
            cadeias.append((u, atual))
    cadeias = [(u, c) for u, c in cadeias if any(set(vs_) & nums_foco for vs_ in (por_unidade[u][v] for v in c))
               and any(chave_num(v, u) not in chaves for v in c)]
    if cadeias:
        L.append("**Valores parecidos na mesma unidade** (é o mesmo dado dito de dois jeitos? confira):\n")
        for u, c in cadeias[:12]:
            L.append("- " + " · ".join("%s (bloco %s)" % (fmt_num(v, u), ", ".join("%02d" % x for x in sorted(por_unidade[u][v])))
                                       for v in c))
        L.append("")
    else:
        L.append("Nenhum valor parecido dito de dois jeitos.\n")

    # 5. repetição
    L.append("## 5. Repetição entre blocos\n")
    unidades = [(rot(b), b["texto"]) for b in vistos]
    foco_rot = set(rot(b) for b in foco)
    exatas = [x for x in repeticoes_exatas(unidades) if foco_rot & set(x[1])]
    if exatas:
        L.append("**Trechos iguais (6 palavras ou mais em sequência):**\n")
        for txt, ondes, tam in exatas[:25]:
            L.append("- ATENÇÃO %s → “%s”" % (", ".join(ondes), corta(txt, 130)))
        if len(exatas) > 25:
            L.append("- … e mais %d." % (len(exatas) - 25))
        cont["trecho repetido"] += len(exatas)
        L.append("")
    oficiais = set()
    for t in ol["termos"]:
        oficiais.update(conteudo(tokeniza(t["oficial"])[0]))
    ideias = [x for x in mesma_ideia(unidades, ignorar=oficiais) if x[0] in foco_rot or x[1] in foco_rot]
    if ideias:
        L.append("**Mesma ideia em dois blocos (palavras raras em comum).** O script não sabe se é repetição ou o "
                 "lembrete que o mapa prevê: leia os dois trechos.\n")
        ver += len(ideias)
        for ra, rb, comuns, ta, tb in ideias[:20]:
            L.append("- VER %s × %s: %s%s" % (ra, rb, ", ".join(comuns[:10]), lembrete_previsto(ra, rb)))
            L.append("  - %s: “%s”" % (ra, corta(ta, 120)))
            L.append("  - %s: “%s”" % (rb, corta(tb, 120)))
        if len(ideias) > 20:
            L.append("- … e mais %d par(es)." % (len(ideias) - 20))
        L.append("")
    if not exatas and not ideias:
        L.append("Nenhuma repetição encontrada entre os blocos.\n")
    if ol["mapa"]:
        L.append("**Mapa de argumentos (cada argumento mora em um bloco):**\n")
        viol = 0
        escritos = set(b["num"] for b in vistos)
        for arg in ol["mapa"]:
            if not arg["chaves"] or not arg["mora"]:
                continue
            casa = int(arg["mora"][0])
            lemb = set(int(x) for x in arg["lembrete"])
            nome = arg["id"] or corta(arg["arg"], 30)
            for b in vistos:
                n_ = conta_chave(b["texto"], arg["chaves"])
                if b["num"] == casa:
                    if n_ == 0 and b in foco:
                        L.append("- ATENÇÃO %s (%s) deveria estar no %s e não aparece lá." % (nome, corta(arg["arg"], 50), rot(b)))
                        viol += 1
                elif b["num"] in lemb:
                    if n_ > 2 and b in foco:
                        L.append("- ATENÇÃO %s (%s): no %s era só um lembrete e ocupa %d frases." % (nome, corta(arg["arg"], 50), rot(b), n_))
                        viol += 1
                elif n_ >= 2 and b in foco:
                    L.append("- ATENÇÃO %s (%s) mora no bloco %02d e aparece em %d frases do %s." % (nome, corta(arg["arg"], 50), casa, n_, rot(b)))
                    viol += 1
            if casa not in escritos and alvo is None:
                L.append("- %s mora no bloco %02d, que ainda não foi escrito." % (nome, casa))
        cont["argumento fora do bloco"] += viol
        if not viol:
            L.append("Todos os argumentos estão no bloco em que moram (uma frase solta em outro bloco passa; duas ou "
                     "mais, não).")
        L.append("")

    # 6. estudos
    L.append("## 6. Estudos e fontes\n")
    men, mom, semf = [], 0, 0
    for b in vistos:
        mb = mencoes_estudo(b["texto"])
        mom += momentos_de_estudo(mb)
        semf += sem_fonte_nomeada(mb)
        for fr, fs, _ in mb:
            men.append((b, fr, fs))
    fd = fontes_distintas([(fr, fs) for _, fr, fs in men])
    usados = len(fd) + semf  # fontes nomeadas + vezes em que cita estudo sem dizer de quem é
    if alvo is not None:
        aqui = [(fr, fs) for b, fr, fs in men if b["num"] in nums_foco]
        L.append("Neste bloco: %d frase(s) citando estudo." % len(aqui))
        for fr, fs in aqui:
            L.append("- %s%s" % (corta(fr, 110), ("  [" + ", ".join(fs) + "]") if fs else ""))
        L.append("%sNo roteiro até aqui (blocos 01 a %02d): %d frase(s), em %d momento(s) · %d fonte(s) nomeada(s): %s."
                 % ("\n" if aqui else "", alvo, len(men), mom, len(fd), ", ".join(fd) or "nenhuma"))
    else:
        L.append("%d frase(s) citando estudo, em %d momento(s) · %d fonte(s) nomeada(s): %s."
                 % (len(men), mom, len(fd), ", ".join(fd) or "nenhuma"))
        for b, fr, fs in men:
            L.append("- bloco %02d: %s%s" % (b["num"], corta(fr, 110), ("  [" + ", ".join(fs) + "]") if fs else ""))
        if men:
            L.append("")
    if semf:
        L.append("Em %d momento(s) o roteiro cita estudo sem dizer de quem é. Cada um conta como um estudo." % semf)
    if ol["teto"] is not None:
        if usados > ol["teto"]:
            L.append("ATENÇÃO: o teto do outline é %d estudo(s) e o roteiro usa %d. Corte %d."
                     % (ol["teto"], usados, usados - ol["teto"]))
            cont["teto de estudos"] += 1
        else:
            L.append("Estudos usados: %d. Dentro do teto do outline (%d)." % (usados, ol["teto"]))
    L.append("")

    # 7. cópia literal de concorrente
    L.append("## 7. Trechos idênticos aos dos concorrentes\n")
    fontes = fontes_concorrentes(p, m)
    achados_c = []
    for b in foco:
        A, ia, fa = tokeniza(b["texto"])
        for tag, f in fontes.items():
            for i, j, tam in trechos_comuns(A, f["toks"], 8):
                if len(conteudo(A[i:i + tam])) < 4:
                    continue
                achados_c.append((tam, b["num"], tag, " ".join(A[i:i + tam]), b["texto"][ia[i]: fa[i + tam - 1]]))
    achados_c.sort(key=lambda x: (-x[0], x[1]))
    mostrados = []
    for tam, nb, tag, chave, txt in achados_c:
        if any(chave in c for c in mostrados):
            continue
        mostrados.append(chave)
        if len(mostrados) <= 15:
            L.append("- ATENÇÃO bloco %02d × %s (%d palavras iguais): “%s”" % (nb, tag, tam, corta(txt, 130)))
    if len(mostrados) > 15:
        L.append("- … e mais %d trecho(s)." % (len(mostrados) - 15))
    cont["frase igual à de concorrente"] += len(mostrados)
    if mostrados:
        L.append("\n(Modelar é manter a ordem das batidas e o ritmo, com o conteúdo da nossa tese. Frase idêntica só se o "
                 "usuário pediu.)\n")
    else:
        L.append("Nenhum trecho de 8 palavras ou mais copiado de concorrente.\n")

    # 8. leads
    if alvo is None and leads:
        L.append("## 8. Leads alternativas\n")
        corpo = [(rot(b), b["texto"]) for b in blocos[1:]]
        todas = [("lead %02d" % x["num"], x["texto"]) for x in leads]
        principal = ("lead principal (bloco %02d)" % lead_principal["num"], lead_principal["texto"])
        for nome, txt in todas:
            w = conta_palavras(txt)
            L.append("**%s** — %s palavras (%s)" % (nome, milhar(w), dur(w, ppm)))
            rep = [x for x in repeticoes_exatas([(nome, txt)] + corpo) if nome in x[1]]
            for t_, ondes, _ in rep[:8]:
                L.append("- repete trecho de %s: “%s”" % (", ".join(o for o in ondes if o != nome), corta(t_, 110)))
            for arg in ol["mapa"]:
                if arg["chaves"] and arg["mora"] and int(arg["mora"][0]) != blocos[0]["num"]:
                    n_ = conta_chave(txt, arg["chaves"])
                    if n_ >= 2:
                        L.append("- antecipa %s (%s), que mora no bloco %02d: %d frases." % (
                            arg["id"] or "", corta(arg["arg"], 40), int(arg["mora"][0]), n_))
            outras = [principal] + [t for t in todas if t[0] != nome]
            for on, ot in outras:
                r = difflib.SequenceMatcher(None, tokeniza(txt)[0], tokeniza(ot)[0], autojunk=False).ratio()
                if r >= 0.45:
                    L.append("- %d%% parecida com a %s: bata em outro ângulo." % (round(r * 100), on))
            L.append("")
    atencao = sum(cont.values())
    resumo = ("%d ponto(s) de ATENÇÃO (%s)" % (atencao, " · ".join("%s: %d" % (k, v) for k, v in cont.items() if v))
              if atencao else "nenhum ponto de ATENÇÃO")
    if ver:
        resumo += " e %d par(es) para VER (mesma ideia em dois blocos)" % ver
    return L, atencao, ver, resumo + "."


def cmd_bloco(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    if not re.fullmatch(r"\d+", a.num.strip()):
        erro("diga o número do bloco, por exemplo:  vsl.py bloco 03")
    if int(a.num) not in [b["num"] for b in le_blocos(p)[0]]:
        erro("não achei o bloco %02d em %s. O arquivo do bloco começa pelo número: %02d-nome-do-bloco.md"
             % (int(a.num), p / DIR_BLOCOS, int(a.num)))
    L, atencao, ver, resumo = analisa(p, m, alvo=int(a.num))
    print("CONFERÊNCIA DO BLOCO %02d\n" % int(a.num))
    if estado_aprovacao(m, "tese", p / ARQ_TESE, p / ARQ_ARGS) != "aprovado":
        print("AVISO: a tese não está aprovada (ou mudou depois de aprovada). Bloco escrito sem a tese e o outline "
              "aprovados é retrabalho.\n")
    print("\n".join(L))
    print("RESULTADO: " + resumo)
    if atencao:
        print("Cada ATENÇÃO: corrija, ou explique nas Notas do bloco por que fica, antes de mostrar.")
    if ver:
        print("Cada VER: leia os dois trechos. Lembrete previsto no mapa fica; argumento contado de novo sai.")
    num = int(a.num)
    arq_b = [b["arquivo"] for b in le_blocos(p)[0] if b["num"] == num][0]
    if estado_aprovacao(m, "bloco:%02d" % num, arq_b) == "aprovado" and atencao:
        print("Este bloco já está aprovado. Não corrija por conta própria: conte ao usuário o que apareceu.")


def cmd_pendencias(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    total = 0
    alvos = [(ARQ_EXPERT, le(p / ARQ_EXPERT)), (ARQ_TESE, le(p / ARQ_TESE))]
    blocos, leads = le_blocos(p)
    alvos += [("%s/%s" % (DIR_BLOCOS, b["arquivo"].name), b["texto"]) for b in blocos]
    alvos += [("%s/%s/%s" % (DIR_BLOCOS, DIR_LEADS, b["arquivo"].name), b["texto"]) for b in leads]
    unicos, como = Counter(), {}
    for nome, txt in alvos:
        itens = [c for c, t, _ in colchetes(RE_COMENT.sub("", txt)) if t in ("falta", "campo")]
        if itens:
            print("%s" % nome)
            for c in itens:
                print("    [%s]" % c)
                k = sem_acento(c).upper()
                unicos[k] += 1
                como.setdefault(k, c)
            total += len(itens)
    if not total:
        print("Nenhuma pendência entre colchetes.")
        return
    print("\n%d pendência(s), %d diferente(s). Lista para pedir ao expert:" % (total, len(unicos)))
    for c, n in unicos.most_common():
        print("  - %s%s" % (como[c], "  (aparece %d vezes)" % n if n > 1 else ""))


def cmd_revisar(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    L, atencao, ver, resumo = analisa(p, m, lead=a.lead)
    hoje = datetime.date.today().isoformat()
    cab = ["# REVISÃO — %s" % m.get("oferta", ""), "",
           "Relatório automático de %s%s: %s" % (
               hoje, (" com a lead %02d" % a.lead) if a.lead is not None else "", resumo),
           "O script aponta; quem decide o que é repetição de propósito (uma chamada para a ação, um bordão) é o "
           "copywriter.", ""]
    antigo = le(p / ARQ_REVISAO)
    cauda = ""
    mm = re.search(r"(?m)^## Decis(?:õ|o)es.*$", antigo)
    if mm:
        cauda = antigo[mm.start():].rstrip() + "\n"
    else:
        cauda = "## Decisões\n\n<!-- O que foi cortado, de qual bloco, e o que ficou de propósito. -->\n"
    (p / ARQ_REVISAO).write_text("\n".join(cab + L) + "\n" + cauda, encoding="utf-8")
    print("\n".join(cab + L))
    print("Relatório gravado em %s" % (p / ARQ_REVISAO))


def cmd_juntar(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    blocos, leads = le_blocos(p)
    if not blocos:
        erro("não há blocos em %s" % (p / DIR_BLOCOS))
    if a.lead is not None:
        troca = [x for x in leads if x["num"] == a.lead]
        if not troca:
            erro("não achei a lead %02d em %s" % (a.lead, p / DIR_BLOCOS / DIR_LEADS))
        blocos = [dict(troca[0], num=blocos[0]["num"])] + blocos[1:]
    ppm = m["ppm"]
    total = sum(conta_palavras(b["fala"]) for b in blocos)
    pend = sum(1 for b in blocos for c, t, _ in colchetes(b["texto"]) if t in ("falta", "campo"))
    nao_aprov = []
    for i, b in enumerate(blocos):
        chave = ("lead:%02d" % a.lead) if (i == 0 and a.lead is not None) else "bloco:%02d" % b["num"]
        if estado_aprovacao(m, chave, b["arquivo"]) != "aprovado":
            nao_aprov.append(chave)
    partes = ["# %s — VSL final" % m.get("oferta", ""), "",
              "**Total:** %s palavras (~%s a %.0f palavras por minuto) · %d blocos%s" % (
                  milhar(total), dur(total, ppm), ppm, len(blocos),
                  (" · lead %02d" % a.lead) if a.lead is not None else ""), ""]
    if pend:
        partes += ["**Atenção:** ainda há %d dado(s) entre colchetes. Resolva antes de gravar." % pend, ""]
    for b in blocos:
        w = conta_palavras(b["fala"])
        partes += ["---", "", "## %02d — %s" % (b["num"], b["titulo"]), "",
                   "<!-- %s palavras · %s -->" % (milhar(w), dur(w, ppm)), "", b["cru"], ""]
    (p / ARQ_FINAL).write_text("\n".join(partes).rstrip() + "\n", encoding="utf-8")
    print("OK: %s — %d blocos, %s palavras (~%s)" % (p / ARQ_FINAL, len(blocos), milhar(total), dur(total, ppm)))
    if pend:
        print("ATENÇÃO: %d dado(s) ainda entre colchetes (rode `pendencias`)." % pend)
    if nao_aprov:
        print("ATENÇÃO: sem aprovação registrada (ou alterado depois de aprovado): %s" % ", ".join(nao_aprov))


def cmd_contar(a):
    for arq in a.arquivos:
        f = Path(arq).expanduser()
        if not f.exists():
            print("%s: não encontrado" % arq)
            continue
        md = f.read_text(encoding="utf-8", errors="replace")
        txt = so_fala(texto_do_bloco(md)) if a.bloco else "\n".join(t for _, t in segmenta(md))
        w = conta_palavras(txt)
        linha = "%s: %s palavras (~%s a %.0f ppm)" % (f.name, milhar(w), dur(w, a.ppm), a.ppm)
        if a.alvo:
            d = (w - a.alvo) / float(a.alvo) * 100
            linha += " | alvo %s -> %+.0f%% %s" % (milhar(a.alvo), d, "OK" if abs(d) <= 10 else "FORA DA TOLERANCIA (±10%)")
        print(linha)


# --------------------------------------------------------------------------
# status: onde o projeto está e qual o próximo passo
# --------------------------------------------------------------------------

def cmd_status(a):
    p = acha_projeto(a.projeto)
    m = le_manifesto(p)
    fontes = fontes_concorrentes(p, m)
    print("PROJETO: %s%s" % (m.get("oferta") or OFERTA_A_DEFINIR, (" · expert: " + m["expert"]) if m.get("expert") else ""))
    print("Pasta:   %s\n" % p)
    proximo = []

    # 00
    alterada = []
    for c in m["concorrentes"]:
        t = p / DIR_CONC / c["pasta"] / "transcricao.md"
        if not t.exists() or impressao(le(t)) != c["impressao"]:
            alterada.append(c["tag"])
    nconc = len(m["concorrentes"])
    if nconc == 0:
        print("#00 Preparação   —        nenhum concorrente cadastrado")
        proximo.append("cadastrar a VSL do concorrente (comando `concorrente`) e fazer o raio-x dela.")
    else:
        obs = "%d concorrente(s): %s" % (nconc, ", ".join("%s %s" % (c["tag"], c["nome"]) for c in m["concorrentes"]))
        if alterada:
            obs += " · TRANSCRIÇÃO ALTERADA: %s" % ", ".join(alterada)
            proximo.append("recuperar o texto original de %s (rode `integridade`). Nada segue com transcrição alterada."
                           % ", ".join(alterada))
        elif nconc < 3:
            obs += " · para a análise de mercado o método pede 3 (dá para seguir com menos, se o usuário quiser)"
        print("#00 Preparação   %-8s %s" % ("ATENÇÃO" if alterada else "ok", obs))

    # 01
    prontos = aprovados = 0
    linhas_rx = []
    for c in m["concorrentes"]:
        pasta = p / DIR_CONC / c["pasta"]
        md = le(pasta / "raio-x.md")
        secs = divide_secoes(md, SEC_RAIOX)
        vazias = [x[2] for x in RAIOX_OBRIG if preenchida(secs.get(x[0], ""), 20) != "ok"]
        nblocos = len([b for b in blocos_principais(le(pasta / "transcricao.md")) if b["num"] != "0"])
        ap = estado_aprovacao(m, "raio-x:" + c["tag"], pasta / "raio-x.md")
        if len(vazias) == len(RAIOX_OBRIG):
            linhas_rx.append("     %s %-22s não começou" % (c["tag"], corta(c["nome"], 22)))
            proximo.append("fazer o raio-x da %s (%s) — skill vsl-raio-x." % (c["tag"], c["nome"]))
            continue
        r = confere_raiox(p, m, c, fontes)
        ruim = len(r["nao"]) + len(r["outra"]) + len(r["quase"])
        faltas = []
        if nblocos < 3:
            faltas.append("blocos não marcados na transcrição")
        if vazias:
            faltas.append("seções vazias: " + ", ".join(vazias))
        if ruim:
            faltas.append("%d citação(ões) que não batem com a transcrição" % ruim)
        if faltas:
            linhas_rx.append("     %s %-22s em andamento · %s" % (c["tag"], corta(c["nome"], 22), " · ".join(faltas)))
            proximo.append("terminar o raio-x da %s: %s." % (c["tag"], "; ".join(faltas)))
        elif ap == "aprovado":
            aprovados += 1
            prontos += 1
            linhas_rx.append("     %s %-22s aprovado" % (c["tag"], corta(c["nome"], 22)))
        else:
            prontos += 1
            linhas_rx.append("     %s %-22s pronto, %s" % (c["tag"], corta(c["nome"], 22),
                                                          "ALTERADO depois de aprovado" if ap == "alterado" else "aguardando aprovação do usuário"))
            proximo.append("mostrar o raio-x da %s ao usuário e pedir aprovação." % c["tag"])
    print("#01 Raio-X       %-8s %s" % ("ok" if nconc and aprovados == nconc else ("%d/%d" % (aprovados, nconc)) if nconc else "—",
                                         "um por concorrente"))
    for l in linhas_rx:
        print(l)

    def etapa(num, nome, chave, arqs, pronto, detalhe, skill, o_que):
        ap = estado_aprovacao(m, chave, *arqs)
        if ap == "aprovado":
            print("#%s %-12s ok       aprovado" % (num, nome))
            return True
        if pronto:
            print("#%s %-12s pronto   %s" % (num, nome, "ALTERADO depois de aprovado" if ap == "alterado" else "aguardando aprovação do usuário"))
            proximo.append("mostrar %s ao usuário e pedir aprovação." % o_que)
        else:
            print("#%s %-12s —        %s" % (num, nome, detalhe))
            proximo.append("fazer %s — skill %s." % (o_que, skill))
        return False

    # 02
    secs = divide_secoes(le(p / ARQ_MERCADO), SEC_MERCADO)
    falt = [x[2] for x in SEC_MERCADO if x[0] in MERCADO_OBRIG and preenchida(secs.get(x[0], ""), 20) != "ok"]
    etapa("02", "Mercado", "mercado", [p / ARQ_MERCADO], not falt,
          "falta: " + ", ".join(falt), "vsl-mercado", "a análise de mercado (%s)" % ARQ_MERCADO)
    if m.get("referencia"):
        ref = [c for c in m["concorrentes"] if c["tag"] == m["referencia"]]
        if ref:
            print("     VSL de referência: %s %s (os blocos dela: `referencia`)" % (ref[0]["tag"], ref[0]["nome"]))
    # 03 (a tese, com o outline dentro dela)
    _, trava, dados, _ = checa_tese(p, m)
    _, trava_o, _, ol = checa_outline(p, m)
    trava = trava + trava_o
    falta_txt = "; ".join(trava[:6]) + (" e mais %d" % (len(trava) - 6) if len(trava) > 6 else "")
    tese_ok = etapa("03", "Tese", "tese", [p / ARQ_TESE, p / ARQ_ARGS], not trava,
                    "falta: " + falta_txt, "vsl-tese",
                    "a tese de marketing, com o outline (%s + %s)" % (ARQ_TESE, ARQ_ARGS))
    # 04
    blocos, leads = le_blocos(p)
    previstos = [b for b in ol["blocos"] if "." not in b["num"]]
    escritos = dict((b["num"], b) for b in blocos)
    n_ap, prox_bloco, alterados, esperando = 0, None, [], []
    for b in previstos:
        n = int(b["num"])
        if n in escritos:
            est = estado_aprovacao(m, "bloco:%02d" % n, escritos[n]["arquivo"])
            if est == "aprovado":
                n_ap += 1
            elif est == "alterado":
                alterados.append((n, b["nome"]))
            else:
                esperando.append((n, b["nome"]))
        elif prox_bloco is None:
            prox_bloco = (n, b["nome"])
    if not previstos:
        print("#04 Escrita      —        depende da tese")
    else:
        det = "%d/%d blocos aprovados" % (n_ap, len(previstos))
        if leads:
            det += " · %d lead(s) alternativa(s)" % len(leads)
        print("#04 Escrita      %-8s %s" % ("ok" if n_ap == len(previstos) else "%d/%d" % (n_ap, len(previstos)), det))
        for n, nome in alterados:
            print("     bloco %02d %-22s ALTERADO depois de aprovado" % (n, corta(nome, 22)))
        for n, nome in esperando:
            print("     bloco %02d %-22s escrito, aguardando aprovação do usuário" % (n, corta(nome, 22)))
        if tese_ok:
            if alterados:
                proximo.append("bloco(s) %s: o texto mudou depois de aprovado. Mostre ao usuário a frase antiga e a nova "
                               "e peça a aprovação de novo." % ", ".join("%02d" % n for n, _ in alterados))
            if esperando:
                proximo.append("o bloco %02d (%s) está escrito e espera a revisão do usuário." % esperando[0])
            elif prox_bloco:
                proximo.append("escrever o bloco %02d (%s) — skill vsl-escrita. Um bloco por mensagem." % prox_bloco)
    # 05
    final = p / ARQ_FINAL
    if final.exists():
        velho = any(b["arquivo"].stat().st_mtime > final.stat().st_mtime for b in blocos)
        print("#05 Revisão      %-8s %s%s" % ("ok" if estado_aprovacao(m, "final", final) == "aprovado" else "pronto",
                                              ARQ_FINAL, " · DESATUALIZADO: um bloco mudou depois" if velho else ""))
    else:
        print("#05 Revisão      —        %s ainda não foi gerado" % ARQ_FINAL)
        if previstos and n_ap == len(previstos):
            proximo.append("rodar a revisão final e juntar o roteiro — skill vsl-revisao.")
    pend = sum(1 for b in blocos for c, t, _ in colchetes(b["texto"]) if t in ("falta", "campo"))
    if pend:
        print("\nPendências entre colchetes nos blocos: %d (rode `pendencias`)." % pend)
    print("\nPRÓXIMO PASSO: %s" % (proximo[0] if proximo else "nada pendente. Projeto fechado."))
    if len(proximo) > 1:
        print("Depois: " + " | ".join(corta(x, 90) for x in proximo[1:4]))
    print("\nLEMBRETE: não avance de etapa sem o usuário pedir. Aprovação só vale dita por ele nesta conversa.")
    print("Pasta do método (referencias/regras.md, referencias/exemplos/, modelos/): %s" % RAIZ_PLUGIN)


AJUDA = """
vsl.py — Método VSL

  PROJETO
    novo ["Nome da oferta"] [--pasta DIR] [--expert NOME] [--nicho TEXTO]
                                                            cria o projeto (o nome da oferta pode ficar para depois)
    concorrente ARQUIVO [--nome "Nome"] [--duracao 38:20]   cadastra uma transcrição (.md .txt .srt .vtt)
    oferta ["Nome"] [--expert NOME] [--nicho TEXTO]         registra ou mostra a oferta, o expert e o nicho
    concorrente ARQUIVO --substituir vN                     troca a transcrição de um concorrente já cadastrado
    status                                                  onde o projeto está e qual o próximo passo
    integridade                                             confere se o texto das transcrições continua original
    aprovar ITEM [--desfazer] [--mesmo-assim]               raio-x v1 | mercado | tese | bloco 03 | lead 02 | final
                                                            (só aprova o que passa na conferência da etapa)

  #01 RAIO-X
    blocos vN --marcar [--mapa ARQ]                         marca os blocos na transcrição (lê o BLOCOS DA VSL do raio-x)
    blocos vN [--sub]                                       tabela de palavras e minutagem por bloco (--sub: com os sub-blocos)
    blocos vN --limpar                                      tira os marcadores e devolve o arquivo do cadastro
    estudos [vN]                                            frases que citam estudo, pesquisa ou instituição
    citacoes [vN]                                           confere cada frase entre aspas do raio-x com a transcrição

  #02 MERCADO
    comparar                                                estrutura dos concorrentes lado a lado
    referencia                                              mostra a VSL de referência e onde fica cada bloco dela
    referencia vN                                           define a VSL de referência (minutagem e teto de estudos)

  #03 TESE (com o outline no mesmo arquivo)
    citacoes banco                                          confere as frases e as tags (V1, V2…) do banco de argumentos
    checklist tese                                          trava: a tese e o outline estão completos? dá para escrever?

  #04 ESCRITA
    bloco NN                                                confere um bloco: minutagem, colchetes, termos, números, repetição
                                                            (ATENÇÃO = corrigir ou explicar · VER = ler e decidir)
    pendencias                                              tudo que ficou entre [COLCHETES]
    estudos roteiro                                         estudos citados no roteiro contra o teto

  #05 REVISÃO
    revisar [--lead N]                                      relatório completo em 05-revisao.md
    juntar [--lead N]                                       gera 05-vsl-final.md

  OUTROS
    contar ARQUIVO... [--alvo N] [--bloco]                  palavras e minutagem de qualquer arquivo

  -p PASTA   aponta o projeto (sem isso, o script procura na pasta atual).
"""


def main():
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:  # noqa
            pass
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("-p", "--projeto", default=argparse.SUPPRESS, help="pasta do projeto")
    ap = argparse.ArgumentParser(prog="vsl.py", description="Ferramenta do Método VSL", parents=[comum])
    sub = ap.add_subparsers(dest="cmd")

    s = sub.add_parser("novo", parents=[comum])
    s.add_argument("oferta", nargs="?")
    s.add_argument("--pasta")
    s.add_argument("--expert")
    s.add_argument("--nicho")
    s = sub.add_parser("concorrente", parents=[comum])
    s.add_argument("arquivo")
    s.add_argument("--nome")
    s.add_argument("--duracao")
    s.add_argument("--substituir", metavar="vN")
    s = sub.add_parser("oferta", parents=[comum])
    s.add_argument("nome", nargs="?")
    s.add_argument("--expert")
    s.add_argument("--nicho")
    sub.add_parser("status", parents=[comum])
    sub.add_parser("integridade", parents=[comum])
    s = sub.add_parser("aprovar", parents=[comum])
    s.add_argument("item", nargs="+")
    s.add_argument("--desfazer", action="store_true")
    s.add_argument("--mesmo-assim", dest="mesmo_assim", action="store_true")
    s = sub.add_parser("blocos", parents=[comum])
    s.add_argument("conc")
    s.add_argument("--marcar", action="store_true",
                   help="insere os marcadores de bloco e de sub-bloco, lendo o BLOCOS DA VSL do raio-x")
    s.add_argument("--mapa", help="lê a lista de blocos de outro arquivo, em vez do raio-x")
    s.add_argument("--sub", action="store_true", help="mostra também os sub-blocos na tabela (não muda a marcação)")
    s.add_argument("--limpar", action="store_true", help="tira os marcadores e devolve o arquivo do cadastro")
    s = sub.add_parser("citacoes", parents=[comum])
    s.add_argument("alvo", nargs="?")
    s = sub.add_parser("estudos", parents=[comum])
    s.add_argument("alvo", nargs="?")
    sub.add_parser("comparar", parents=[comum])
    s = sub.add_parser("referencia", parents=[comum])
    s.add_argument("conc", nargs="?")
    s = sub.add_parser("checklist", parents=[comum])
    s.add_argument("qual", nargs="?")
    s = sub.add_parser("bloco", parents=[comum])
    s.add_argument("num")
    sub.add_parser("pendencias", parents=[comum])
    s = sub.add_parser("revisar", parents=[comum])
    s.add_argument("--lead", type=int)
    s = sub.add_parser("juntar", parents=[comum])
    s.add_argument("--lead", type=int)
    s = sub.add_parser("contar", parents=[comum])
    s.add_argument("arquivos", nargs="+")
    s.add_argument("--alvo", type=int)
    s.add_argument("--ppm", type=float, default=PPM)
    s.add_argument("--bloco", action="store_true")
    sub.add_parser("ajuda", parents=[comum])

    a = ap.parse_args()
    if not hasattr(a, "projeto"):
        a.projeto = None
    comandos = {
        "novo": cmd_novo, "oferta": cmd_oferta, "concorrente": cmd_concorrente, "status": cmd_status, "integridade": cmd_integridade,
        "aprovar": cmd_aprovar, "blocos": cmd_blocos, "citacoes": cmd_citacoes, "estudos": cmd_estudos,
        "comparar": cmd_comparar, "referencia": cmd_referencia, "checklist": cmd_checklist, "bloco": cmd_bloco,
        "pendencias": cmd_pendencias, "revisar": cmd_revisar, "juntar": cmd_juntar, "contar": cmd_contar,
    }
    if a.cmd in (None, "ajuda"):
        print(AJUDA)
        return
    comandos[a.cmd](a)


if __name__ == "__main__":
    main()
