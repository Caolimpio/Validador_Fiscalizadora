"""Geracao do Excel de saida.

Regras:
- NAO altera os dados existentes do arquivo enviado.
- Pinta de amarelo as LINHAS inteiras com inconsistencia.
- Adiciona UMA UNICA coluna "OBS" no FINAL da tabela, com a descricao do que
  deve ser corrigido para cada inconsistencia (somente nas linhas com erro).
"""
import io
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font

AMARELO = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")


def _texto_obs(detalhes, idx):
    return " | ".join(detalhes.get(idx, []))


def gerar_excel_pintando_original(conteudo_bytes, detalhes, data_row_offset, sheet_index=0):
    """Abre o XLSX ORIGINAL, pinta as linhas com erro e cria a coluna OBS no final.

    detalhes: dict {idx_df_0based: [descricoes]}
    data_row_offset: linha do Excel (1-based) da 1a linha de DADOS.
    O cabecalho fica na linha (data_row_offset - 1).
    """
    wb = load_workbook(io.BytesIO(conteudo_bytes))
    ws = wb.worksheets[sheet_index]
    max_col = ws.max_column
    obs_col = max_col + 1
    header_row = data_row_offset - 1

    # cabecalho da nova coluna OBS
    hc = ws.cell(row=header_row, column=obs_col, value="OBS")
    hc.font = Font(bold=True)

    for idx, descrs in detalhes.items():
        r = idx + data_row_offset
        # pinta a linha inteira (incluindo a celula OBS)
        for c in range(1, obs_col + 1):
            ws.cell(row=r, column=c).fill = AMARELO
        ws.cell(row=r, column=obs_col, value=" | ".join(descrs))

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def gerar_excel_dataframe(df, detalhes, sheet_name="Dados"):
    """Para arquivos NAO-xlsx (TSV/Acidentes): escreve xlsx com os MESMOS dados,
    adiciona a coluna OBS no final e pinta as linhas com erro."""
    df_out = df.copy()
    df_out["OBS"] = [" | ".join(detalhes.get(i, [])) for i in df_out.index]

    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df_out.to_excel(writer, index=False, sheet_name=sheet_name)
        ws = writer.sheets[sheet_name]
        max_col = ws.max_column
        for i in detalhes:
            r = i + 2  # +1 cabecalho, +1 base-1
            for c in range(1, max_col + 1):
                ws.cell(row=r, column=c).fill = AMARELO
    return out.getvalue()
