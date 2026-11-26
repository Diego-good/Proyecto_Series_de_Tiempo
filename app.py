from pathlib import Path
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================================
# CONFIGURACIÓN GENERAL
# ============================================================================
st.set_page_config(
    page_title="Clima Bolivia | Series de Tiempo",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
ARCHIVO_HISTORICO = BASE_DIR / "datos_historicos.csv"
ARCHIVO_PRONOSTICO = BASE_DIR / "pronosticos_futuros.csv"
ARCHIVO_METRICAS = BASE_DIR / "metricas_modelos.csv"
ARCHIVO_BITACORA = BASE_DIR / "bitacora.md"

# Paleta visual
COLOR_FONDO = "#08111F"
COLOR_PANEL = "#111E31"
COLOR_PANEL_2 = "#15243A"
COLOR_TEXTO = "#EAF2FF"
COLOR_SUAVE = "#9CB0C9"
COLOR_CYAN = "#35D3E2"
COLOR_AZUL = "#4D8DFF"
COLOR_NARANJA = "#FFB454"
COLOR_ROJO = "#FF7185"
COLOR_VERDE = "#51D6A2"

# ============================================================================
# ESTILOS
# ============================================================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {{
        --bg: {COLOR_FONDO};
        --panel: {COLOR_PANEL};
        --panel-2: {COLOR_PANEL_2};
        --text: {COLOR_TEXTO};
        --muted: {COLOR_SUAVE};
        --cyan: {COLOR_CYAN};
        --blue: {COLOR_AZUL};
    }}

    html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
    .stApp {{
        background:
            radial-gradient(circle at 12% 0%, rgba(53,211,226,.10), transparent 28%),
            radial-gradient(circle at 88% 8%, rgba(77,141,255,.10), transparent 26%),
            var(--bg);
        color: var(--text);
    }}
    .block-container {{ max-width: 1540px; padding-top: 1.5rem; padding-bottom: 3rem; }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0D1A2B 0%, #0A1423 100%);
        border-right: 1px solid rgba(156,176,201,.13);
    }}
    [data-testid="stSidebar"] * {{ color: var(--text); }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {{
        background: rgba(255,255,255,.025);
        border: 1px solid rgba(156,176,201,.10);
        padding: .58rem .75rem;
        border-radius: 10px;
        margin-bottom: .25rem;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
        border-color: rgba(53,211,226,.55);
        background: rgba(53,211,226,.07);
    }}
    h1, h2, h3 {{ font-family: 'Manrope', sans-serif !important; color: var(--text) !important; }}
    h1 {{ letter-spacing: -.04em; }}
    h2 {{ letter-spacing: -.025em; }}
    p, li, label, .stMarkdown {{ color: var(--text); }}
    [data-testid="stCaptionContainer"] {{ color: var(--muted); }}
    [data-testid="stMetric"] {{
        background: linear-gradient(145deg, rgba(21,36,58,.98), rgba(14,29,48,.96));
        border: 1px solid rgba(156,176,201,.15);
        border-radius: 16px;
        padding: 16px 18px;
        box-shadow: 0 12px 30px rgba(0,0,0,.16);
    }}
    [data-testid="stMetricLabel"] p {{ color: var(--muted) !important; font-size: .80rem; }}
    [data-testid="stMetricValue"] {{ color: var(--text) !important; font-family: 'Manrope', sans-serif; }}
    [data-testid="stMetricDelta"] {{ font-size: .78rem; }}
    div[data-testid="stDataFrame"], div[data-testid="stTable"] {{
        border: 1px solid rgba(156,176,201,.14);
        border-radius: 12px;
        overflow: hidden;
    }}
    div[data-testid="stPlotlyChart"] {{
        background: rgba(17,30,49,.68);
        border: 1px solid rgba(156,176,201,.12);
        border-radius: 16px;
        padding: .25rem;
    }}
    div[data-testid="stAlert"] {{ border-radius: 12px; }}
    .hero {{
        position: relative;
        overflow: hidden;
        padding: 2.0rem 2.2rem;
        border-radius: 22px;
        margin-bottom: 1.35rem;
        background: linear-gradient(112deg, rgba(21,48,75,.98) 0%, rgba(14,33,56,.96) 57%, rgba(15,57,71,.94) 100%);
        border: 1px solid rgba(89,205,223,.28);
        box-shadow: 0 20px 55px rgba(0,0,0,.22);
    }}
    .hero:after {{
        content: '◌'; position: absolute; right: 3%; top: -105px;
        font-size: 330px; line-height: 1; color: rgba(53,211,226,.055);
    }}
    .eyebrow {{
        color: {COLOR_CYAN}; text-transform: uppercase; letter-spacing: .17em;
        font-weight: 700; font-size: .72rem; margin-bottom: .65rem;
    }}
    .hero-title {{
        color: #F3F8FF; font-family: 'Manrope', sans-serif; font-size: clamp(1.8rem, 3vw, 2.8rem);
        line-height: 1.12; font-weight: 800; letter-spacing: -.045em; margin: 0 0 .65rem 0;
    }}
    .hero-copy {{ color: #C1D2E7; font-size: 1rem; max-width: 920px; line-height: 1.65; margin: 0; }}
    .hero-tags {{ display: flex; gap: .55rem; flex-wrap: wrap; margin-top: 1.15rem; }}
    .hero-tag {{
        display: inline-block; border: 1px solid rgba(191,221,239,.22); color: #D9ECF8;
        border-radius: 30px; padding: .33rem .72rem; font-size: .74rem; background: rgba(5,16,29,.24);
    }}
    .section-kicker {{ color: {COLOR_CYAN}; font-size: .72rem; font-weight: 700; letter-spacing: .15em; text-transform: uppercase; margin-bottom: .25rem; }}
    .section-title {{ font-family: 'Manrope', sans-serif; font-size: 1.45rem; font-weight: 800; letter-spacing: -.035em; margin: 0 0 .3rem 0; color: #F2F7FF; }}
    .section-subtitle {{ color: {COLOR_SUAVE}; font-size: .91rem; margin: 0 0 1rem 0; line-height: 1.55; }}
    .info-card {{
        background: linear-gradient(145deg, rgba(21,36,58,.96), rgba(13,27,45,.96));
        border: 1px solid rgba(156,176,201,.14); border-radius: 15px; padding: 1rem 1.15rem;
        height: 100%; box-shadow: 0 10px 25px rgba(0,0,0,.12);
    }}
    .info-card .card-label {{ color: {COLOR_SUAVE}; font-size: .74rem; text-transform: uppercase; letter-spacing: .10em; font-weight: 700; }}
    .info-card .card-value {{ color: #F4F8FF; font-family: 'Manrope', sans-serif; font-size: 1.65rem; font-weight: 800; margin: .3rem 0; }}
    .info-card .card-note {{ color: #AFC1D7; font-size: .82rem; line-height: 1.45; }}
    .callout {{
        border-left: 3px solid {COLOR_CYAN}; padding: .8rem 1rem; border-radius: 0 12px 12px 0;
        background: rgba(53,211,226,.07); color: #D8E9F7; line-height: 1.6; margin: .65rem 0;
    }}
    .callout strong {{ color: #FFFFFF; }}
    .muted-box {{ background: rgba(156,176,201,.06); border: 1px solid rgba(156,176,201,.12); border-radius: 13px; padding: .9rem 1rem; }}
    .status-pill {{ display: inline-block; padding: .28rem .65rem; border-radius: 30px; background: rgba(81,214,162,.12); color: #7AE6BB; border: 1px solid rgba(81,214,162,.3); font-size: .75rem; font-weight: 700; }}
    .footer {{ border-top: 1px solid rgba(156,176,201,.14); margin-top: 2.5rem; padding-top: 1rem; color: {COLOR_SUAVE}; font-size: .78rem; line-height: 1.6; }}
    .small-note {{ font-size: .79rem; color: {COLOR_SUAVE}; line-height: 1.55; }}
    hr {{ border-color: rgba(156,176,201,.14) !important; }}
    button[kind="secondary"] {{ border-radius: 10px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================================
# CARGA Y VALIDACIÓN DE DATOS
# ============================================================================
@st.cache_data(show_spinner=False)
def cargar_datos(ruta_base: str):
    base = Path(ruta_base)
    historico = pd.read_csv(base / "datos_historicos.csv")
    pronostico = pd.read_csv(base / "pronosticos_futuros.csv")
    metricas = pd.read_csv(base / "metricas_modelos.csv")

    columnas_historico = {
        "fecha", "temp_media_mensual", "temp_max_mensual",
        "temp_min_mensual", "precip_total_mensual"
    }
    columnas_pronostico = {"fecha", "prediccion", "limite_inferior", "limite_superior"}
    columnas_metricas = {"Modelo", "RMSE", "MAE"}

    if not columnas_historico.issubset(historico.columns):
        faltan = sorted(columnas_historico - set(historico.columns))
        raise ValueError(f"Faltan columnas en datos_historicos.csv: {', '.join(faltan)}")
    if not columnas_pronostico.issubset(pronostico.columns):
        faltan = sorted(columnas_pronostico - set(pronostico.columns))
        raise ValueError(f"Faltan columnas en pronosticos_futuros.csv: {', '.join(faltan)}")
    if not columnas_metricas.issubset(metricas.columns):
        faltan = sorted(columnas_metricas - set(metricas.columns))
        raise ValueError(f"Faltan columnas en metricas_modelos.csv: {', '.join(faltan)}")

    historico["fecha"] = pd.to_datetime(historico["fecha"], errors="coerce")
    pronostico["fecha"] = pd.to_datetime(pronostico["fecha"], errors="coerce")
    for columna in ["temp_media_mensual", "temp_max_mensual", "temp_min_mensual", "precip_total_mensual"]:
        historico[columna] = pd.to_numeric(historico[columna], errors="coerce")
    for columna in ["prediccion", "limite_inferior", "limite_superior"]:
        pronostico[columna] = pd.to_numeric(pronostico[columna], errors="coerce")
    for columna in ["RMSE", "MAE"]:
        metricas[columna] = pd.to_numeric(metricas[columna], errors="coerce")

    historico = historico.dropna(subset=["fecha", "temp_media_mensual"]).sort_values("fecha").reset_index(drop=True)
    pronostico = pronostico.dropna(subset=["fecha", "prediccion"]).sort_values("fecha").reset_index(drop=True)
    metricas = metricas.dropna(subset=["Modelo", "RMSE", "MAE"]).reset_index(drop=True)

    if historico.empty or pronostico.empty or metricas.empty:
        raise ValueError("Uno de los archivos CSV no contiene registros válidos.")

    return historico, pronostico, metricas


try:
    historico, pronostico, metricas = cargar_datos(str(BASE_DIR))
except Exception as error:
    st.error("No se pudieron cargar los archivos del proyecto.")
    st.exception(error)
    st.info("Verifica que los tres archivos CSV estén en la misma carpeta que app.py.")
    st.stop()

# Datos derivados del proyecto
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
NOMBRES_MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
historico["anio"] = historico["fecha"].dt.year
historico["mes_num"] = historico["fecha"].dt.month
historico["mes"] = historico["mes_num"].map(lambda x: MESES[x - 1])
historico["promedio_movil_12"] = historico["temp_media_mensual"].rolling(12, min_periods=6).mean()
pronostico["amplitud_intervalo"] = pronostico["limite_superior"] - pronostico["limite_inferior"]

fecha_inicio = historico["fecha"].min()
fecha_fin = historico["fecha"].max()
def fecha_es(fecha, incluir_preposicion=True):
    fecha = pd.Timestamp(fecha)
    mes = NOMBRES_MESES[fecha.month - 1]
    return f"{mes} de {fecha:%Y}" if incluir_preposicion else f"{mes} {fecha:%Y}"


periodo_texto = f"{fecha_es(fecha_inicio, False)} – {fecha_es(fecha_fin, False)}"
media_global = historico["temp_media_mensual"].mean()
minimo_fila = historico.loc[historico["temp_media_mensual"].idxmin()]
maximo_fila = historico.loc[historico["temp_media_mensual"].idxmax()]
media_mensual = historico.groupby("mes_num")["temp_media_mensual"].mean()
mes_mas_fresco = int(media_mensual.idxmin())
mes_mas_calido = int(media_mensual.idxmax())
mejor_modelo = metricas.loc[metricas["RMSE"].idxmin(), "Modelo"]
mejor_rmse = float(metricas["RMSE"].min())
mejor_mae = float(metricas.loc[metricas["RMSE"].idxmin(), "MAE"])
metricas_ordenadas = metricas.sort_values("RMSE").reset_index(drop=True)
segundo_rmse = float(metricas_ordenadas.iloc[1]["RMSE"]) if len(metricas_ordenadas) > 1 else np.nan
mejora_vs_segundo = ((segundo_rmse - mejor_rmse) / segundo_rmse * 100) if pd.notna(segundo_rmse) and segundo_rmse else np.nan

# ============================================================================
# FUNCIONES AUXILIARES DE PRESENTACIÓN
# ============================================================================
def encabezado_seccion(etiqueta: str, titulo: str, subtitulo: str):
    st.markdown(
        f"<div class='section-kicker'>{etiqueta}</div>"
        f"<div class='section-title'>{titulo}</div>"
        f"<div class='section-subtitle'>{subtitulo}</div>",
        unsafe_allow_html=True,
    )


def tarjeta_html(etiqueta: str, valor: str, nota: str, acento: str = COLOR_CYAN):
    return f"""
    <div class="info-card" style="border-top: 3px solid {acento};">
        <div class="card-label">{etiqueta}</div>
        <div class="card-value">{valor}</div>
        <div class="card-note">{nota}</div>
    </div>
    """


def aplicar_estilo_figura(figura, altura=430, leyenda=True):
    figura.update_layout(
        template="plotly_dark",
        height=altura,
        margin=dict(l=18, r=18, t=55, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(9,19,33,.35)",
        font=dict(family="DM Sans, sans-serif", color=COLOR_TEXTO, size=12),
        title=dict(font=dict(family="Manrope, sans-serif", size=17, color=COLOR_TEXTO), x=0.02),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            bgcolor="rgba(0,0,0,0)",
        ) if leyenda else dict(visible=False),
        hoverlabel=dict(bgcolor="#13243A", font_color="#FFFFFF", bordercolor="#35D3E2"),
    )
    figura.update_xaxes(showgrid=True, gridcolor="rgba(156,176,201,.12)", zeroline=False)
    figura.update_yaxes(showgrid=True, gridcolor="rgba(156,176,201,.12)", zeroline=False)
    return figura


def mostrar_imagen(nombre: str, caption: str, ancho="stretch"):
    ruta = BASE_DIR / nombre
    if ruta.exists():
        st.image(str(ruta), caption=caption, use_container_width=True)
    else:
        st.info(f"No se encontró la imagen opcional: {nombre}")


def mostrar_pie():
    st.markdown(
        """
        <div class="footer">
            <strong>MONITOR CLIMÁTICO · PROYECTO DE MINERÍA DE DATOS</strong><br>
            Aplicación desarrollada con Streamlit y Plotly. Los gráficos interactivos se generan
            a partir de los archivos CSV del proyecto. Fuente documentada: Open-Meteo (ERA5).<br>
            <span class="small-note">Los pronósticos son estimaciones estadísticas y no constituyen una garantía de condiciones meteorológicas futuras.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================================
# BARRA LATERAL Y NAVEGACIÓN
# ============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="padding:.4rem 0 1.1rem 0;">
            <div style="font-size:2rem;">🌡️</div>
            <div style="font-family:Manrope,sans-serif;font-weight:800;font-size:1.06rem;letter-spacing:-.03em;">CLIMA BOLIVIA</div>
            <div style="color:#8FA8C5;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;">Time Series Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**NAVEGACIÓN**")
    pagina = st.radio(
        "Ir a sección",
        [
            "🏠 Resumen ejecutivo",
            "📈 Serie histórica",
            "🔎 Análisis exploratorio",
            "🤖 Modelos y evaluación",
            "🔮 Pronóstico futuro",
            "🗂️ Datos y bitácora",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("**FILTRO TEMPORAL**")
    st.caption("Este filtro afecta las vistas de serie histórica y análisis exploratorio.")
    rango_seleccionado = st.date_input(
        "Periodo a visualizar",
        value=(fecha_inicio.date(), fecha_fin.date()),
        min_value=fecha_inicio.date(),
        max_value=fecha_fin.date(),
        format="DD/MM/YYYY",
    )
    if isinstance(rango_seleccionado, (tuple, list)) and len(rango_seleccionado) == 2:
        fecha_desde, fecha_hasta = rango_seleccionado
    elif isinstance(rango_seleccionado, (tuple, list)) and len(rango_seleccionado) == 1:
        fecha_desde = fecha_hasta = rango_seleccionado[0]
    else:
        fecha_desde = fecha_hasta = rango_seleccionado

    df_filtrado = historico[
        (historico["fecha"] >= pd.Timestamp(fecha_desde))
        & (historico["fecha"] <= pd.Timestamp(fecha_hasta) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))
    ].copy()
    if df_filtrado.empty:
        df_filtrado = historico.copy()

    st.markdown("---")
    st.markdown("**FICHA DEL ESTUDIO**")
    st.markdown(
        f"<div class='small-note'>Frecuencia: <b>Mensual</b><br>"
        f"Registros: <b>{len(historico):,}</b><br>"
        f"Cobertura: <b>{fecha_inicio:%Y}–{fecha_fin:%Y}</b><br>"
        f"Pronóstico: <b>{len(pronostico)} meses</b></div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("<span class='status-pill'>● Archivos cargados</span>", unsafe_allow_html=True)
    st.caption("Datos leídos desde los CSV de la carpeta del proyecto.")

# ============================================================================
# CABECERA PRINCIPAL
# ============================================================================
st.markdown(
    f"""
    <section class="hero">
        <div class="eyebrow">Minería de Datos · Analítica climática</div>
        <div class="hero-title">Monitor Climático de Bolivia</div>
        <p class="hero-copy">
            Exploración, evaluación de modelos y pronóstico de la temperatura media mensual.
            Una vista integrada del comportamiento histórico de la serie y de las estimaciones
            para los próximos doce meses.
        </p>
        <div class="hero-tags">
            <span class="hero-tag">📅 {periodo_texto}</span>
            <span class="hero-tag">📊 Frecuencia mensual</span>
            <span class="hero-tag">🧠 Holt-Winters · ARIMA · Prophet</span>
            <span class="hero-tag">🔭 Horizonte: 12 meses</span>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

# ============================================================================
# PÁGINA 1: RESUMEN EJECUTIVO
# ============================================================================
if pagina == "🏠 Resumen ejecutivo":
    encabezado_seccion(
        "01 / VISIÓN GENERAL",
        "Resumen ejecutivo",
        "Los principales resultados del estudio, desde la cobertura histórica hasta la selección del modelo predictivo.",
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Observaciones históricas", f"{len(historico):,}", "Datos mensuales")
    with k2:
        st.metric("Temperatura media de la serie", f"{media_global:.2f} °C", "Promedio del periodo completo")
    with k3:
        st.metric("Modelo con menor RMSE", str(mejor_modelo), f"RMSE: {mejor_rmse:.3f} °C")
    with k4:
        st.metric("Horizonte de pronóstico", f"{len(pronostico)} meses", f"Hasta {pronostico['fecha'].max():%b %Y}")

    st.markdown("### Lectura general de los resultados")
    texto_resumen = (
        f"El conjunto contiene <strong>{len(historico)} observaciones mensuales</strong>, desde <strong>{fecha_es(fecha_inicio)}</strong> "
        f"hasta <strong>{fecha_es(fecha_fin)}</strong>. La temperatura media de toda la serie es de <strong>{media_global:.2f} °C</strong>. "
        f"El menor promedio mensual registrado es <strong>{minimo_fila['temp_media_mensual']:.2f} °C</strong> "
        f"({fecha_es(minimo_fila['fecha'])}), mientras que el mayor alcanza <strong>{maximo_fila['temp_media_mensual']:.2f} °C</strong> "
        f"({fecha_es(maximo_fila['fecha'])})."
    )
    st.markdown(f"<div class='callout'>{texto_resumen}</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.markdown("#### Comportamiento de la temperatura")
        vista_resumen = historico.copy()
        fig_resumen = go.Figure()
        fig_resumen.add_trace(go.Scatter(
            x=vista_resumen["fecha"], y=vista_resumen["temp_media_mensual"],
            mode="lines", name="Temperatura media", line=dict(color=COLOR_CYAN, width=2),
            hovertemplate="%{x|%b %Y}<br>Media: %{y:.2f} °C<extra></extra>",
        ))
        fig_resumen.add_trace(go.Scatter(
            x=vista_resumen["fecha"], y=vista_resumen["promedio_movil_12"],
            mode="lines", name="Media móvil (12 meses)", line=dict(color=COLOR_NARANJA, width=2.5),
            hovertemplate="%{x|%b %Y}<br>Media móvil: %{y:.2f} °C<extra></extra>",
        ))
        fig_resumen.update_layout(title="Temperatura media mensual y suavizado anual", xaxis_title="Fecha", yaxis_title="Temperatura (°C)")
        aplicar_estilo_figura(fig_resumen, 410)
        st.plotly_chart(fig_resumen, use_container_width=True)
    with c2:
        st.markdown("#### Hallazgos destacados")
        st.markdown(
            tarjeta_html(
                "Mes promedio más fresco",
                NOMBRES_MESES[mes_mas_fresco - 1],
                f"Media histórica del mes: {media_mensual.loc[mes_mas_fresco]:.2f} °C.",
                COLOR_AZUL,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            tarjeta_html(
                "Mes promedio más cálido",
                NOMBRES_MESES[mes_mas_calido - 1],
                f"Media histórica del mes: {media_mensual.loc[mes_mas_calido]:.2f} °C.",
                COLOR_NARANJA,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            tarjeta_html(
                "Error RMSE del mejor modelo",
                f"{mejor_rmse:.3f} °C",
                f"ARIMA queda por debajo del segundo mejor resultado en {mejora_vs_segundo:.1f}% de RMSE." if pd.notna(mejora_vs_segundo) else "Menor error entre los modelos evaluados.",
                COLOR_VERDE,
            ),
            unsafe_allow_html=True,
        )

    st.markdown("### ¿Qué se hizo en el proyecto?")
    etapas = st.columns(4)
    resumen_etapas = [
        ("01", "Preparación", "Limpieza de los registros y agregación de información diaria a frecuencia mensual.", COLOR_CYAN),
        ("02", "Exploración", "Análisis de la serie, estacionalidad y relación entre variables climáticas.", COLOR_AZUL),
        ("03", "Modelado", "Entrenamiento y comparación de Holt-Winters, ARIMA y Prophet.", COLOR_NARANJA),
        ("04", "Pronóstico", "Selección de ARIMA y estimación de los siguientes doce meses.", COLOR_VERDE),
    ]
    for col, (numero, titulo, descripcion, color) in zip(etapas, resumen_etapas):
        with col:
            st.markdown(
                f"<div class='info-card' style='border-top:3px solid {color};'>"
                f"<div class='card-label'>FASE {numero}</div><div style='font-weight:800;font-size:1.05rem;margin:.45rem 0;color:#F4F8FF;'>{titulo}</div>"
                f"<div class='card-note'>{descripcion}</div></div>",
                unsafe_allow_html=True,
            )

    st.markdown("### Alcance e interpretación")
    st.markdown(
        "El proyecto estudia la **temperatura media mensual** como variable principal. La precipitación y "
        "las temperaturas máximas y mínimas mensuales se utilizan para complementar la exploración. "
        "La comparación de modelos se realizó con un conjunto de prueba separado temporalmente, "
        "y el pronóstico final se generó reentrenando ARIMA con la serie histórica completa."
    )
    st.info(
        "Nota de interpretación geográfica: los CSV entregados no contienen una columna de localidad ni coordenadas. "
        "Por ello, el dashboard conserva el nombre del proyecto, pero no presenta los resultados como un promedio "
        "nacional de todo el territorio boliviano. Conviene añadir la ubicación exacta consultada en Open-Meteo al informe."
    )

# ============================================================================
# PÁGINA 2: SERIE HISTÓRICA
# ============================================================================
elif pagina == "📈 Serie histórica":
    encabezado_seccion(
        "02 / EVOLUCIÓN TEMPORAL",
        "Serie histórica de temperatura",
        "Explora la evolución mensual, compara las medias de máximas y mínimas y observa cómo cambia el comportamiento al filtrar fechas.",
    )
    st.caption(f"Periodo seleccionado: {pd.Timestamp(fecha_desde):%d/%m/%Y} a {pd.Timestamp(fecha_hasta):%d/%m/%Y} · {len(df_filtrado)} registros")

    media_filtrada = df_filtrado["temp_media_mensual"].mean()
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Temperatura media", f"{media_filtrada:.2f} °C")
    k2.metric("Media máxima mensual", f"{df_filtrado['temp_max_mensual'].mean():.2f} °C")
    k3.metric("Media mínima mensual", f"{df_filtrado['temp_min_mensual'].mean():.2f} °C")
    k4.metric("Precipitación media", f"{df_filtrado['precip_total_mensual'].mean():.1f} mm/mes")

    fig_historico = go.Figure()
    fig_historico.add_trace(go.Scatter(
        x=df_filtrado["fecha"], y=df_filtrado["temp_min_mensual"],
        mode="lines", line=dict(width=0), name="Media de mínimas", hoverinfo="skip",
    ))
    fig_historico.add_trace(go.Scatter(
        x=df_filtrado["fecha"], y=df_filtrado["temp_max_mensual"],
        mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(77,141,255,.12)",
        name="Rango entre medias de mínimas y máximas",
        hovertemplate="%{x|%b %Y}<br>Media de máximas: %{y:.2f} °C<extra></extra>",
    ))
    fig_historico.add_trace(go.Scatter(
        x=df_filtrado["fecha"], y=df_filtrado["temp_media_mensual"],
        mode="lines", name="Temperatura media", line=dict(color=COLOR_CYAN, width=2.4),
        hovertemplate="%{x|%b %Y}<br>Media: %{y:.2f} °C<extra></extra>",
    ))
    fig_historico.add_trace(go.Scatter(
        x=df_filtrado["fecha"], y=df_filtrado["promedio_movil_12"],
        mode="lines", name="Media móvil de 12 meses", line=dict(color=COLOR_NARANJA, width=2.2, dash="dash"),
        hovertemplate="%{x|%b %Y}<br>Media móvil: %{y:.2f} °C<extra></extra>",
    ))
    fig_historico.update_layout(title="Temperatura mensual: media, máximas, mínimas y media móvil", xaxis_title="Fecha", yaxis_title="Temperatura (°C)", hovermode="x unified")
    aplicar_estilo_figura(fig_historico, 500)
    st.plotly_chart(fig_historico, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        anual = df_filtrado.groupby("anio", as_index=False).agg(temperatura_media=("temp_media_mensual", "mean"))
        fig_anual = px.line(anual, x="anio", y="temperatura_media", markers=True, title="Temperatura media por año")
        fig_anual.update_traces(line=dict(color=COLOR_AZUL, width=2.5), marker=dict(size=7))
        fig_anual.update_layout(xaxis_title="Año", yaxis_title="Temperatura media (°C)")
        aplicar_estilo_figura(fig_anual, 350, leyenda=False)
        st.plotly_chart(fig_anual, use_container_width=True)
    with c2:
        fig_precip = px.bar(
            df_filtrado, x="fecha", y="precip_total_mensual",
            title="Precipitación total mensual", labels={"fecha": "Fecha", "precip_total_mensual": "Precipitación (mm)"},
        )
        fig_precip.update_traces(marker_color=COLOR_AZUL, opacity=.78)
        aplicar_estilo_figura(fig_precip, 350, leyenda=False)
        st.plotly_chart(fig_precip, use_container_width=True)

    with st.expander("Ver tabla de registros del periodo seleccionado"):
        tabla_historico = df_filtrado[["fecha", "temp_media_mensual", "temp_max_mensual", "temp_min_mensual", "precip_total_mensual"]].copy()
        tabla_historico["fecha"] = tabla_historico["fecha"].dt.strftime("%Y-%m")
        st.dataframe(
            tabla_historico.rename(columns={
                "fecha": "Fecha", "temp_media_mensual": "Temp. media (°C)",
                "temp_max_mensual": "Media máximas (°C)", "temp_min_mensual": "Media mínimas (°C)",
                "precip_total_mensual": "Precipitación (mm)",
            }),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown(
        "<div class='callout'><strong>Cómo leer el gráfico:</strong> la línea celeste representa la temperatura media mensual. "
        "La línea discontinua naranja suaviza las variaciones mediante una media móvil de doce observaciones. "
        "La banda azul representa el espacio entre las medias mensuales de temperatura máxima y mínima; no es un intervalo de confianza.</div>",
        unsafe_allow_html=True,
    )

# ============================================================================
# PÁGINA 3: ANÁLISIS EXPLORATORIO
# ============================================================================
elif pagina == "🔎 Análisis exploratorio":
    encabezado_seccion(
        "03 / EXPLORACIÓN DE DATOS",
        "Análisis exploratorio",
        "Identifica patrones estacionales, dispersión, asociaciones entre variables y diferencias entre meses.",
    )
    eda = df_filtrado.copy()
    if len(eda) < 3:
        st.warning("Selecciona un periodo con al menos tres observaciones para realizar el análisis exploratorio.")
    else:
        mensual = eda.groupby("mes_num", as_index=False).agg(
            temperatura_media=("temp_media_mensual", "mean"),
            temperatura_std=("temp_media_mensual", "std"),
        )
        mensual["mes"] = mensual["mes_num"].map(lambda x: MESES[x - 1])
        fig_estacional = go.Figure()
        fig_estacional.add_trace(go.Bar(
            x=mensual["mes"], y=mensual["temperatura_media"],
            marker=dict(color=mensual["temperatura_media"], colorscale=[[0, "#3978D4"], [1, "#FFB454"]], showscale=False),
            text=mensual["temperatura_media"].map(lambda x: f"{x:.1f}°"), textposition="outside",
            hovertemplate="%{x}<br>Media: %{y:.2f} °C<extra></extra>",
        ))
        fig_estacional.update_layout(title="Temperatura media por mes del calendario", xaxis_title="Mes", yaxis_title="Temperatura media (°C)")
        aplicar_estilo_figura(fig_estacional, 390, leyenda=False)
        st.plotly_chart(fig_estacional, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            temp_box = eda.copy()
            temp_box["mes"] = temp_box["mes_num"].map(lambda x: MESES[x - 1])
            fig_box = px.box(
                temp_box, x="mes", y="temp_media_mensual", points="outliers",
                category_orders={"mes": MESES}, title="Distribución de temperatura por mes",
                labels={"mes": "Mes", "temp_media_mensual": "Temperatura media (°C)"},
            )
            fig_box.update_traces(marker_color=COLOR_CYAN, line_color=COLOR_AZUL, fillcolor="rgba(53,211,226,.20)")
            aplicar_estilo_figura(fig_box, 390, leyenda=False)
            st.plotly_chart(fig_box, use_container_width=True)
        with c2:
            fig_disp = px.scatter(
                eda, x="precip_total_mensual", y="temp_media_mensual",
                color="temp_max_mensual",
                hover_data={"fecha": True, "temp_max_mensual": ":.2f", "temp_min_mensual": ":.2f"},
                color_continuous_scale="Turbo", title="Precipitación y temperatura media",
                labels={"precip_total_mensual": "Precipitación mensual (mm)", "temp_media_mensual": "Temperatura media (°C)", "temp_max_mensual": "Media máximas (°C)"},
            )
            aplicar_estilo_figura(fig_disp, 390, leyenda=False)
            st.plotly_chart(fig_disp, use_container_width=True)

        st.markdown("### Matriz de correlación")
        columnas_corr = ["temp_media_mensual", "temp_max_mensual", "temp_min_mensual", "precip_total_mensual"]
        nombres_corr = ["Temp. media", "Media máximas", "Media mínimas", "Precipitación"]
        corr = eda[columnas_corr].corr()
        fig_corr = go.Figure(data=go.Heatmap(
            z=corr.values, x=nombres_corr, y=nombres_corr,
            zmin=-1, zmax=1, colorscale=[[0, "#3978D4"], [.5, "#172B43"], [1, "#F0A85C"]],
            text=np.round(corr.values, 2), texttemplate="%{text:.2f}",
            colorbar=dict(title="Correlación"), hovertemplate="%{y} vs %{x}<br>r = %{z:.3f}<extra></extra>",
        ))
        fig_corr.update_layout(title="Correlación de Pearson entre variables", height=430)
        aplicar_estilo_figura(fig_corr, 430, leyenda=False)
        st.plotly_chart(fig_corr, use_container_width=True)

        correlacion_precip = corr.loc["temp_media_mensual", "precip_total_mensual"]
        media_meses_local = eda.groupby("mes_num")["temp_media_mensual"].mean()
        mes_frio_local = int(media_meses_local.idxmin())
        mes_calido_local = int(media_meses_local.idxmax())
        rango_estacional_local = float(media_meses_local.max() - media_meses_local.min())
        st.markdown("### Interpretación de los hallazgos")
        st.markdown(
            f"- **Estacionalidad:** dentro del periodo seleccionado, {NOMBRES_MESES[mes_frio_local - 1]} presenta la menor media mensual "
            f"({media_meses_local.min():.2f} °C) y {NOMBRES_MESES[mes_calido_local - 1]} la mayor ({media_meses_local.max():.2f} °C). "
            f"La diferencia entre ambas medias es de **{rango_estacional_local:.2f} °C**.\n"
            f"- **Precipitación y temperatura:** el coeficiente de correlación de Pearson es **r = {correlacion_precip:.2f}** "
            "para el periodo seleccionado. Describe una asociación lineal; por sí solo no demuestra causalidad.\n"
            "- **Dispersión mensual:** el diagrama de cajas permite comparar medianas, amplitud y posibles valores atípicos "
            "de cada mes a lo largo de los años."
        )
        st.caption("La correlación y los promedios se recalculan al cambiar el filtro temporal de la barra lateral.")

        with st.expander("Consultar gráficos originales generados durante el análisis en R"):
            a, b = st.columns(2)
            with a:
                mostrar_imagen("grafico_estacionalidad.png", "Gráfico de estacionalidad del proyecto")
            with b:
                mostrar_imagen("grafico_dispersion_precipitacion.png", "Dispersión entre precipitación y temperatura")
            mostrar_imagen("grafico_matriz_correlacion.png", "Matriz de correlación original")

# ============================================================================
# PÁGINA 4: MODELOS Y EVALUACIÓN
# ============================================================================
elif pagina == "🤖 Modelos y evaluación":
    encabezado_seccion(
        "04 / EVALUACIÓN PREDICTIVA",
        "Comparación de modelos",
        "Los modelos se comparan sobre el mismo conjunto de prueba. En las dos métricas utilizadas, un valor menor representa un error menor.",
    )

    datos_train = historico[historico["fecha"] < pd.Timestamp("2025-01-01")]
    datos_test = historico[historico["fecha"] >= pd.Timestamp("2025-01-01")]
    st.markdown(
        f"<div class='muted-box'><strong>Esquema de validación temporal</strong> &nbsp; · &nbsp; Entrenamiento: "
        f"{len(datos_train)} registros (hasta diciembre de 2024) &nbsp; · &nbsp; Prueba: {len(datos_test)} registros "
        f"(desde enero de 2025 hasta {fecha_es(fecha_fin)}).</div>",
        unsafe_allow_html=True,
    )
    st.write("")

    m1, m2, m3 = st.columns(3)
    m1.metric("Mejor modelo", str(mejor_modelo))
    m2.metric("RMSE más bajo", f"{mejor_rmse:.4f} °C")
    m3.metric("MAE correspondiente", f"{mejor_mae:.4f} °C")

    col_g1, col_g2 = st.columns([1.15, 1])
    with col_g1:
        fig_rmse = px.bar(
            metricas.sort_values("RMSE"), x="RMSE", y="Modelo", orientation="h",
            text="RMSE", title="Comparación de RMSE (menor es mejor)",
            color="RMSE", color_continuous_scale=[[0, "#43D6A4"], [.55, "#35D3E2"], [1, "#FFB454"]],
        )
        fig_rmse.update_traces(texttemplate="%{x:.3f}", textposition="outside")
        fig_rmse.update_layout(xaxis_title="RMSE (°C)", yaxis_title="Modelo", coloraxis_showscale=False)
        aplicar_estilo_figura(fig_rmse, 350, leyenda=False)
        st.plotly_chart(fig_rmse, use_container_width=True)
    with col_g2:
        fig_mae = px.bar(
            metricas.sort_values("MAE"), x="MAE", y="Modelo", orientation="h",
            text="MAE", title="Comparación de MAE (menor es mejor)",
            color="MAE", color_continuous_scale=[[0, "#43D6A4"], [.55, "#35D3E2"], [1, "#FFB454"]],
        )
        fig_mae.update_traces(texttemplate="%{x:.3f}", textposition="outside")
        fig_mae.update_layout(xaxis_title="MAE (°C)", yaxis_title="Modelo", coloraxis_showscale=False)
        aplicar_estilo_figura(fig_mae, 350, leyenda=False)
        st.plotly_chart(fig_mae, use_container_width=True)

    st.markdown("### Tabla comparativa de resultados")
    tabla_metricas = metricas.copy().sort_values("RMSE").reset_index(drop=True)
    tabla_metricas["RMSE"] = tabla_metricas["RMSE"].map(lambda x: round(x, 4))
    tabla_metricas["MAE"] = tabla_metricas["MAE"].map(lambda x: round(x, 4))
    tabla_metricas.insert(0, "Posición según RMSE", [f"#{i}" for i in range(1, len(tabla_metricas) + 1)])
    st.dataframe(tabla_metricas.rename(columns={"Modelo": "Modelo", "RMSE": "RMSE (°C)", "MAE": "MAE (°C)"}), use_container_width=True, hide_index=True)

    st.markdown(
        f"<div class='callout'><strong>Resultado:</strong> {mejor_modelo} presenta el menor RMSE ({mejor_rmse:.4f} °C) "
        f"y el menor MAE asociado ({mejor_mae:.4f} °C). Su RMSE es aproximadamente un {mejora_vs_segundo:.1f}% menor "
        f"que el del segundo modelo de la tabla. Por esa razón fue seleccionado para generar el pronóstico final.</div>",
        unsafe_allow_html=True,
    )

    with st.expander("¿Qué significan RMSE y MAE?"):
        st.markdown(
            "**RMSE (raíz del error cuadrático medio):** penaliza con mayor intensidad los errores grandes, "
            "porque eleva las diferencias al cuadrado antes de promediarlas. Se expresa en grados Celsius.\n\n"
            "**MAE (error absoluto medio):** calcula el promedio de las diferencias absolutas entre valores reales y predichos. "
            "También se expresa en grados Celsius y es más fácil de interpretar como magnitud promedio del error.\n\n"
            "Ambas métricas deben compararse sobre el mismo conjunto de prueba; no representan una garantía de precisión futura."
        )

    st.markdown("### Comparación visual en el conjunto de prueba")
    mostrar_imagen("grafico_comparacion_modelos.png", "Valores reales frente a las predicciones de Holt-Winters, ARIMA y Prophet (conjunto de prueba 2025–2026).")
    st.markdown("### Diagnóstico visual de residuos del ARIMA")
    st.markdown(
        "El gráfico de diagnóstico permite inspeccionar la evolución de los residuos, su autocorrelación y su distribución. "
        "Es una revisión visual complementaria: las métricas RMSE y MAE resumen el error predictivo, mientras que los residuos "
        "ayudan a detectar patrones que el modelo podría no haber capturado."
    )
    mostrar_imagen("grafico_diagnostico_arima.png", "Diagnóstico de residuos del modelo ARIMA utilizado en el proyecto.")

# ============================================================================
# PÁGINA 5: PRONÓSTICO FUTURO
# ============================================================================
elif pagina == "🔮 Pronóstico futuro":
    encabezado_seccion(
        "05 / PROYECCIÓN",
        "Pronóstico de los próximos 12 meses",
        "Estimaciones de temperatura media generadas por el modelo ARIMA final y acompañadas por los límites del intervalo de confianza del 95%.",
    )

    media_pronostico = pronostico["prediccion"].mean()
    min_pred = pronostico.loc[pronostico["prediccion"].idxmin()]
    max_pred = pronostico.loc[pronostico["prediccion"].idxmax()]
    ancho_medio = pronostico["amplitud_intervalo"].mean()
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Temperatura media pronosticada", f"{media_pronostico:.2f} °C")
    p2.metric("Predicción menor", f"{min_pred['prediccion']:.2f} °C", f"{fecha_es(min_pred['fecha'], False)}")
    p3.metric("Predicción mayor", f"{max_pred['prediccion']:.2f} °C", f"{fecha_es(max_pred['fecha'], False)}")
    p4.metric("Amplitud media del intervalo", f"{ancho_medio:.2f} °C", "Límite superior menos inferior")

    fig_forecast = go.Figure()
    fig_forecast.add_trace(go.Scatter(
        x=historico["fecha"], y=historico["temp_media_mensual"],
        mode="lines", name="Histórico observado",
        line=dict(color=COLOR_CYAN, width=2.2),
        hovertemplate="%{x|%b %Y}<br>Observado: %{y:.2f} °C<extra></extra>",
    ))
    fig_forecast.add_trace(go.Scatter(
        x=pronostico["fecha"].tolist() + pronostico["fecha"].tolist()[::-1],
        y=pronostico["limite_superior"].tolist() + pronostico["limite_inferior"].tolist()[::-1],
        fill="toself", fillcolor="rgba(255,180,84,.16)",
        line=dict(color="rgba(255,180,84,0)"), name="Intervalo de confianza 95%",
        hoverinfo="skip",
    ))
    fig_forecast.add_trace(go.Scatter(
        x=pronostico["fecha"], y=pronostico["prediccion"],
        mode="lines+markers", name="Pronóstico ARIMA",
        line=dict(color=COLOR_NARANJA, width=3, dash="dash"), marker=dict(size=7),
        hovertemplate="%{x|%b %Y}<br>Pronóstico: %{y:.2f} °C<extra></extra>",
    ))
    fig_forecast.add_shape(
        type="line", x0=fecha_fin, x1=fecha_fin, y0=0, y1=1,
        xref="x", yref="paper",
        line=dict(width=1.3, dash="dot", color="#B4C4D8"),
    )
    fig_forecast.add_annotation(
        x=fecha_fin, y=1, xref="x", yref="paper", yshift=12,
        text="Inicio del pronóstico", showarrow=False,
        xanchor="left", font=dict(color="#D7E4F2", size=11),
    )
    fig_forecast.update_layout(
        title="Temperatura observada y proyección ARIMA",
        xaxis_title="Fecha", yaxis_title="Temperatura (°C)", hovermode="x unified",
    )
    aplicar_estilo_figura(fig_forecast, 520)
    st.plotly_chart(fig_forecast, use_container_width=True)

    st.markdown("### Interpretación del pronóstico")
    st.markdown(
        f"El modelo proyecta una temperatura media de **{media_pronostico:.2f} °C** para el horizonte completo. "
        f"Dentro de los doce meses, la menor estimación es de **{min_pred['prediccion']:.2f} °C** en {fecha_es(min_pred['fecha'])}, "
        f"y la mayor es de **{max_pred['prediccion']:.2f} °C** en {fecha_es(max_pred['fecha'])}. "
        "La banda sombreada representa el rango entre los límites inferior y superior guardados en el archivo de pronósticos."
    )
    st.warning(
        "El intervalo del 95% expresa incertidumbre del modelo bajo sus supuestos; no significa que el valor real vaya a quedar "
        "necesariamente dentro de ese rango. La proyección depende de la calidad de los datos y de que los patrones históricos sigan siendo informativos."
    )

    tabla_pronostico = pronostico[["fecha", "prediccion", "limite_inferior", "limite_superior", "amplitud_intervalo"]].copy()
    tabla_pronostico["fecha"] = tabla_pronostico["fecha"].map(lambda fecha: fecha_es(fecha, False))
    tabla_pronostico = tabla_pronostico.rename(columns={
        "fecha": "Mes", "prediccion": "Temperatura prevista (°C)",
        "limite_inferior": "Límite inferior 95% (°C)",
        "limite_superior": "Límite superior 95% (°C)",
        "amplitud_intervalo": "Amplitud del intervalo (°C)",
    }).round(2)
    st.markdown("### Tabla mensual de pronósticos")
    st.dataframe(tabla_pronostico, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Descargar pronóstico CSV",
        data=pronostico.to_csv(index=False).encode("utf-8"),
        file_name="pronostico_temperatura_12_meses.csv",
        mime="text/csv",
        use_container_width=False,
    )
    with st.expander("Ver gráfico de pronóstico exportado durante el análisis"):
        mostrar_imagen("grafico_pronostico_final.png", "Gráfico original del pronóstico final generado en R.")

# ============================================================================
# PÁGINA 6: DATOS Y BITÁCORA
# ============================================================================
elif pagina == "🗂️ Datos y bitácora":
    encabezado_seccion(
        "06 / TRAZABILIDAD",
        "Datos, metodología y bitácora",
        "Consulta la estructura de los archivos, descarga los datos utilizados y revisa las etapas documentadas del proyecto.",
    )

    st.markdown("### Archivos del dashboard")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(tarjeta_html("Datos históricos", f"{len(historico)} filas", "Temperaturas y precipitación mensual.", COLOR_CYAN), unsafe_allow_html=True)
    with d2:
        st.markdown(tarjeta_html("Pronóstico", f"{len(pronostico)} filas", "Predicción e intervalo por mes.", COLOR_NARANJA), unsafe_allow_html=True)
    with d3:
        st.markdown(tarjeta_html("Métricas", f"{len(metricas)} modelos", "RMSE y MAE para la comparación.", COLOR_VERDE), unsafe_allow_html=True)

    st.markdown("### Diccionario de variables")
    diccionario = pd.DataFrame([
        ["fecha", "Fecha", "Mes al que corresponde el registro."],
        ["temp_media_mensual", "Temperatura media mensual", "Promedio mensual de la temperatura media diaria (°C)."],
        ["temp_max_mensual", "Media de temperatura máxima", "Promedio mensual de los valores diarios de temperatura máxima (°C)."],
        ["temp_min_mensual", "Media de temperatura mínima", "Promedio mensual de los valores diarios de temperatura mínima (°C)."],
        ["precip_total_mensual", "Precipitación total mensual", "Suma mensual de precipitación (mm)."],
    ], columns=["Campo", "Nombre interpretativo", "Descripción"])
    st.dataframe(diccionario, use_container_width=True, hide_index=True)

    st.markdown("### Control básico de calidad")
    faltantes = int(historico[["temp_media_mensual", "temp_max_mensual", "temp_min_mensual", "precip_total_mensual"]].isna().sum().sum())
    duplicados = int(historico["fecha"].duplicated().sum())
    q1, q2, q3 = st.columns(3)
    q1.metric("Fechas duplicadas", duplicados)
    q2.metric("Valores numéricos faltantes", faltantes)
    q3.metric("Frecuencia", "Mensual")
    st.caption("Comprobaciones calculadas sobre el archivo histórico que carga este dashboard; no sustituyen una auditoría completa de la fuente original.")

    st.markdown("### Descargar archivos fuente")
    b1, b2, b3 = st.columns(3)
    with b1:
        st.download_button("⬇️ Datos históricos", historico.drop(columns=["anio", "mes_num", "mes", "promedio_movil_12"], errors="ignore").to_csv(index=False).encode("utf-8"), "datos_historicos.csv", "text/csv", use_container_width=True)
    with b2:
        st.download_button("⬇️ Pronósticos futuros", pronostico.drop(columns=["amplitud_intervalo"], errors="ignore").to_csv(index=False).encode("utf-8"), "pronosticos_futuros.csv", "text/csv", use_container_width=True)
    with b3:
        st.download_button("⬇️ Métricas de modelos", metricas.to_csv(index=False).encode("utf-8"), "metricas_modelos.csv", "text/csv", use_container_width=True)

    st.markdown("### Metodología documentada")
    st.markdown(
        "1. **Preparación:** los datos diarios se filtran hasta la fecha disponible y se agregan por mes. "
        "La temperatura se resume mediante promedios y la precipitación mediante suma mensual.\n"
        "2. **Exploración:** se construye una serie temporal de frecuencia 12 y se examinan tendencia, estacionalidad y relaciones entre variables.\n"
        "3. **Entrenamiento y prueba:** se utilizan registros anteriores a enero de 2025 para entrenar y registros desde enero de 2025 para evaluar.\n"
        "4. **Evaluación:** se comparan Holt-Winters, ARIMA y Prophet mediante RMSE y MAE.\n"
        "5. **Pronóstico final:** el procedimiento del proyecto ajusta ARIMA a toda la serie y genera doce estimaciones futuras con límites inferior y superior."
    )
    st.info(
        "Detalle para completar en el informe: el archivo histórico entregado no incluye la localidad ni las coordenadas del punto de Open-Meteo. "
        "Añade esa referencia geográfica y la fecha de descarga para que la fuente sea completamente reproducible."
    )

    st.markdown("### Bitácora de desarrollo")
    if ARCHIVO_BITACORA.exists():
        contenido = ARCHIVO_BITACORA.read_text(encoding="utf-8")
        if "[Fecha]" in contenido:
            st.warning("La bitácora todavía contiene campos de fecha sin completar. Sustitúyelos por las fechas reales de cada fase antes de la presentación final.")
        st.markdown(contenido)
    else:
        st.info("No se encontró bitacora.md en la carpeta del proyecto.")

    with st.expander("Vista previa de los datos históricos"):
        vista = historico[["fecha", "temp_media_mensual", "temp_max_mensual", "temp_min_mensual", "precip_total_mensual"]].copy()
        vista["fecha"] = vista["fecha"].dt.strftime("%Y-%m")
        st.dataframe(vista, use_container_width=True, hide_index=True)

# ============================================================================
# PIE DE PÁGINA
# ============================================================================
mostrar_pie()
