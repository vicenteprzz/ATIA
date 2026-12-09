SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS evento_visitas, clima, paises, destino, tiempo;
SET FOREIGN_KEY_CHECKS = 1;
CREATE TABLE tiempo (
  id_tiempo INT AUTO_INCREMENT PRIMARY KEY,
  anio INT NOT NULL,
  mes INT NOT NULL,
  trimestre INT,
  nombre_mes VARCHAR(15),
  estacion VARCHAR(10),
  temporada VARCHAR(5),
  temporada_alta TINYINT,
  temporada_baja TINYINT,
  fecha DATE,
  UNIQUE (anio, mes)
);

CREATE TABLE destino (
  id_destino INT AUTO_INCREMENT PRIMARY KEY,
  anio INT NOT NULL,
  mes INT NOT NULL,
  establecimientos INT,
  plazas INT,
  ocupacion DECIMAL(5,2),
  personal INT,
  plazas_por_establecimiento DECIMAL(8,2),
  es_atipico VARCHAR(2),
  nivel_oferta VARCHAR(10),
  destino VARCHAR(50),
  latitud DECIMAL(9,6),
  longitud DECIMAL(9,6),
  wikidata_id VARCHAR(20),
  UNIQUE (anio, mes)
);

CREATE TABLE paises (
  id_pais INT AUTO_INCREMENT PRIMARY KEY,
  iso3 CHAR(3) NOT NULL,
  anio INT NOT NULL,
  pib DECIMAL(12,3),
  hdi DECIMAL(4,3),
  UNIQUE (iso3, anio)
);

CREATE TABLE clima (
  id_clima INT AUTO_INCREMENT PRIMARY KEY,
  iso3 CHAR(3) NOT NULL,
  anio INT NOT NULL,
  mes INT NOT NULL,
  temp_media DECIMAL(4,1),
  precipitacion_mm DECIMAL(6,1),
  frio TINYINT,
  templado TINYINT,
  calido TINYINT,
  UNIQUE (iso3, anio, mes)
);

CREATE TABLE evento_visitas (
  id_evento INT AUTO_INCREMENT PRIMARY KEY,
  id_tiempo INT NOT NULL,
  id_destino INT NOT NULL,
  id_pais_origen INT NOT NULL,
  id_clima_origen INT NOT NULL,
  id_clima_destino INT NOT NULL,
  turistas INT NULL,
  pernoctaciones INT NULL,
  duracion_media DECIMAL(4,1) NULL,
  dato_faltante TINYINT NOT NULL,
  FOREIGN KEY (id_tiempo) REFERENCES tiempo(id_tiempo),
  FOREIGN KEY (id_destino) REFERENCES destino(id_destino),
  FOREIGN KEY (id_pais_origen) REFERENCES paises(id_pais),
  FOREIGN KEY (id_clima_origen) REFERENCES clima(id_clima),
  FOREIGN KEY (id_clima_destino) REFERENCES clima(id_clima)
);
