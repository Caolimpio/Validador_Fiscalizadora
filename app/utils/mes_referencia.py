"""Identifica o mes de referencia a partir dos dados."""
import re
import pandas as pd

MESES_PT = {1:"Janeiro",2:"Fevereiro",3:"Marco",4:"Abril",5:"Maio",6:"Junho",
            7:"Julho",8:"Agosto",9:"Setembro",10:"Outubro",11:"Novembro",12:"Dezembro"}


def _date_like(col):
    cn = str(col).lower()
    return any(k in cn for k in ("data", "date", "ocorr", "dt", "periodo", "mes"))


def identificar_mes_referencia(df):
    datas = []
    for col in df.columns:
        if not (pd.api.types.is_datetime64_any_dtype(df[col]) or _date_like(col)):
            continue
        v = pd.to_datetime(df[col], errors="coerce", dayfirst=True).dropna()
        v = v[(v.dt.year >= 2015) & (v.dt.year <= 2100)]
        if len(v):
            datas.append(v)
    if not datas:
        for col in df.columns:
            v = pd.to_datetime(df[col], errors="coerce", dayfirst=True).dropna()
            v = v[(v.dt.year >= 2015) & (v.dt.year <= 2100)]
            if len(v) >= max(1, int(len(df[col]) * 0.3)):
                datas.append(v)
    if datas:
        modo = pd.concat(datas).dt.to_period("M").mode()
        if len(modo):
            p = modo.iloc[0]
            return f"{MESES_PT.get(p.month, p.month)}/{p.year}"
    for col in df.columns:
        for val in df[col].astype(str):
            m = re.search(r"(0?[1-9]|1[0-2])[/-](20\d{2})", val)
            if m:
                return f"{MESES_PT.get(int(m.group(1)))}/{m.group(2)}"
    return "Mes/Ano nao identificado"
