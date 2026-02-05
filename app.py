import streamlit as st
import pandas as pd

# 1. Configuración profesional de la página
st.set_page_config(
    page_title="Control de Proyectos - Agrimensura", 
    page_icon="🏗️", 
    layout="wide"
)

# 2. --- ESTILOS PERSONALIZADOS (CORREGIDO) ---
st.markdown("""
    <style>
    .main {
        background-color: #f0f2f6;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        border: 1px solid #e0e0e0;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🏗️ Sistema de Gestión de Proyectos")
st.markdown("---")

# 3. --- VARIABLES DE CONEXIÓN ---
# Tu ID de hoja y el GID de la pestaña de respuestas que verificamos antes
SHEET_ID = "1KH-t_542XQqtcbaTTbcG0EZWWZtVgpbYK4f6wVrqZck"
GID = "546163814"
URL_CSV = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"
LINK_FORMULARIO = "https://docs.google.com/forms/d/e/1FAIpQLSdfDQBe0aZUEk8X1QRTyC3pFFZyizhPaVD9fUn5lTy5TG3z6Q/viewform"

# 4. --- LÓGICA DE DATOS ---
try:
    # Leemos los datos de Google Sheets
    # Usamos un truco de pandas para saltar la caché y leer siempre lo más nuevo
    df = pd.read_csv(URL_CSV)
    
    # Limpiamos nombres de columnas por si acaso
    df.columns = df.columns.str.strip()
    
    # --- BARRA LATERAL ---
    st.sidebar.header("Acciones")
    st.sidebar.link_button("📝 Nuevo Registro (Formulario)", LINK_FORMULARIO, use_container_width=True)
    
    if st.sidebar.button("🔄 Actualizar Tabla", use_container_width=True):
        st.rerun()

    # --- INDICADORES SUPERIORES ---
    col_a, col_b = st.columns(2)
    col_a.metric("Total de Trabajos", len(df))
    
    # Intentamos contar tipos si la columna existe
    columna_tipo = "Tipo de Trabajo" # Ajustar si el nombre en el form es distinto
    if columna_tipo in df.columns:
        tipos_unicos = len(df[columna_tipo].unique())
        col_b.metric("Categorías Activas", tipos_unicos)

    st.markdown("### 📋 Base de Datos de Proyectos")
    
    # --- BUSCADOR Y FILTROS ---
    c1, c2 = st.columns([2, 1])
    
    with c1:
        # Buscador por texto. Buscamos en todas las columnas para que sea fácil
        termino_busqueda = st.text_input("🔍 Buscar cliente o detalle:", placeholder="Ejemplo: Juan Pérez...")
    
    with c2:
        if columna_tipo in df.columns:
            opciones = ["Todos"] + list(df[columna_tipo].unique())
            seleccion_tipo = st.selectbox("Filtrar por tipo:", opciones)
        else:
            seleccion_tipo = "Todos"

    # --- APLICAR FILTROS ---
    df_filtrado = df.copy()
    
    if termino_busqueda:
        # Filtra si el texto está en cualquier parte de la fila
        mask = df_filtrado.astype(str).apply(lambda x: x.str.contains(termino_busqueda, case=False)).any(axis=1)
        df_filtrado = df_filtrado[mask]
    
    if seleccion_tipo != "Todos":
        df_filtrado = df_filtrado[df_filtrado[columna_tipo] == seleccion_tipo]

    # --- MOSTRAR TABLA ---
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    # --- BOTÓN DE DESCARGA ---
    st.markdown("---")
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Descargar lista actual (CSV/Excel)",
        data=csv,
        file_name='reporte_proyectos_agrimensura.csv',
        mime='text/csv',
    )

except Exception as e:
    st.error("⚠️ No se pudo cargar la tabla.")
    st.info("Asegúrate de que la hoja de Google Sheets esté compartida como 'Cualquier persona con el enlace puede ver'.")
    st.warning(f"Error técnico: {e}")

st.caption("Herramienta de Control Interno v1.2 - Agrimensura")