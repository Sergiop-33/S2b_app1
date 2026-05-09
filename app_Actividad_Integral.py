import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt

st.set_page_config(page_title="Dashboard BI Producción", layout="wide")

st.markdown("""
<style>
.main {background-color: #0B1120;}

h1, h2, h3, p, span, div {
    color: white;
}

div[data-testid="metric-container"] {
    background-color: #111827;
    border: 1px solid #374151;
    padding: 15px;
    border-radius: 15px;
    box-shadow: 0px 2px 8px rgba(0,0,0,0.25);
}

div[data-testid="metric-container"] label {
    color: #D1D5DB !important;
    font-weight: 600;
}

div[data-testid="metric-container"] div {
    color: white !important;
}

section[data-testid="stSidebar"] {
    background-color: #111827;
}
</style>
""", unsafe_allow_html=True)

st.title("Dashboard de Inteligencia de Negocios")
st.markdown("### Análisis de desempeño en líneas de producción industrial")
st.write("Esta aplicación permite analizar productividad, producción total y tasa de defectos por línea y turno.")

@st.cache_data
def cargar_datos():
    df = pd.read_csv("ejercicio_integrador_produccion.csv")
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df

df = cargar_datos()

columnas_requeridas = [
    "fecha", "linea", "turno", "unidades_producidas",
    "unidades_defectuosas", "tiempo_operacion_min"
]

if not all(col in df.columns for col in columnas_requeridas):
    st.error("El archivo no tiene todas las columnas requeridas.")
    st.stop()

df["tasa_defectos"] = (df["unidades_defectuosas"] / df["unidades_producidas"]) * 100
df["productividad_min"] = df["unidades_producidas"] / df["tiempo_operacion_min"]

st.sidebar.header("Filtros")

lineas = st.sidebar.multiselect(
    "Seleccione línea de producción",
    df["linea"].unique(),
    default=df["linea"].unique()
)

turnos = st.sidebar.multiselect(
    "Seleccione turno",
    df["turno"].unique(),
    default=df["turno"].unique()
)

filtro = df[
    (df["linea"].isin(lineas)) &
    (df["turno"].isin(turnos))
]

st.subheader("Indicadores principales")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Producción total", f"{filtro['unidades_producidas'].sum():,.0f}")
col2.metric("Defectos totales", f"{filtro['unidades_defectuosas'].sum():,.0f}")
col3.metric("Tasa de defectos", f"{filtro['tasa_defectos'].mean():.2f}%")
col4.metric("Productividad/min", f"{filtro['productividad_min'].mean():.2f}")

tab1, tab2, tab3 = st.tabs(["Producción", "Calidad", "Datos"])

with tab1:
    st.subheader("Evolución de unidades producidas")

    fig1 = px.line(
        filtro,
        x="fecha",
        y="unidades_producidas",
        color="linea",
        markers=True,
        title="Producción diaria por línea",
        color_discrete_sequence=[
            "#6B7280",
            "#9CA3AF",
            "#DC2626",
            "#4B5563"
        ]
    )

    fig1.update_layout(
        plot_bgcolor="#0B1120",
        paper_bgcolor="#0B1120",
        font=dict(color="white"),
        title_font=dict(size=24, color="white"),
        xaxis=dict(
            title="Fecha",
            showgrid=False,
            color="white"
        ),
        yaxis=dict(
            title="Unidades producidas",
            gridcolor="#374151",
            color="white"
        ),
        legend=dict(
            bgcolor="#0B1120",
            font=dict(color="white")
        )
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.write("La visualización permite identificar qué líneas mantienen mayor producción a lo largo del tiempo.")

with tab2:
    st.subheader("Comparación de tasa de defectos")

    defectos_linea = filtro.groupby("linea")["tasa_defectos"].mean().reset_index()

    colores_barras = [
        "#6B7280",
        "#9CA3AF",
        "#DC2626",
        "#4B5563"
    ]

    fig2 = px.bar(
        defectos_linea,
        x="linea",
        y="tasa_defectos",
        title="Tasa promedio de defectos por línea",
        text_auto=".2f"
    )

    fig2.update_traces(
        marker_color=colores_barras[:len(defectos_linea)],
        textfont_color="white"
    )

    fig2.update_layout(
        plot_bgcolor="#0B1120",
        paper_bgcolor="#0B1120",
        font=dict(color="white"),
        title_font=dict(size=22, color="white"),
        xaxis=dict(
            title="Línea",
            showgrid=False,
            color="white"
        ),
        yaxis=dict(
            title="Tasa de defectos (%)",
            gridcolor="#374151",
            color="white"
        )
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Productividad promedio por línea")

    productividad = filtro.groupby("linea")["productividad_min"].mean().reset_index()

    fig3, ax = plt.subplots(figsize=(8, 5))

    fig3.patch.set_facecolor("#0B1120")
    ax.set_facecolor("#0B1120")

    ax.bar(
        productividad["linea"],
        productividad["productividad_min"],
        color=colores_barras[:len(productividad)]
    )

    ax.set_title("Productividad promedio por minuto", color="white")
    ax.set_xlabel("Línea de producción", color="white")
    ax.set_ylabel("Unidades por minuto", color="white")

    ax.tick_params(colors="white")

    for spine in ax.spines.values():
        spine.set_color("#374151")

    ax.grid(axis="y", color="#374151", alpha=0.4)

    st.pyplot(fig3)

    st.write(
        "Una línea con alta productividad y baja tasa de defectos representa un mejor desempeño operativo. "
        "Si una línea produce mucho pero tiene muchos defectos, se recomienda revisar procesos, maquinaria o capacitación."
    )

with tab3:
    st.subheader("Tabla de datos filtrados")
    st.dataframe(filtro, use_container_width=True)

st.markdown("---")
st.subheader("Lectura analítica general")

st.write(
    "El dashboard permite analizar el desempeño de las líneas de producción desde una perspectiva de inteligencia de negocios. "
    "A partir de los indicadores, la empresa puede identificar líneas más eficientes, turnos con mejor rendimiento y posibles problemas de calidad. "
    "Esta información ayuda a tomar decisiones sobre mejora de procesos, control de defectos y distribución de recursos."
)
