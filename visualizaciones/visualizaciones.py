# Visualizaciones del proyecto: turismo internacional en Alicante
# Responden a las dos preguntas del apartado 1 de la memoria:
#   1) ¿Cómo influye el clima en el turismo?
#   2) ¿Existe una relación entre el PIB de los países de origen y la época del año?
#
# Lee los CSV limpios que generan las transformaciones de Pentaho (carpeta ../etl)
# y guarda dos imágenes PNG. Ejecutar desde la carpeta visualizaciones.
#
# Uso:  python visualizaciones.py
# Necesita: pip install pandas matplotlib

import pandas as pd
import matplotlib.pyplot as plt

DATOS = "../etl/"   # carpeta donde están los CSV limpios del ETL

# ---------------------------------------------------------------
# 1. Cargar los datos limpios
# ---------------------------------------------------------------
hechos = pd.read_csv(DATOS + "hechos_limpio.csv", sep=";")
clima = pd.read_csv(DATOS + "clima_completo.csv")
paises = pd.read_csv(DATOS + "paises_limpio.csv", decimal=",")   # este CSV usa coma decimal
tiempo = pd.read_csv(DATOS + "tiempo_limpio.csv", sep=";")

# Quitamos los meses sin dato (dato_faltante = 1): no tienen turistas
hechos = hechos[hechos["dato_faltante"] == 0]

# Usamos solo los años completos después del COVID (2022-2025),
# para que el cierre de 2020-2021 no distorsione las conclusiones
hechos = hechos[hechos["anio"] >= 2022]

# Ucrania no tiene datos desde marzo de 2022 (guerra), así que la dejamos fuera
hechos = hechos[hechos["iso3"] != "UKR"]

NOMBRES_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
               "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


# ---------------------------------------------------------------
# Gráfica 1: ¿cómo influye el clima en el turismo?
# Turistas medios de cada mes del año + temperatura media en Alicante
# y en los países de origen
# ---------------------------------------------------------------
# Turistas totales de cada mes, y luego la media de los 4 años para cada mes del año
turistas_mes = hechos.groupby(["anio", "mes"])["turistas"].sum().reset_index()
turistas_mes = turistas_mes.groupby("mes")["turistas"].mean()

# Temperatura media de Alicante (ISO3 = ESP) y de los países de origen, por mes del año
clima = clima[clima["anio"] >= 2022]
temp_alicante = clima[clima["ISO3"] == "ESP"].groupby("mes")["temp_media"].mean()
temp_origen = clima[clima["ISO3"] != "ESP"].groupby("mes")["temp_media"].mean()

fig, ax1 = plt.subplots(figsize=(10, 5.5))
ax1.bar(turistas_mes.index, turistas_mes.values / 1000, color="#9ecae1", label="Turistas (miles)")
ax1.set_xlabel("Mes")
ax1.set_ylabel("Turistas internacionales (miles)")
ax1.set_xticks(range(1, 13))
ax1.set_xticklabels(NOMBRES_MES)

# Segundo eje Y para las temperaturas
ax2 = ax1.twinx()
ax2.plot(temp_alicante.index, temp_alicante.values, color="#d62728", marker="o", label="Temperatura en Alicante")
ax2.plot(temp_origen.index, temp_origen.values, color="#1f77b4", marker="o", label="Temperatura media países de origen")
ax2.set_ylabel("Temperatura media (°C)")

# Juntar las leyendas de los dos ejes
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left")

plt.title("Turistas internacionales en Alicante y temperatura por mes (media 2022-2025)")
plt.tight_layout()
plt.savefig("grafica_clima_turismo.png", dpi=150)
plt.close()
print("Creada grafica_clima_turismo.png")


# ---------------------------------------------------------------
# Gráfica 2: ¿hay relación entre el PIB del país y la época en que viajan?
# Para cada país: PIB per cápita medio frente al % de sus turistas
# que vienen en temporada alta (junio-septiembre)
# ---------------------------------------------------------------
# Añadir la temporada (alta/baja) de cada mes desde la tabla tiempo
datos = hechos.merge(tiempo[["anio", "mes", "temporada"]], on=["anio", "mes"])

total = datos.groupby("iso3")["turistas"].sum()
alta = datos[datos["temporada"] == "alta"].groupby("iso3")["turistas"].sum()
porcentaje_alta = (alta / total * 100).rename("pct_alta")

pib = paises[paises["year"] >= 2022].groupby("iso3")["pib"].mean().rename("pib")

tabla = pd.concat([pib, porcentaje_alta], axis=1).dropna()
correlacion = tabla["pib"].corr(tabla["pct_alta"])

plt.figure(figsize=(10, 6))
plt.scatter(tabla["pib"] / 1000, tabla["pct_alta"], color="#2ca02c")
for iso3, fila in tabla.iterrows():
    plt.annotate(iso3, (fila["pib"] / 1000, fila["pct_alta"]),
                 textcoords="offset points", xytext=(4, 4), fontsize=8)

plt.xlabel("PIB per cápita medio 2022-2025 (miles de dólares)")
plt.ylabel("% de turistas que viajan en temporada alta (jun-sep)")
plt.title(f"PIB del país de origen y época del año en que viajan (correlación = {correlacion:.2f})")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("grafica_pib_temporada.png", dpi=150)
plt.close()
print("Creada grafica_pib_temporada.png")
