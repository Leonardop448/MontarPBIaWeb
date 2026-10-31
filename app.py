import streamlit as st
import pandas as pd
import plotly.express as px
import os
import streamlit as st_base
import shutil

# ---------------------------------------------------------
# INYECCIÓN AUTOMÁTICA DE METADATOS Y GOOGLE ANALYTICS EN STREAMLIT
# ---------------------------------------------------------
def inyectar_metadatos_y_analytics():
    # URL de la imagen servida desde tu propio dominio
    url_imagen = "https://iningeniero.com/app/static/preview.png"
    
    tags_code = f"""
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-X5CWZRDPMX"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());

      gtag('config', 'G-X5CWZRDPMX');
    </script>

    <!-- Metaetiquetas Open Graph / Vista previa en redes sociales -->
    <meta property="og:title" content="Consulta de Aspirantes - Convocatoria Procuraduría" />
    <meta property="og:description" content="Consulta el estado de tu registro, causales de inadmisión e informes estadísticos por convocatoria." />
    <meta property="og:image" content="{url_imagen}" />
    <meta property="og:url" content="https://iningeniero.com/" />
    <meta property="og:type" content="website" />
    <meta name="twitter:card" content="summary_large_image" />
    """
    try:
        # 1. Copiar la imagen local a la carpeta estática nativa de Streamlit
        static_dir = os.path.join(os.path.dirname(st_base.__file__), "static")
        dest_image_path = os.path.join(static_dir, "preview.png")
        
        if os.path.exists("preview.png") and not os.path.exists(dest_image_path):
            shutil.copy("preview.png", dest_image_path)

        # 2. Inyectar metadatos en index.html
        index_path = os.path.join(static_dir, "index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        # Reemplazar si no se ha inyectado aún o si tenía la URL vieja de github
        if "raw.githubusercontent.com" in html_content:
            html_content = html_content.replace(
                "https://raw.githubusercontent.com/Leonardop448/MontarPBIaWeb/main/preview.png", 
                url_imagen
            )
            with open(index_path, "w", encoding="utf-8") as f:
                f.write(html_content)
        elif "og:title" not in html_content:
            new_html = html_content.replace("<head>", f"<head>{tags_code}")
            with open(index_path, "w", encoding="utf-8") as f:
                f.write(new_html)
    except Exception:
        pass

# Ejecutar la inyección antes de cargar la página
inyectar_metadatos_y_analytics()

st.set_page_config(
    page_title="Consulta de Aspirantes - Procuraduría",
    page_icon="⚖️",
    layout="wide"
)

# Elimina cualquier llamada previa a `components.html(gtag_code)`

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
    return df

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró el archivo 'resultado_procuraduria_perfecto.csv'. Verifica que esté en la misma carpeta que app.py.")
    st.stop()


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
    
    convocatorias = sorted(df['Convocatoria'].dropna().unique())
    conv_sel = st.selectbox("Seleccione la Convocatoria", convocatorias)
    
    df_conv = df[df['Convocatoria'] == conv_sel]
    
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