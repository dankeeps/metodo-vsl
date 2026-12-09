#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guarda.py — trava do Método VSL (gancho PreToolUse do Claude Code para Write e Edit).

Regra 2 do método: transcrição não se reescreve. Dividir em blocos é inserir marcadores, e isso
quem faz é o script (vsl.py blocos --marcar), que confere se o texto continuou idêntico.

Este gancho só age dentro de um projeto do Método VSL (pasta com projeto.json onde "metodo" é "vsl").
Ali, ele recusa o Write e o Edit em cima de uma transcricao.md que já existe. Em qualquer outro
lugar, e em qualquer dúvida, ele deixa passar: nunca atrapalha o resto do trabalho.

Entrada: o JSON do gancho no stdin. Saída 0 = segue. Saída 2 = bloqueia e devolve o recado ao Claude.
"""
import json
import sys
from pathlib import Path


def main() -> int:
    try:
        dados = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return 0
    if dados.get("tool_name") not in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        return 0
    entrada = dados.get("tool_input") or {}
    alvo = entrada.get("file_path") or entrada.get("notebook_path") or ""
    if not alvo:
        return 0
    try:
        caminho = Path(alvo).expanduser()
        if not caminho.is_absolute():
            caminho = Path(dados.get("cwd") or ".") / caminho
        caminho = caminho.resolve()
    except Exception:
        return 0
    if caminho.name not in ("transcricao.md", ".original.md") or not caminho.exists():
        return 0  # criar uma transcrição nova pode; o que não pode é mexer numa que já existe
    # .../<projeto>/01-concorrentes/<vN-nome>/transcricao.md
    if caminho.parent.parent.name != "01-concorrentes":
        return 0
    manifesto = caminho.parent.parent.parent / "projeto.json"
    try:
        if json.loads(manifesto.read_text(encoding="utf-8")).get("metodo") != "vsl":
            return 0
    except Exception:
        return 0
    sys.stderr.write(
        "BLOQUEADO pelo Método VSL: a transcrição não se reescreve (regra 2).\n"
        "Arquivo: %s\n"
        "Para dividir em blocos, preencha BLOCOS DA VSL no raio-x (a primeira frase de cada bloco entre aspas) "
        "e rode:\n"
        "  python3 \"%s\" blocos <vN> --marcar\n"
        "O script insere os marcadores e confere que o texto continuou idêntico. "
        "Para tirar os marcadores: blocos <vN> --limpar.\n"
        "Se a transcrição veio errada, corrija o arquivo de origem e troque com: "
        "concorrente <arquivo> --substituir <vN>. Não edite esta.\n"
        % (caminho, Path(__file__).resolve().parent / "vsl.py")
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
