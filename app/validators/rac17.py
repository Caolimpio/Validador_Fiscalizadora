"""Validacoes RAC17 (Relatorio de Acidentes).

Identifica linhas com inconsistencia SEM alterar o arquivo de upload.
Retorna (linhas_com_erro, detalhes).

Classificacao do acidente (coluna TipoOcorrencia / DescrOcorrencia):
  1.1 = Acidente sem Vitima
  1.2 = Acidente com Vitima
  1.3 = Acidente com Vitima Fatal
"""
import pandas as pd

EMAIL_RAC17 = """Assunto:
LOTE_XX - Ocorrencias de Acidentes para Correcao - {mes}

Corpo:
Prezados, bom dia.
Segue anexa a planilha com as correcoes necessarias referentes aos acidentes do mes de {mes}.
As ocorrencias que necessitam ajuste estao destacadas em amarelo.
Por gentileza, informar assim que as correcoes estiverem finalizadas.
Obrigado.
Atenciosamente,"""

COL_TIPO_OCORR = "TipoOcorrencia"      # 1.1 / 1.2 / 1.3
COL_DESCR_OCORR = "DescrOcorrencia"
COL_VNI = "VitimasNaoInfo"
COL_TIPO = "TipoAcidente"
COL_CAUSA = "CausaProvavel"
COL_ILESOS = "Ilesos"
COL_LEVES = "VitimasLeves"
COL_MOD = "VitimasModeradas"
COL_GRAVES = "VitimasGraves"
COL_FATAIS = "VitimasFatais"
TIPOS_NAO_PERMITIDOS = ("11.1", "11.2")


def _s(v):
    return str(v).strip() if pd.notna(v) and str(v).strip().lower() != "nan" else ""


def _i(v):
    s = _s(v)
    try:
        return int(float(s)) if s else 0
    except Exception:
        return 0


def _ach(df, nome):
    for c in df.columns:
        if str(c).strip().lower() == nome.lower():
            return c
    return None


def validar_rac17(df):
    c_to = _ach(df, COL_TIPO_OCORR)
    c_descr = _ach(df, COL_DESCR_OCORR)
    c_vni = _ach(df, COL_VNI)
    c_tipo = _ach(df, COL_TIPO)
    c_causa = _ach(df, COL_CAUSA)
    c_ile = _ach(df, COL_ILESOS)
    c_lev = _ach(df, COL_LEVES)
    c_mod = _ach(df, COL_MOD)
    c_gra = _ach(df, COL_GRAVES)
    c_fat = _ach(df, COL_FATAIS)

    linhas, detalhes = set(), {}

    def marca(i, txt):
        linhas.add(i)
        detalhes.setdefault(i, []).append(txt)

    def classificacao(i):
        """Retorna '1.1', '1.2', '1.3' ou '' a partir de TipoOcorrencia/DescrOcorrencia."""
        if c_to:
            v = _s(df.at[i, c_to])
            if v.startswith(("1.1", "1.2", "1.3")):
                return v[:3]
        if c_descr:
            d = _s(df.at[i, c_descr]).lower()
            if "fatal" in d:
                return "1.3"
            if "sem v" in d:
                return "1.1"
            if "com v" in d:
                return "1.2"
        return ""

    for i in df.index:
        # --- Regra 1: Vitima nao informada ---
        if c_vni and _i(df.at[i, c_vni]) > 0:
            marca(i, "Vitima nao informada.")

        # --- Regra 2: Tipo ou Causa nao definidos (colunas TipoAcidente / CausaProvavel) ---
        if c_tipo and _s(df.at[i, c_tipo]).lower().replace(" ", "") in ("naodef", "naodefinido"):
            marca(i, "Tipo ou causa do acidente nao definida.")
        elif c_causa and _s(df.at[i, c_causa]).lower().replace(" ", "") in ("naodef", "naodefinido"):
            marca(i, "Tipo ou causa do acidente nao definida.")

        # --- Regra 3: Tipos de acidente nao permitidos (11.1 / 11.2) ---
        if c_tipo:
            v = _s(df.at[i, c_tipo])
            if v.startswith(TIPOS_NAO_PERMITIDOS) or "queda de moto" in v.lower():
                marca(i, "Tipo de acidente nao permitido para classificacao pelo CCO.")

        # --- Regra 4: Coerencia entre a classificacao e as vitimas registradas ---
        cls = classificacao(i)
        ile = _i(df.at[i, c_ile]) if c_ile else 0
        lev = _i(df.at[i, c_lev]) if c_lev else 0
        mod = _i(df.at[i, c_mod]) if c_mod else 0
        gra = _i(df.at[i, c_gra]) if c_gra else 0
        fat = _i(df.at[i, c_fat]) if c_fat else 0
        feridos = lev + mod + gra

        if cls == "1.1":
            # Acidente SEM vitima nao pode ter feridos nem fatais
            if feridos > 0 or fat > 0:
                marca(i, "Acidente sem vitima (1.1) com vitimas registradas.")
        elif cls == "1.2":
            # Acidente COM vitima nao pode ter apenas ilesos (precisa de feridos)
            if feridos == 0 and fat == 0:
                marca(i, "Acidente com vitima classificado apenas com vitimas ilesas.")
        elif cls == "1.3":
            # Acidente com vitima FATAL precisa ter ao menos 1 fatal
            if fat == 0:
                marca(i, "Acidente com vitima fatal (1.3) sem vitima fatal registrada.")

    return linhas, detalhes


def gerar_email_rac17(mes):
    return EMAIL_RAC17.format(mes=mes)
