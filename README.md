# ATIA: Almacén de datos del turismo internacional en Alicante

Proyecto de la asignatura Adquisición y Preparación de Datos (Universidad de Alicante, curso 2026-2027).

Se construye un almacén de datos en MySQL que integra la llegada de turistas internacionales a la provincia de Alicante con la oferta hotelera, el clima del país de origen y del destino y la situación económica de cada país emisor. El proceso ETL está desarrollado con Pentaho Data Integration.

## Preguntas de análisis

- ¿Influye la diferencia de temperatura entre el país de origen y Alicante en el número de turistas que llegan?
- ¿Viajan más a Alicante en temporada alta los turistas de países con mayor PIB per cápita?
- ¿Cómo evolucionan la ocupación hotelera y la oferta de plazas a lo largo del año y en el periodo de la COVID-19?

## Fuentes de datos

| Fuente | Contenido | Fichero |
|---|---|---|
| [INE - Frontur, turistas por país de residencia](https://www.ine.es/jaxiT3/Tabla.htm?t=52047) | Turistas, pernoctaciones y duración media por país y mes | `etl/hechos_bruto.csv` |
| [INE - Encuesta de Ocupación Hotelera](https://www.ine.es/jaxiT3/Tabla.htm?t=2066) | Establecimientos, plazas, ocupación y personal en Alicante | `etl/destino_bruto.csv` |
| [FMI - World Economic Outlook](https://www.imf.org/en/Publications/WEO) | PIB per cápita por país y año | `etl/dataset_..._IMF.RES_WEO_9.0.0.csv` |
| [PNUD - Human Development Reports](https://hdr.undp.org/data-center) | Índice de Desarrollo Humano por país y año | `etl/hdr-data(1).xlsx` |
| Datos climáticos mensuales | Temperatura media y precipitación por país y para Alicante | `etl/clima_europa_jul2019_dic2025.csv`, `etl/clima_alicante_bruto.csv` |
| [Wikidata - Alicante (Q11959)](https://www.wikidata.org/wiki/Q11959) | Coordenadas e identificador del destino | - |

El periodo analizado va de julio de 2019 a diciembre de 2025.

## Modelo de datos

Esquema en estrella con una tabla de hechos y cuatro dimensiones:

- `evento_visitas` (hechos): turistas, pernoctaciones, duración media y marca de dato faltante.
- `tiempo`: año, mes, trimestre, estación, temporada y fecha.
- `destino`: oferta hotelera de Alicante por mes, con marca de valor atípico y nivel de oferta.
- `paises`: código ISO3, PIB per cápita e IDH por año.
- `clima`: temperatura y precipitación por país y mes. Se usa dos veces desde la tabla de hechos (clima de origen y clima de destino).

El diseño lógico está en `diseno/` y el script de creación de tablas en `etl/crear_almacen_job.sql`.

## Estructura del repositorio

```
diseno/            Diagrama del diseño lógico (draw.io y PNG)
etl/               Transformaciones (.ktr), job (.kjb), script SQL y datos brutos y limpios
presentacion/      Presentación de la defensa (PDF y PowerPoint)
rdf/               Scripts de Python que generan las tripletas, CSV de entrada y
                   tripletas en Turtle con vocabulario schema.org
visualizaciones/   Script de Python y gráficas generadas
```

Las transformaciones y el job están en la misma carpeta que los datos porque las rutas se resuelven con `${Internal.Entry.Current.Directory}`.

## Requisitos

- Pentaho Data Integration 10.2 (Java 17)
- MySQL 8 y el conector `mysql-connector-j` 8.4.0 copiado en `data-integration/lib`
- Python 3 con `pandas` y `matplotlib`

## Ejecución

1. Crear en MySQL una base de datos vacía y una conexión en Pentaho que apunte a ella.
2. Abrir `etl/job_turismo_alicante.kjb` en Spoon y ejecutarlo. El job crea las tablas con `crear_almacen_job.sql`, ejecuta las transformaciones de limpieza y carga primero las dimensiones y después la tabla de hechos.
3. Para generar las gráficas:

```
cd visualizaciones
python visualizaciones.py
```

## Resultados de la carga

| Tabla | Filas |
|---|---|
| tiempo | 78 |
| destino | 78 |
| paises | 224 |
| clima | 2574 |
| evento_visitas | 2496 |

En la tabla de hechos hay 80 meses sin dato (secreto estadístico y ausencia de datos de Ucrania desde marzo de 2022). Se han dejado como nulos con `dato_faltante = 1` en lugar de imputarlos.

## Autores

- Raúl Uclés Lajara
- Vicente Pérez Pourtau
- Carlos Peñalver Mora

## Licencia

El código y la documentación se distribuyen bajo licencia MIT (ver `LICENSE`). Los datos de origen mantienen las condiciones de uso de sus respectivas fuentes.
