# Sepse na UTI · Portal Web, Analisador CSV e Apresentação para Medicina

Projeto derivado de [PichuFV/sepse-na-uti](https://github.com/PichuFV/sepse-na-uti), estruturado para apresentação acadêmica e avaliação com pesquisadores da área médica (IFSP).

## Estrutura do repositório

- `web/`: portal institucional e analisador CSV agnóstico de dataset, com execução no navegador via Python/Pyodide (`pipeline.py`) e conexão opcional ao backend FastAPI. Publicado na Cloudflare em `https://sepse-na-uti.nathanguimaraes.com.br`.
- `apresentacao-medicina/`: apresentação em HTML interativo e PDF (`apresentacao-sepse-medicina.pdf`) voltada a profissionais da Medicina. Publicada no GitHub Pages em `https://nathanhgo.github.io/sepse-web/`.
- `backend/`: API opcional em FastAPI (`app.py`) com `xgboost` nativo, `requirements.txt` e `Dockerfile`.
- `datasets-teste/`: dois CSVs públicos prontos para teste (`physionet_2019_amostra.csv` e `uci_sepsis_survival.csv`).

## Rodar o backend nativo (opcional, com XGBoost)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```
