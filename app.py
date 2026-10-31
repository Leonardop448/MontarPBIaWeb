import streamlit as st
import pandas as pd
import plotly.express as px
import os
import re
import streamlit as st_base

# ---------------------------------------------------------
# INYECCIÓN AUTOMÁTICA DE METADATOS Y GOOGLE ANALYTICS EN STREAMLIT
# ---------------------------------------------------------
def inyectar_metadatos_y_analytics():
    # URL directa de ImgBB
    imagen_url = "https://i.ibb.co/prWyxxcW/preview.png"

    tags_code = f"""
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-X5CWZRDPMX"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());

      gtag('config', 'G-X5CWZRDPMX');
    </script>

    <!-- Metaetiquetas Open Graph -->
    <meta property="og:title" content="Consulta de Aspirantes - Convocatoria Procuraduría" />
    <meta property="og:description" content="Consulta el estado de tu registro, causales de inadmisión e informes estadísticos por convocatoria." />
    <meta property="og:image" content="{imagen_url}" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:type" content="image/png" />
    <meta property="og:url" content="https://uningeniero.com/" />
    <meta property="og:type" content="website" />
    <meta name="twitter:card" content="summary_large_image" />
    """
    try:
        index_path = os.path.join(os.path.dirname(st_base.__file__), "static", "index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        # Si ya se inyectó algo anteriormente, limpiar etiquetas previas incompletas
        if "og:image" not in html_content:
            new_html = html_content.replace("<head>", f"<head>{tags_code}")
            with open(index_path, "w", encoding="utf-8") as f:
                f.write(new_html)
    except Exception:
        pass

inyectar_metadatos_y_analytics()

st.set_page_config(
    page_title="Consulta de Aspirantes - Convocatoria Procuraduría",
    page_icon="⚖️",
    layout="wide"
)


# Estilos personalizados para emular tarjetas limpias y profesionales
st.markdown("""
    <style>
    /* Ocultar menú nativo y pie de página de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Banner institucional amarillo */
    .header-banner {
        background-color: #FFDC00; /* Amarillo institucional */
        padding: 30px 40px;
        border-radius: 4px;
        margin-bottom: 25px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #0F172A;
    }
    .header-title {
        font-size: 32px;
        font-weight: 800;
        margin: 0;
        line-height: 1.2;
        color: #0B192C;
    }
    .header-subtitle {
        font-size: 18px;
        margin-top: 8px;
        margin-bottom: 0;
        color: #1E293B;
        font-weight: 500;
    }
    .header-logo {
        font-weight: bold;
        text-align: right;
        font-size: 16px;
        letter-spacing: 1px;
        color: #002B49;
    }
    
    /* Formato para las tarjetas de Estado */
    .card-admitido {
        background-color: #28A745;
        color: white;
        padding: 20px;
        border-radius: 8px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
    }
    .card-no-admitido {
        background-color: #DC3545;
        color: white;
        padding: 20px;
        border-radius: 8px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
    }
    /* Tarjetas de competitividad / detalle de la vacante */
    .kpi-box {
        border-radius: 6px;
        padding: 15px 10px;
        text-align: center;
        margin: 4px;
        font-family: sans-serif;
        min-height: 92px;
    }
    .kpi-title { font-size: 14px; font-weight: 500; color: #111; margin-bottom: 8px; }
    .kpi-val { font-size: 22px; font-weight: bold; color: #111; line-height: 1.2; }
    .kpi-sub { font-size: 12px; color: #333; margin-top: 4px; }
    .bg-azul-suave { background-color: #BFD7ED; }
    .bg-amarillo-suave { background-color: #FFF3A3; }
    .bg-verde-principal { background-color: #5DF19B; }
    .bg-verde-suave { background-color: #B5EAD7; }
    .bg-rojo-suave { background-color: #F79494; }
    .box-causales {
        background-color: #F8F9FA;
        border: 1px solid #DEE2E6;
        border-radius: 8px;
        padding: 20px;
        min-height: 120px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# CARGA DE DATOS
# ---------------------------------------------------------
@st.cache_data
def cargar_datos():
    # Se especifica el separador de punto y coma (;) y la codificación utf-8 / latin1
    df = pd.read_csv(
        "resultado_procuraduria_perfecto.csv", 
        sep=';', 
        dtype={'N_Registro_aspirante': str},
        encoding='utf-8-sig' # o 'latin1' si los acentos se ven raros
    )
    df['N_Registro_aspirante'] = df['N_Registro_aspirante'].astype(str).str.strip()
    # Normaliza el código ("74 2026" -> "74-2026") para que cruce con la tabla de vacantes
    df['Convocatoria'] = df['Convocatoria'].str.strip().str.replace(r'\s+', '-', regex=True)
    return df


INFO_COLS = ["codigo", "vacante_para", "numero_cargos", "asignacion_basica", "inscritos_api",
             "nivel", "grado", "costo_inscripcion", "resolucion", "version", "ubicaciones"]


@st.cache_data(ttl=600)
def cargar_info():
    """Información de cada vacante (cargo, nº de cargos, asignación...).
    Orden de lectura: 1) URL del webhook de n8n (variable de entorno N8N_INFO_URL)
    2) archivo local convocatorias_info.csv. Si no hay ninguno, la app funciona sin esos datos."""
    info = None
    url = os.environ.get("N8N_INFO_URL", "").strip()
    if url:
        try:
            import requests
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, dict):
                data = data.get("data") or data.get("rows") or [data]
            info = pd.DataFrame(data)
        except Exception:
            info = None
    if info is None and os.path.exists("convocatorias_info.csv"):
        info = pd.read_csv("convocatorias_info.csv", sep=None, engine="python",
                           encoding="utf-8-sig", dtype=str)
    if info is None or info.empty or "codigo" not in info.columns:
        return pd.DataFrame(columns=INFO_COLS)

    info = info.rename(columns={"inscritos": "inscritos_api"})
    for c in INFO_COLS:
        if c not in info.columns:
            info[c] = pd.NA
    info = info[INFO_COLS].copy()
    info["codigo"] = info["codigo"].astype(str).str.strip().str.replace(r"\s+", "-", regex=True)
    for c in ["numero_cargos", "asignacion_basica", "inscritos_api", "costo_inscripcion"]:
        info[c] = pd.to_numeric(info[c], errors="coerce")
    return info.drop_duplicates("codigo", keep="last")


# ---------------------------------------------------------
# FORMATO (miles con punto, decimales con coma)
# ---------------------------------------------------------
def fmt_int(n):
    if pd.isna(n):
        return "—"
    return f"{int(round(n)):,}".replace(",", ".")


def fmt_dec(x, dec=2):
    if pd.isna(x):
        return "—"
    return f"{x:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def fmt_money(n):
    return "—" if pd.isna(n) else "$" + fmt_int(n)


def kpi(titulo, valor, clase, sub=""):
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (f'<div class="kpi-box {clase}"><div class="kpi-title">{titulo}</div>'
            f'<div class="kpi-val">{valor}</div>{sub_html}</div>')


def clave_convocatoria(cod):
    m = re.match(r"(\d+)", str(cod))
    return (int(m.group(1)) if m else 10**6, str(cod))


def construir_resumen(df, info):
    """Una fila por convocatoria: inscritos/admitidos (del CSV) + datos de la vacante + métricas derivadas."""
    tmp = df.assign(adm=df['Estado'].str.lower().eq('admitido'))
    base = tmp.groupby('Convocatoria').agg(inscritos=('adm', 'size'), admitidos=('adm', 'sum')).reset_index()
    res = base.merge(info, left_on='Convocatoria', right_on='codigo', how='left')
    plazas = res['numero_cargos'].where(res['numero_cargos'] > 0)
    res['aspirantes_por_vacante'] = res['inscritos'] / plazas
    res['admitidos_por_vacante'] = res['admitidos'] / plazas
    res['recaudo'] = res['inscritos'] * res['costo_inscripcion']
    return res

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró el archivo 'resultado_procuraduria_perfecto.csv'. Verifica que esté en la misma carpeta que app.py.")
    st.stop()

info = cargar_info()
resumen = construir_resumen(df, info)


# ---------------------------------------------------------
# ENCABEZADO PRINCIPAL (BANNER AMARILLO)
# ---------------------------------------------------------
st.markdown("""
    <div class="header-banner">
        <div>
            <h1 class="header-title">Concurso de Méritos 2026 – Convocatorias abiertas</h1>
            <p class="header-subtitle">Consulta las convocatorias disponibles y verifica el cumplimiento de los requisitos</p>
        </div>
        <div class="header-logo">
            <span style="font-size: 20px; font-weight: 900;">PROCURADURÍA</span><br/>
            <span style="font-size: 13px; font-weight: 700;">GENERAL DE LA NACIÓN</span><br/>
            <small style="font-size: 10px; font-weight: 600; letter-spacing: 2px;">COLOMBIA</small>
        </div>
    </div>
""", unsafe_allow_html=True)    

# ---------------------------------------------------------
# PESTAÑAS DEL DASHBOARD
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["🔍 Consulta de Aspirantes", "📊 Informes por Convocatoria", "🌐 Informe Global"])

# =========================================================
# PESTAÑA 1: BUSCADOR DE ASPIRANTES
# =========================================================
with tab1:
    st.markdown("## Buscador")
    
    col_input, _ = st.columns([1, 2])
    with col_input:
        codigo_input = st.text_input(
            "Código del Aspirante", 
            placeholder="Digite el número de registro..."
        ).strip()

    col_estado, col_causales = st.columns([1, 2])

    if codigo_input:
        # Filtrar exacto por el código ingresado
        resultado = df[df['N_Registro_aspirante'] == codigo_input]
        
        if not resultado.empty:
            estado_raw = str(resultado.iloc[0]['Estado']).strip()
            causal_raw = str(resultado.iloc[0]['Causal_de_inadmision']) if 'Causal_de_inadmision' in resultado.columns else ""
            
            # Bloque de Estado
            with col_estado:
                st.markdown("### Estado en el concurso")
                if estado_raw.lower() == "admitido":
                    st.markdown('<div class="card-admitido">Admitido</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="card-no-admitido">No admitido</div>', unsafe_allow_html=True)

            # Bloque de Causales
            with col_causales:
                st.markdown("### Causales")
                if estado_raw.lower() == "admitido":
                    st.info("Aspirante Admitido")
                else:
                    # Limpieza y formateo de causales (Salto de línea, viñetas e inicial mayúscula)
                    if pd.isna(causal_raw) or causal_raw.strip() == "" or causal_raw.lower() == "nan":
                        st.write("Sin causal especificada")
                    else:
                        # Reemplazar guiones por saltos y limpiar espacios
                        items = [c.strip() for c in causal_raw.replace(" - ", "\n").replace("- ", "\n").split("\n") if c.strip()]
                        
                        markdown_text = ""
                        for item in items:
                            # Forzar inicial en mayúscula de cada ítem
                            item_fmt = item[0].upper() + item[1:] if len(item) > 0 else item
                            markdown_text += f"• {item_fmt}\n\n"
                        
                        st.markdown(markdown_text)
        else:
            with col_estado:
                st.markdown("### Estado en el concurso")
                st.warning("No encontrado")
            with col_causales:
                st.markdown("### Causales")
                st.write("El número de registro no existe en la base de datos.")

# =========================================================
# PESTAÑA 2: INFORMES POR CONVOCATORIA
# =========================================================
with tab2:
    st.markdown("## Informe por Convocatorias")
    
    convocatorias = sorted(df['Convocatoria'].dropna().unique(), key=clave_convocatoria)
    conv_sel = st.selectbox("Seleccione la Convocatoria", convocatorias)
    
    df_conv = df[df['Convocatoria'] == conv_sel]
    fila = resumen[resumen['Convocatoria'] == conv_sel].iloc[0]
    tiene_info = pd.notna(fila['vacante_para'])

    # --- Tarjetas con el detalle de la vacante (arriba de los métricos) ---
    st.markdown("### 📋 Detalle de la Vacante")
    if tiene_info:
        d1, d2, d3, d4 = st.columns(4)
        d1.markdown(kpi("Vacante para", f"{fila['vacante_para']}", "bg-azul-suave", f"{fila['grado'] if pd.notna(fila['grado']) else ''}"), unsafe_allow_html=True)
        d2.markdown(kpi("Cargos disponibles", fmt_int(fila['numero_cargos']), "bg-azul-suave"), unsafe_allow_html=True)
        d3.markdown(kpi("Asignación básica mensual", fmt_money(fila['asignacion_basica']), "bg-azul-suave"), unsafe_allow_html=True)
        d4.markdown(kpi("Costo de inscripción", fmt_money(fila['costo_inscripcion']), "bg-azul-suave"), unsafe_allow_html=True)
        extra = [x for x in [
            f"Nivel: {fila['nivel']}" if pd.notna(fila['nivel']) else "",
            f"Resolución {fila['resolucion']}" if pd.notna(fila['resolucion']) else "",
            f"Versión {fila['version']}" if pd.notna(fila['version']) else "",
        ] if x]
        if extra:
            st.caption(" · ".join(extra))
        if pd.notna(fila['ubicaciones']) and str(fila['ubicaciones']).strip():
            with st.expander("Ver ubicaciones de la convocatoria"):
                st.write(fila['ubicaciones'])
    else:
        st.info("Esta convocatoria aún no tiene el detalle de la vacante (cargo, cargos disponibles y asignación).")
    
    total_inscritos = len(df_conv)
    total_admitidos = len(df_conv[df_conv['Estado'].str.lower() == 'admitido'])
    total_inadmitidos = len(df_conv[df_conv['Estado'].str.lower() != 'admitido'])
    
    pct_admitidos = (total_admitidos / total_inscritos * 100) if total_inscritos > 0 else 0
    pct_inadmitidos = (total_inadmitidos / total_inscritos * 100) if total_inscritos > 0 else 0

    # Formatear números con punto de mil
    val_inscritos = f"{total_inscritos:,}".replace(",", ".")
    val_admitidos = f"{total_admitidos:,}".replace(",", ".")
    val_inadmitidos = f"{total_inadmitidos:,}".replace(",", ".")
    val_pct_adm = f"{pct_admitidos:.2f} %".replace(".", ",")
    val_pct_inadm = f"{pct_inadmitidos:.2f} %".replace(".", ",")

    # CSS Estilizado para tarjetas tipo Power BI
    css_cards = """
    <style>
    .card-box {
        border-radius: 6px;
        padding: 15px 10px;
        text-align: center;
        margin: 4px;
        font-family: sans-serif;
    }
    .card-title {
        font-size: 14px;
        font-weight: 500;
        color: #111;
        margin-bottom: 8px;
    }
    .card-val {
        font-size: 22px;
        font-weight: bold;
        color: #111;
    }
    .bg-verde-principal { background-color: #5DF19B; }
    .bg-verde-suave { background-color: #B5EAD7; }
    .bg-rojo-suave { background-color: #F79494; }
    </style>
    """
    st.markdown(css_cards, unsafe_allow_html=True)

    # Renderizar tarjetas en 5 columnas
    c1, c2, c3, c4, c5 = st.columns(5)
    
    with c1:
        st.markdown(f'<div class="card-box bg-verde-principal"><div class="card-title">Total Inscritos</div><div class="card-val">{val_inscritos}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="card-box bg-verde-suave"><div class="card-title">Total Admitidos</div><div class="card-val">{val_admitidos}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="card-box bg-rojo-suave"><div class="card-title">No Admitidos</div><div class="card-val">{val_inadmitidos}</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="card-box bg-verde-suave"><div class="card-title">Admitido</div><div class="card-val">{val_pct_adm}</div></div>', unsafe_allow_html=True)
    with c5:
        st.markdown(f'<div class="card-box bg-rojo-suave"><div class="card-title">No admitido</div><div class="card-val">{val_pct_inadm}</div></div>', unsafe_allow_html=True)

    # --- Competitividad de la convocatoria ---
    if tiene_info and pd.notna(fila['aspirantes_por_vacante']):
        st.markdown("### 🏁 Competitividad")
        k1, k2, k3 = st.columns(3)
        k1.markdown(kpi("Aspirantes por vacante", fmt_dec(fila['aspirantes_por_vacante']), "bg-amarillo-suave",
                        f"{fmt_int(fila['inscritos'])} inscritos / {fmt_int(fila['numero_cargos'])} cargos"), unsafe_allow_html=True)
        k2.markdown(kpi("Admitidos por vacante", fmt_dec(fila['admitidos_por_vacante']), "bg-amarillo-suave",
                        f"{fmt_int(fila['admitidos'])} admitidos / {fmt_int(fila['numero_cargos'])} cargos"), unsafe_allow_html=True)
        k3.markdown(kpi("Recaudo estimado", fmt_money(fila['recaudo']), "bg-amarillo-suave",
                        f"{fmt_int(fila['inscritos'])} inscritos × {fmt_money(fila['costo_inscripcion'])}"), unsafe_allow_html=True)

# =========================================================
# PESTAÑA 3: INFORME GLOBAL Y TOP 10 CAUSALES
# =========================================================
with tab3:
    st.markdown("## Informe Global")
    
    g_total = len(df)
    g_admitidos = len(df[df['Estado'].str.lower() == 'admitido'])
    g_inadmitidos = len(df[df['Estado'].str.lower() != 'admitido'])
    
    g_pct_adm = (g_admitidos / g_total * 100) if g_total > 0 else 0
    g_pct_inadm = (g_inadmitidos / g_total * 100) if g_total > 0 else 0

    # Formatear números con punto de mil y comas para porcentajes
    val_g_total = f"{g_total:,}".replace(",", ".")
    val_g_admitidos = f"{g_admitidos:,}".replace(",", ".")
    val_g_inadmitidos = f"{g_inadmitidos:,}".replace(",", ".")
    val_g_pct_adm = f"{g_pct_adm:.2f} %".replace(".", ",")
    val_g_pct_inadm = f"{g_pct_inadm:.2f} %".replace(".", ",")

    # CSS Estilizado para tarjetas tipo Power BI
    css_cards_global = """
    <style>
    .card-box-global {
        border-radius: 6px;
        padding: 15px 10px;
        text-align: center;
        margin: 4px;
        font-family: sans-serif;
    }
    .card-title-global {
        font-size: 14px;
        font-weight: 500;
        color: #111;
        margin-bottom: 8px;
    }
    .card-val-global {
        font-size: 22px;
        font-weight: bold;
        color: #111;
    }
    .bg-verde-principal { background-color: #5DF19B; }
    .bg-verde-suave { background-color: #B5EAD7; }
    .bg-rojo-suave { background-color: #F79494; }
    </style>
    """
    st.markdown(css_cards_global, unsafe_allow_html=True)

    # Renderizar tarjetas globales en 5 columnas
    g1, g2, g3, g4, g5 = st.columns(5)
    
    with g1:
        st.markdown(f'<div class="card-box-global bg-verde-principal"><div class="card-title-global">Total Inscritos Global</div><div class="card-val-global">{val_g_total}</div></div>', unsafe_allow_html=True)
    with g2:
        st.markdown(f'<div class="card-box-global bg-verde-suave"><div class="card-title-global">Total Admitidos</div><div class="card-val-global">{val_g_admitidos}</div></div>', unsafe_allow_html=True)
    with g3:
        st.markdown(f'<div class="card-box-global bg-rojo-suave"><div class="card-title-global">No Admitidos</div><div class="card-val-global">{val_g_inadmitidos}</div></div>', unsafe_allow_html=True)
    with g4:
        st.markdown(f'<div class="card-box-global bg-verde-suave"><div class="card-title-global">Admitido</div><div class="card-val-global">{val_g_pct_adm}</div></div>', unsafe_allow_html=True)
    with g5:
        st.markdown(f'<div class="card-box-global bg-rojo-suave"><div class="card-title-global">No admitido</div><div class="card-val-global">{val_g_pct_inadm}</div></div>', unsafe_allow_html=True)
    
    # --- Competitividad entre convocatorias ---
    con_info = resumen[resumen['numero_cargos'].notna() & (resumen['numero_cargos'] > 0)]
    st.markdown("---")
    st.markdown("### 🏁 Competitividad entre convocatorias")
    if con_info.empty:
        st.info("Aún no hay detalle de vacantes cargado (convocatorias_info.csv o N8N_INFO_URL).")
    else:
        asp_global = con_info['inscritos'].sum() / con_info['numero_cargos'].sum()
        recaudo_total = con_info['recaudo'].sum()
        x1, x2, x3 = st.columns(3)
        x1.markdown(kpi("Aspirantes por vacante (global)", fmt_dec(asp_global), "bg-amarillo-suave",
                        f"{fmt_int(con_info['inscritos'].sum())} inscritos / {fmt_int(con_info['numero_cargos'].sum())} cargos"), unsafe_allow_html=True)
        x2.markdown(kpi("Convocatorias con detalle", f"{fmt_int(len(con_info))} de {fmt_int(len(resumen))}", "bg-azul-suave"), unsafe_allow_html=True)
        x3.markdown(kpi("Recaudo total estimado", fmt_money(recaudo_total), "bg-amarillo-suave"), unsafe_allow_html=True)

        col_rank, col_donut = st.columns(2)
        with col_rank:
            st.markdown("#### Top 5 convocatorias más concurridas")
            st.caption("Aspirantes por vacante (inscritos ÷ cargos disponibles)")
            top5 = con_info.sort_values('aspirantes_por_vacante', ascending=False).head(5).copy()
            top5['Etiqueta'] = top5['Convocatoria'] + " · " + top5['vacante_para'].fillna("").str.slice(0, 28)
            top5['Texto'] = top5['aspirantes_por_vacante'].map(fmt_dec)
            fig_rank = px.bar(top5, x='aspirantes_por_vacante', y='Etiqueta', orientation='h',
                              text='Texto', color_discrete_sequence=['#002B49'],
                              hover_data={'inscritos': True, 'numero_cargos': True, 'Etiqueta': False,
                                          'aspirantes_por_vacante': ':.2f'})
            fig_rank.update_layout(yaxis={'categoryorder': 'total ascending', 'title': ''},
                                   xaxis={'title': 'Aspirantes por vacante'},
                                   margin=dict(l=0, r=20, t=10, b=20), height=380)
            st.plotly_chart(fig_rank, use_container_width=True)
        with col_donut:
            st.markdown("#### Recaudo estimado por nivel")
            st.caption("Dónde se concentra la demanda de postulantes")
            por_nivel = con_info.groupby('nivel', dropna=False)['recaudo'].sum().reset_index()
            por_nivel['nivel'] = por_nivel['nivel'].fillna("Sin nivel")
            fig_donut = px.pie(por_nivel, names='nivel', values='recaudo', hole=0.5,
                               color_discrete_sequence=['#FFDC00', '#002B49', '#5DF19B', '#F79494', '#8FB8DE'])
            fig_donut.update_traces(textinfo='percent+label')
            fig_donut.update_layout(margin=dict(l=0, r=0, t=10, b=20), height=380, showlegend=False)
            st.plotly_chart(fig_donut, use_container_width=True)

    st.markdown("---")
    st.markdown("### Top 10 Causales de Inadmisión Global")
    
    # Filtrar solo inadmitidos y contar causales
    df_inad = df[df['Estado'].str.lower() != 'admitido']
    top_causales = df_inad['Causal_de_inadmision'].value_counts().head(10).reset_index()
    top_causales.columns = ['Causal', 'Cantidad']
    
    # Gráfico de barras horizontales con Plotly
    fig = px.bar(
        top_causales, 
        x='Cantidad', 
        y='Causal', 
        orientation='h',
        text='Cantidad',
        color_discrete_sequence=['#DC3545']
    )
    fig.update_layout(
        yaxis={'categoryorder': 'total ascending', 'title': ''},
        xaxis={'title': 'Número de Aspirantes'},
        margin=dict(l=0, r=20, t=20, b=20),
        height=450
    )
    st.plotly_chart(fig, use_container_width=True)