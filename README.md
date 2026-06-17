# Validador de Relatorios Operacionais ARTESP — Via Appia Concessoes

Aplicacao em **Python + Streamlit** para validar relatorios operacionais (RAC17 e ANI)
enviados mensalmente a ARTESP, destacando inconsistencias em amarelo, preenchendo a
coluna **OBS** e gerando um modelo de e-mail para o CCO.

## Estrutura de pastas

```
validador_artesp/
├── README.md
├── requirements.txt
├── .streamlit/
│   └── config.toml            # tema (cores da empresa)
├── app/
│   ├── app.py                 # aplicacao principal (Streamlit)
│   ├── assets/
│   │   └── style.css          # CSS com as cores #1b5d5d, #ff5400 e branco
│   ├── utils/
│   │   ├── styles.py          # carregamento do CSS / componentes visuais
│   │   ├── excel_writer.py    # geracao do Excel com destaque amarelo
│   │   └── mes_referencia.py  # deteccao automatica do mes de referencia
│   └── validators/
│       ├── __init__.py
│       ├── detector.py        # identifica o tipo de relatorio
│       ├── rac17.py           # regras do RAC17 (acidentes)
│       └── ani.py             # regras do ANI (animais)
└── data_exemplo/
    ├── exemplo_rac17.xlsx
    └── exemplo_ani.xlsx
```

## Como executar

```bash
# 1. Criar e ativar ambiente virtual (opcional)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Rodar a aplicacao (a partir da pasta app/)
cd app
streamlit run app.py
```

## Funcionalidades
- Upload de arquivos `.xlsx`
- Identificacao automatica do tipo de relatorio (RAC17 / ANI)
- Validacoes especificas por relatorio
- Destaque das inconsistencias em amarelo
- Coluna **OBS** com a descricao do problema
- Deteccao automatica do mes de referencia
- Download da planilha corrigida
- Modelo de e-mail pronto para copiar

## Requisitos tecnicos
Python 3.x, Streamlit, Pandas, OpenPyXL.
