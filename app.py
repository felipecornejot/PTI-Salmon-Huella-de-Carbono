import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="PTI | Hitos & Gantt – Sustrend", layout="wide", page_icon="📈")

REQUIRED_COLS = ["id","workstream","milestone","start","end","owner","status","gate","dependencies","evidence_link"]

def load_df(uploaded):
    if uploaded is None:
        return pd.read_csv("milestones.csv")
    name = uploaded.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded)
    if name.endswith((".xlsx",".xls")):
        return pd.read_excel(uploaded)
    raise ValueError("Formato no soportado. Usa CSV o Excel.")

def normalize(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}")
    out = df.copy()
    out["start"] = pd.to_datetime(out["start"]).dt.date
    out["end"] = pd.to_datetime(out["end"]).dt.date
    for c in ["status","gate","workstream","owner","dependencies","evidence_link"]:
        out[c] = out[c].fillna("")
    out["status"] = out["status"].replace({"": "Pendiente"})
    return out

def kpis(df):
    total = len(df)
    by = df["status"].value_counts()
    done = int(by.get("OK",0) + by.get("Completado",0))
    inprog = int(by.get("En curso",0))
    blocked = int(by.get("Bloqueado",0))
    pending = total - done - inprog - blocked
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Hitos", total)
    c2.metric("Completados", done)
    c3.metric("En curso", inprog)
    c4.metric("Bloqueados", blocked)
    c5.metric("Pendientes", pending)

def gantt(df, color_by):
    d = df.copy()
    d["start_dt"] = pd.to_datetime(d["start"])
    d["end_dt"] = pd.to_datetime(d["end"])
    fig = px.timeline(d, x_start="start_dt", x_end="end_dt", y="milestone", color=color_by,
                      hover_data=["id","gate","owner","status","dependencies"])
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=max(500, 24*len(d)+200), margin=dict(l=10,r=10,t=40,b=10))
    st.plotly_chart(fig, use_container_width=True)

def roadmap(df):
    gates = ["H0","H1","H2","H3"]
    cols = st.columns(4)
    for i,g in enumerate(gates):
        gdf = df[df["gate"]==g].sort_values(["start","end"])
        with cols[i]:
            st.markdown(f"### {g}")
            for _,r in gdf.iterrows():
                st.markdown(f"- **{r['milestone']}**  \n  _{r['status']}_ · {r['start']} → {r['end']}  \n  `{r['id']}` · {r['workstream']}")

st.sidebar.title("Datos & filtros")
uploaded = st.sidebar.file_uploader("Cargar CSV/Excel", type=["csv","xlsx","xls"])
color_by = st.sidebar.radio("Color por", ["status","gate","workstream"], index=0)

raw = load_df(uploaded)
df = normalize(raw)

all_gates = ["(todos)"] + sorted([g for g in df["gate"].unique() if str(g).strip()])
gate = st.sidebar.selectbox("Gate", all_gates, 0)
all_ws = ["(todos)"] + sorted([w for w in df["workstream"].unique() if str(w).strip()])
ws = st.sidebar.selectbox("Workstream", all_ws, 0)
all_status = ["(todos)"] + sorted([s for s in df["status"].unique() if str(s).strip()])
status = st.sidebar.selectbox("Estado", all_status, 0)

min_d, max_d = df["start"].min(), df["end"].max()
date_range = st.sidebar.date_input("Ventana de fechas", value=(min_d, max_d), min_value=min_d, max_value=max_d)

f = df.copy()
if gate != "(todos)": f = f[f["gate"]==gate]
if ws != "(todos)": f = f[f["workstream"]==ws]
if status != "(todos)": f = f[f["status"]==status]
if isinstance(date_range, tuple) and len(date_range)==2:
    d0,d1 = date_range
    f = f[(f["end"]>=d0) & (f["start"]<=d1)]

st.title("Estado de avance – Hitos, Gantt y remediación (PTI / Sustrend)")
st.caption("Carga tu CSV/Excel para actualizar. Edita en pantalla y descarga el CSV para versionar en GitHub.")
kpis(f)

t1,t2,t3 = st.tabs(["📈 Gantt", "🧭 Roadmap (H0–H3)", "🧾 Checklist / Data"])

with t1:
    st.subheader("Gantt dinámico")
    gantt(f.sort_values(["gate","start"]), color_by=color_by)

with t2:
    st.subheader("Roadmap por gates")
    roadmap(f)

with t3:
    st.subheader("Tabla editable")
    edited = st.data_editor(
        f,
        use_container_width=True,
        num_rows="dynamic",
        hide_index=True,
        column_config={
            "start": st.column_config.DateColumn("start"),
            "end": st.column_config.DateColumn("end"),
            "evidence_link": st.column_config.LinkColumn("evidence_link"),
        },
    )
    csv_bytes = edited.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar CSV", data=csv_bytes, file_name="milestones_export.csv", mime="text/csv")
