import streamlit as st
import pandas as pd
import plotly.express as px

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Dashboard del Entrenador", page_icon="💪", layout="wide")
st.title("💪 Panel de Progreso de Clientes")

# --- 1. ENLACES DE GOOGLE SHEETS ---
URL_PERFILES = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTnwRMw1ukCtn4TSMuaKTINA578HYto0ujQO8QgYiNwLyzlLs2VanjWkP28FWilesEN5xONHOYJKrxO/pub?gid=1055461201&single=true&output=csv"
URL_EVALUACIONES = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTnwRMw1ukCtn4TSMuaKTINA578HYto0ujQO8QgYiNwLyzlLs2VanjWkP28FWilesEN5xONHOYJKrxO/pub?gid=0&single=true&output=csv"

# --- 2. CARGAR LOS DATOS DESDE LA NUBE ---
@st.cache_data(ttl=60)
def cargar_datos():
    df_perfiles = pd.read_csv(URL_PERFILES)
    df_evaluaciones = pd.read_csv(URL_EVALUACIONES)
    df_evaluaciones['Fecha'] = pd.to_datetime(df_evaluaciones['Fecha'], format='mixed', dayfirst=True)
    return df_perfiles, df_evaluaciones

try:
    df_perfiles, df_evaluaciones = cargar_datos()
    
    # --- 3. INTERFAZ: SELECCIÓN DE CLIENTE ---
    lista_clientes = df_perfiles['Nombre_Cliente'].dropna().unique()
    
    if len(lista_clientes) == 0:
        st.warning("⚠️ No hay clientes en la hoja de PERFILES todavía.")
    else:
        cliente_seleccionado = st.selectbox("👤 Selecciona un cliente:", lista_clientes)
        
        # Filtrar datos de este cliente específico
        perfil_cliente = df_perfiles[df_perfiles['Nombre_Cliente'] == cliente_seleccionado].iloc[0]
        evaluaciones_cliente = df_evaluaciones[df_evaluaciones['Nombre_Cliente'] == cliente_seleccionado].sort_values(by='Fecha')
        
        # --- 4. MÉTRICAS Y CÁLCULOS ---
        st.markdown(f"### Objetivo Principal: {perfil_cliente['Objetivo']}")
        
        peso_inicial = perfil_cliente['Peso_Inicial']
        grasa_inicial = perfil_cliente['Grasa_Inicial']
        
        if evaluaciones_cliente.empty:
            st.info(f"Aún no hay evaluaciones registradas para {cliente_seleccionado}.")
        else:
            peso_actual = evaluaciones_cliente.iloc[-1]['Peso_kg']
            grasa_actual = evaluaciones_cliente.iloc[-1]['Grasa_pct']
            
            cambio_peso = peso_actual - peso_inicial
            cambio_grasa = grasa_actual - grasa_inicial
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Peso Actual", f"{peso_actual} kg", f"{cambio_peso:.1f} kg desde el inicio", delta_color="inverse")
            with col2:
                st.metric("Grasa Corporal", f"{grasa_actual} %", f"{cambio_grasa:.1f} % desde el inicio", delta_color="inverse")
                
            # --- 5. GRÁFICAS AUTOMÁTICAS ---
            st.subheader(f"📈 Evolución de {cliente_seleccionado}")
            col_grafica1, col_grafica2 = st.columns(2)
            
            with col_grafica1:
                fig_peso = px.line(evaluaciones_cliente, x='Fecha', y='Peso_kg', title='Evolución del Peso (kg)', markers=True)
                fig_peso.update_traces(line_color='#1E90FF')
                st.plotly_chart(fig_peso, use_container_width=True)
                
            with col_grafica2:
                fig_grasa = px.line(evaluaciones_cliente, x='Fecha', y='Grasa_pct', title='Evolución de Grasa Corporal (%)', markers=True)
                fig_grasa.update_traces(line_color='#FF4500')
                st.plotly_chart(fig_grasa, use_container_width=True)
                
            # --- 6. TABLA DE HISTORIAL ---
            with st.expander("Ver historial completo de medidas"):
                st.dataframe(evaluaciones_cliente[['Fecha', 'Peso_kg', 'Grasa_pct', 'Masa_Muscular_kg', 'Cintura_cm', 'Agua_pct']])

except Exception as e:
    st.error(f"Hubo un error al leer los datos. Error: {e}")
