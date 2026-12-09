"""
Transforma el CSV de países (iso3, year, pib, hdi) a RDF usando Schema.org
y enlazando países y medidas con sus entidades de Wikidata mediante schema:sameAs.

Modelo: una schema:Observation por país, año y medida (pib / hdi).

"""

import csv
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, XSD
from pathlib import Path

# Configuración
domain = 'https://example.org/'

base = Path(__file__).resolve().parent.parent 

csv_file = base / 'csv' / 'paises_limpio.csv'
output_file = base / 'schema' / 'paises_schema.ttl'


# Namespaces y grafo
g = Graph()

schema = Namespace("https://schema.org/")
g.bind("schema", schema)

wd = Namespace("http://www.wikidata.org/entity/")
g.bind("wd", wd)

g.bind("xsd", XSD)


# Diccionario: string del CSV (columna iso3) -> código del país en Wikidata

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
}

# Diccionario: columna numérica del CSV -> código de la entidad en Wikidata
medidas = {
    'pib': 'Q12638',   
    'hdi': 'Q38994',  
}

# Cada medida se define una sola vez como valor de schema:measurementQualifier
# (el tipo esperado por esa propiedad en Schema.org es Enumeration)
for columna in medidas:
    qualifier = URIRef(domain + 'measure/' + columna)
    g.add((qualifier, RDF.type, schema.Enumeration))
    g.add((qualifier, schema.identifier, Literal(columna)))


def toDecimal(text):
    """Convierte '50010,449' (coma decimal) en un literal xsd:decimal 50010.449"""
    return Literal(text.strip().replace(',', '.'), datatype=XSD.decimal)


# Lectura del CSV
with open(csv_file, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))


for row in rows:
    iso3 = row['iso3'].strip()
    year = row['year'].strip()


    # País: URI propia + enlace a Wikidata con sameAs
    country = URIRef(domain + 'country/' + iso3)
    g.add((country, RDF.type, schema.Country))
    g.add((country, schema.identifier, Literal(iso3)))
    g.add((country, schema.sameAs, wd[paises[iso3]]))

    # Observation: pib y hdi cuelgan directamente de schema:Observation
    for columna in medidas:
        observation = URIRef(domain + 'observation/' + iso3 + '-' + year + '-' + columna)
        g.add((observation, RDF.type, schema.Observation))
        g.add((observation, schema.observationAbout, country))
        g.add((observation, schema.observationDate, Literal(year, datatype=XSD.gYear)))
        g.add((observation, schema.measurementQualifier, URIRef(domain + 'measure/' + columna)))
        g.add((observation, schema.value, toDecimal(row[columna])))
        g.add((observation, schema.sameAs, wd[medidas[columna]]))

# Guardar el grafo en formato Turtle
g.serialize(destination=output_file, format='turtle')

