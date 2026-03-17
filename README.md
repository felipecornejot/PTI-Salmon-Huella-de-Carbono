# PTI – Visualizador de hitos (Gantt) | Streamlit (Sustrend)

Visualizador dinámico para seguimiento de **hitos H0–H3**, workstreams, estado, responsables y dependencias.

## Archivos
- `app.py`: aplicación Streamlit
- `milestones.csv`: fuente de datos (versionar en GitHub)
- `requirements.txt`: dependencias

## Datos (milestones.csv)
Columnas requeridas:
`id, workstream, milestone, start, end, owner, status, gate, dependencies, evidence_link`

## Ejecutar local
```bash
python -m venv .venv
source .venv/bin/activate  # mac/linux
pip install -r requirements.txt
streamlit run app.py
```

## Deploy en Streamlit Community Cloud
1. Subir repo a GitHub
2. Streamlit Cloud → New app → seleccionar repo y `app.py`
3. Listo
