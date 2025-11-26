import streamlit as st
import pandas as pd
import plotly.express as px

# =============================================================================
# CONFIGURACIÓN DE LA PÁGINA
# =============================================================================
st.set_page_config(
    page_title='Panel de Análisis de Vehículos',
    layout='wide',    initial_sidebar_state='expanded'
)

# Título Principal
st.title('🚗 Análisis Exploratorio de Datos: Vehículos Usados')
st.markdown("""
Esta aplicación permite visualizar las características principales del conjunto de datos de anuncios de venta de coches.
Puedes filtrar, generar gráficos y analizar correlaciones.
""")

# =============================================================================
# CARGA DE DATOS
# =============================================================================
@st.cache_data
def load_data(path):
    """Carga los datos y realiza una limpieza básica para visualización."""
    df = pd.read_csv(path)
    # Convertir columnas a formato numérico si es necesario o manejar nulos básicos
    # para evitar errores en los gráficos
    return df

# CAMBIA ESTO POR EL NOMBRE DE TU ARCHIVO SI ES DIFERENTE
DATA_PATH = 'vehicles_us.csv' 

try:
    data = load_data(DATA_PATH)
except FileNotFoundError:
    # Fallback por si el usuario usa 'Final_data.csv' como en su script original
    try:
        data = load_data('Final_data.csv')
    except:
        st.error(f"No se encontró el archivo '{DATA_PATH}' ni 'Final_data.csv'. Por favor verifica la ruta.")
        st.stop()

# =============================================================================
# BARRA LATERAL (SIDEBAR) & FILTROS GLOBALES
# =============================================================================
st.sidebar.header('Configuración')
mostrar_datos = st.sidebar.checkbox('Mostrar tabla de datos crudos', value=False)

if mostrar_datos:
    st.subheader('Vista previa de los datos')
    st.dataframe(data.head(50), use_container_width=True)

# Separación de tipos de columnas
num_cols = data.select_dtypes(include=['float64', 'int64']).columns.tolist()
cat_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()

if not num_cols:
    st.error('No hay columnas numéricas para analizar.')
    st.stop()

st.divider()

# =============================================================================
# 1. HISTOGRAMAS
# =============================================================================
st.header('📊 Distribución de Variables (Histogramas)')

# Contenedor para controles del histograma
col1, col2, col3 = st.columns(3)
with col1:
    hist_col = st.selectbox('Selecciona una variable numérica:', num_cols, index=num_cols.index('price') if 'price' in num_cols else 0)
with col2:
    bins_slider = st.slider('Número de bins:', min_value=10, max_value=100, value=30)
with col3:
    color_hist = st.selectbox('Agrupar por color (opcional):', [None] + cat_cols)

# Botón para construir el histograma
if st.button('Construir Histograma', type='primary'):
    st.write(f'Mostrando distribución de: **{hist_col}**')
    fig_hist = px.histogram(
        data, 
        x=hist_col, 
        color=color_hist,
        nbins=bins_slider,
        title=f'Histograma de {hist_col}',
        opacity=0.75,
        template='plotly_white'
    )
    st.plotly_chart(fig_hist, use_container_width=True)

st.divider()

# =============================================================================
# 2. GRÁFICOS DE DISPERSIÓN
# =============================================================================
st.header('📈 Relación entre Variables (Dispersión)')

col_x, col_y, col_c = st.columns(3)
with col_x:
    scatter_x = st.selectbox('Eje X:', num_cols, index=num_cols.index('odometer') if 'odometer' in num_cols else 0)
with col_y:
    scatter_y = st.selectbox('Eje Y:', num_cols, index=num_cols.index('price') if 'price' in num_cols else 1)
with col_c:
    scatter_color = st.selectbox('Color (Categoría):', [None] + cat_cols, index=0)

# Botón para construir el gráfico de dispersión
if st.button('Construir Gráfico de Dispersión'):
    st.write(f'Relación entre **{scatter_x}** y **{scatter_y}**')
    fig_scat = px.scatter(
        data, 
        x=scatter_x, 
        y=scatter_y, 
        color=scatter_color,
        title=f'Dispersión: {scatter_x} vs {scatter_y}',
        opacity=0.6,
        template='plotly_white'
    )
    st.plotly_chart(fig_scat, use_container_width=True)

st.divider()

# =============================================================================
# 3. MATRIZ DE CORRELACIÓN (Desde tu EDA.ipynb)
# =============================================================================
st.header('🔗 Matriz de Correlación')

mostrar_corr = st.checkbox('Mostrar mapa de calor de correlaciones')

if mostrar_corr:
    # Lógica extraída de tu EDA para limpiar antes de correlacionar
    # Definimos columnas de interés por defecto, pero permitimos que use todas las numéricas
    cols_interes = ['price', 'model_year', 'cylinders', 'odometer', 'days_listed']
    # Filtramos solo las que existen realmente en el df cargado
    cols_reales = [c for c in cols_interes if c in data.columns]
    
    # Si no encuentra las columnas estándar, usa todas las numéricas disponibles
    if len(cols_reales) < 2:
        cols_reales = num_cols

    df_correlacion = data[cols_reales].dropna()
    correlacion = df_correlacion.corr()

    fig_corr = px.imshow(
        correlacion,
        text_auto=True,
        title='Mapa de Calor - Correlación de Variables',
        color_continuous_scale='RdBu_r', # Escala divergente (Rojo-Azul) buena para correlaciones
        aspect='auto',
        labels=dict(color="Coeficiente")
    )
    fig_corr.update_xaxes(side="bottom")
    st.plotly_chart(fig_corr, use_container_width=True)
    
    st.info('Nota: Se han eliminado las filas con valores nulos para calcular la correlación precisa, tal como se definió en el análisis EDA.')