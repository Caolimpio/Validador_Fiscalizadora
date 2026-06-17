"""Validacoes ANI (Animais). Identifica linhas com inconsistencia (sem alterar o arquivo)."""
import pandas as pd

EMAIL_ANI = """Assunto:
LOTE_XX - Ajustes em Ocorrencias com Animais - {mes}

Corpo:
Prezados, bom dia.
Segue anexa a planilha com os eventos do mes de {mes} destacados em amarelo que necessitam correcao.
Pendencias identificadas:
- Informar Caracteristicas do Entorno.
- Informar Caracteristicas da Via.
- Corrigir ocorrencias com a Destinacao em branco.
Obrigado.
Duvidas, estou a disposicao.
Atenciosamente."""


def _norm(c):
    return (str(c).strip().lower().replace(" ", "")
            .replace("í", "i").replace("ç", "c").replace("ã", "a")
            .replace("á", "a").replace("é", "e").replace("ó", "o").replace("õ", "o"))


def _ach(df, *chaves):
    for c in df.columns:
        cn = _norm(c)
        for ch in chaves:
            if ch in cn:
                return c
    return None


def _s(v):
    return str(v).strip() if pd.notna(v) and str(v).strip().lower() != "nan" else ""


def validar_ani(df):
    c_via = _ach(df, "caracteristicasdavia", "caracteristicadavia")
    c_ent = _ach(df, "caracteristicadoentorno", "caracteristicasdoentorno", "entorno")
    c_dest = _ach(df, "destinacao", "destino")

    linhas, detalhes = set(), {}

    def marca(i, txt):
        linhas.add(i); detalhes.setdefault(i, []).append(txt)

    for i in df.index:
        if c_via and _s(df.at[i, c_via]).lower() == "nao definido":
            marca(i, "Caracteristicas da via nao informadas.")
        if c_ent and _s(df.at[i, c_ent]).lower() == "nao definido":
            marca(i, "Caracteristicas do entorno nao informadas.")
        if c_dest and _s(df.at[i, c_dest]) == "":
            marca(i, "Destinacao nao preenchida.")

    return linhas, detalhes


def gerar_email_ani(mes):
    return EMAIL_ANI.format(mes=mes)
