"""Leitura robusta dos relatorios (autodeteccao de formato).

Retorna (df, formato, meta). meta indica como mapear indice df -> linha real do Excel.
"""
import io
import pandas as pd


def _ler_tsv(conteudo):
    for enc in ("latin-1", "utf-8", "cp1252"):
        try:
            return pd.read_csv(io.BytesIO(conteudo), sep="\t", dtype=str, encoding=enc)
        except Exception:
            continue
    return pd.read_csv(io.BytesIO(conteudo), sep="\t", dtype=str, encoding="latin-1", on_bad_lines="skip")


def _montar_header_animais(raw):
    hdr = raw.iloc[1].fillna("").tolist()
    sub = raw.iloc[2].fillna("").tolist()
    final, vistos = [], {}
    for a, b in zip(hdr, sub):
        a = str(a).strip(); b = str(b).strip()
        nome = a if a and a != "nan" else (b if b and b != "nan" else "col")
        if nome in vistos:
            vistos[nome] += 1; nome = f"{nome}_{vistos[nome]}"
        else:
            vistos[nome] = 0
        final.append(nome)
    df = raw.iloc[3:].copy()
    df.columns = final
    return df.reset_index(drop=True)


def carregar(uploaded_file):
    if hasattr(uploaded_file, "read"):
        conteudo = uploaded_file.read()
    else:
        with open(uploaded_file, "rb") as f:
            conteudo = f.read()
    cab = conteudo[:64]

    if cab[:5].lower() == b"grupo" or (b"\t" in conteudo[:300] and cab[:2] != b"PK"):
        df = _ler_tsv(conteudo)
        return df, "TSV", {"conteudo": conteudo, "data_row_offset": 2, "sheet_index": 0, "nativo_xlsx": False}

    if cab[:2] == b"PK":
        xls = pd.ExcelFile(io.BytesIO(conteudo))
        raw = pd.read_excel(io.BytesIO(conteudo), sheet_name=xls.sheet_names[0], header=None, dtype=object)
        primeira = str(raw.iloc[0, 0]).upper()
        if "ATROPELAMENTO" in primeira or "ANIMA" in primeira:
            df = _montar_header_animais(raw)
            return df, "XLSX_ANIMAIS", {"conteudo": conteudo, "data_row_offset": 4, "sheet_index": 0, "nativo_xlsx": True}
        df = pd.read_excel(io.BytesIO(conteudo), sheet_name=xls.sheet_names[0], dtype=object)
        return df, "XLSX", {"conteudo": conteudo, "data_row_offset": 2, "sheet_index": 0, "nativo_xlsx": True}

    if cab[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        df = pd.read_excel(io.BytesIO(conteudo), dtype=object)
        return df, "XLS", {"conteudo": conteudo, "data_row_offset": 2, "sheet_index": 0, "nativo_xlsx": False}

    df = _ler_tsv(conteudo)
    return df, "TSV", {"conteudo": conteudo, "data_row_offset": 2, "sheet_index": 0, "nativo_xlsx": False}
