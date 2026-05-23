import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.title("Análisis de Mortalidad en Colombia 2019")

# Cargar datos
df_mortalidad = pd.read_excel("data/Anexo1.NoFetal2019_CE_15-03-23 (1) (1).xlsx")
df_divipola = pd.read_excel("data/Divipola_CE_ (2).xlsx")
df_codigos = pd.read_excel("data/Anexo2.CodigosDeMuerte_CE_15-03-23 (1).xlsx")

# Limpiar columnas
df_mortalidad.columns = df_mortalidad.columns.str.upper().str.replace(" ", "_")
df_mortalidad.dropna(subset=["COD_MUERTE"], inplace=True)

# Selección de departamento
departamento = st.selectbox("Selecciona un departamento", df_divipola['DEPARTAMENTO'].unique())
cod_dept = df_divipola[df_divipola['DEPARTAMENTO']==departamento]['COD_DEPARTAMENTO'].values[0]
df_filtrado = df_mortalidad[df_mortalidad['COD_DEPARTAMENTO']==cod_dept]

# Indicadores
st.subheader("Indicadores Generales")
total_muertes = df_filtrado.shape[0]
st.metric("Total de muertes", total_muertes)

# Gráfico de barras por sexo
muertes_sexo = df_filtrado['SEXO'].value_counts().rename({1:'Hombres',2:'Mujeres'})
fig_sexo = px.bar(muertes_sexo, x=muertes_sexo.index, y=muertes_sexo.values, title="Distribución de muertes por sexo")
st.plotly_chart(fig_sexo)

# Gráfico de barras por grupo de edad
muertes_edad = df_filtrado['GRUPO_EDAD1'].value_counts().sort_index()
fig_edad = px.bar(muertes_edad, x=muertes_edad.index, y=muertes_edad.values, title="Distribución de muertes por grupo de edad")
st.plotly_chart(fig_edad)

# Selección de municipio
municipio = st.selectbox("Selecciona un municipio", df_divipola[df_divipola['COD_DEPARTAMENTO']==cod_dept]['MUNICIPIO'].unique())
cod_muni = df_divipola[(df_divipola['DEPARTAMENTO']==departamento)&(df_divipola['MUNICIPIO']==municipio)]['COD_MUNICIPIO'].values[0]
df_muni = df_filtrado[df_filtrado['COD_MUNICIPIO']==cod_muni]

# Gráfico de líneas: muertes por mes
fig_mes = px.line(df_muni.groupby('MES')['COD_MUERTE'].count().reset_index(), x='MES', y='COD_MUERTE',
                  title=f'Muertes por mes en {municipio}')
st.plotly_chart(fig_mes)

# Pie chart: principales causas de muerte
causas_top = df_muni['COD_MUERTE'].value_counts().head(10).reset_index()
causas_top.columns = ['COD_MUERTE','Cantidad']
fig_causas_pie = px.pie(causas_top, names='COD_MUERTE', values='Cantidad', title=f'Top 10 causas de muerte en {municipio}')
st.plotly_chart(fig_causas_pie)

# Heatmap de muertes por mes y causa
tabla_heat = df_muni.groupby(['MES','COD_MUERTE'])['COD_MUERTE'].count().unstack(fill_value=0)
fig_heat = go.Figure(data=go.Heatmap(z=tabla_heat.values, x=tabla_heat.columns, y=tabla_heat.index, colorscale='Viridis'))
fig_heat.update_layout(title=f'Heatmap muertes por mes y causa en {municipio}', xaxis_title='Causa', yaxis_title='Mes')
st.plotly_chart(fig_heat)