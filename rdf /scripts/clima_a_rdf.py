"""
Transforma el CSV de clima (ISO3, anio, mes, temp_media, precipitacion_mm, ...) a RDF
usando Schema.org y enlazando países y medidas con sus entidades de Wikidata
mediante schema:sameAs.

Modelo: cada fila del CSV se descompone en dos schema:Observation,
una para la temperatura media y otra para la precipitación (país, mes, año, medida).

"""

import csv
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, XSD
from pathlib import Path
# Configuración
domain = 'https://example.org/'

base = Path(__file__).resolve().parent.parent   

csv_file = base / 'csv' / 'clima_completo.csv'
output_file = base / 'schema' / 'clima_schema.ttl'


# Namespaces y grafo
g = Graph()

schema = Namespace("https://schema.org/")
g.bind("schema", schema)

wd = Namespace("http://www.wikidata.org/entity/")
g.bind("wd", wd)

g.bind("xsd", XSD)


# Diccionario: string del CSV (columna ISO3) -> código del país en Wikidata

paises = {
    'AUT': 'Q40',    # Austria
    'BEL': 'Q31',    # Bélgica
    'BGR': 'Q219',   # Bulgaria
    'CHE': 'Q39',    # Suiza
    'CZE': 'Q213',   # Chequia
    'DEU': 'Q183',   # Alemania
    'DNK': 'Q35',    # Dinamarca
    'EST': 'Q191',   # Estonia
    'FIN': 'Q33',    # Finlandia
    'FRA': 'Q142',   # Francia
    'GBR': 'Q145',   # Reino Unido
    'GEO': 'Q230',   # Georgia
    'GRC': 'Q41',    # Grecia
    'HRV': 'Q224',   # Croacia
    'HUN': 'Q28',    # Hungría
    'IRL': 'Q27',    # Irlanda
    'ISL': 'Q189',   # Islandia
    'ITA': 'Q38',    # Italia
    'LTU': 'Q37',    # Lituania
    'LUX': 'Q32',    # Luxemburgo
    'LVA': 'Q211',   # Letonia
    'NLD': 'Q55',    # Países Bajos
    'NOR': 'Q20',    # Noruega
    'POL': 'Q36',    # Polonia
    'PRT': 'Q45',    # Portugal
    'ROU': 'Q218',   # Rumanía
    'RUS': 'Q159',   # Rusia
    'SRB': 'Q403',   # Serbia
    'SVK': 'Q214',   # Eslovaquia
    'SVN': 'Q215',   # Eslovenia
    'SWE': 'Q34',    # Suecia
    'UKR': 'Q212',   # Ucrania
    'ESP': 'Q11959'  # Alicante 
}

# Diccionario: columna numérica del CSV -> código de la entidad en Wikidata
medidas = {
    'temp_media': 'Q11466',        # temperature
    'precipitacion_mm': 'Q25257',  # precipitation
}

# Cada medida se define una sola vez como valor de schema:measurementQualifier
# (el tipo esperado por esa propiedad en Schema.org es Enumeration)
for columna in medidas:
    qualifier = URIRef(domain + 'measure/' + columna)
    g.add((qualifier, RDF.type, schema.Enumeration))
    g.add((qualifier, schema.identifier, Literal(columna)))


def toDecimal(text):
    """Convierte el texto del CSV (admite coma o punto decimal) en un literal xsd:decimal"""
    return Literal(text.strip().replace(',', '.'), datatype=XSD.decimal)


# Lectura del CSV
with open(csv_file, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))


for row in rows:
    iso3 = row['ISO3'].strip()
    year = row['anio'].strip()
    month = row['mes'].strip().zfill(2)   # '7' -> '07'

    # País: URI propia + enlace a Wikidata con sameAs
    country = URIRef(domain + 'country/' + iso3)
    g.add((country, RDF.type, schema.Country))
    g.add((country, schema.identifier, Literal(iso3)))
    g.add((country, schema.sameAs, wd[paises[iso3]]))

    # Observation: temp_media y precipitacion_mm cuelgan directamente de schema:Observation
    for columna in medidas:
        observation = URIRef(domain + 'observation/' + iso3 + '-' + year + '-' + month + '-' + columna)
        g.add((observation, RDF.type, schema.Observation))
        g.add((observation, schema.observationAbout, country))
        g.add((observation, schema.observationDate, Literal(year + '-' + month)))   # string 'AAAA-MM'
        g.add((observation, schema.measurementQualifier, URIRef(domain + 'measure/' + columna)))
        g.add((observation, schema.value, toDecimal(row[columna])))
        g.add((observation, schema.sameAs, wd[medidas[columna]]))

# Guardar el grafo en formato Turtle
g.serialize(destination=output_file, format='turtle')