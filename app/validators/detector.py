"""Detecta o tipo de relatorio."""
def _norm(c):
    return (str(c).strip().lower().replace(" ", "")
            .replace("í", "i").replace("ç", "c").replace("ã", "a")
            .replace("á", "a").replace("é", "e").replace("ó", "o").replace("õ", "o"))


def detectar_tipo_relatorio(df, formato=""):
    if formato == "TSV":
        return "RAC17"
    if formato == "XLSX_ANIMAIS":
        return "ANI"
    cols = {_norm(c) for c in df.columns}
    if {"tipoacidente", "causaprovavel"} & cols or "vitimasnaoinfo" in cols:
        return "RAC17"
    if "destinacao" in cols or any("entorno" in c for c in cols) or any("caracteristicasdavia" in c for c in cols):
        return "ANI"
    texto = " ".join(cols)
    if "acidente" in texto:
        return "RAC17"
    if "animal" in texto or "entorno" in texto or "destinacao" in texto:
        return "ANI"
    return "DESCONHECIDO"
