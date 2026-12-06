# tobrfv-variant-db

Base de datos SQLite para explorar las variantes genómicas del virus del fruto
marrón rugoso del tomate (ToBRFV, referencia NC_028478.1).

Convierte la tabla plana de variantes anotadas que produce el pipeline
[tobrfv-variant-atlas](https://github.com/Noe905/tobrfv-variant-atlas) en un
modelo relacional consultable con SQL.

## Motivación

La salida del pipeline es un TSV donde cada fila mezcla datos de la muestra,
de la variante y del hallazgo concreto. Eso repite los metadatos de cada
muestra en todas sus variantes y obliga a reescribir código para cada pregunta
nueva. Este repositorio normaliza esos datos en tres tablas y deja las
preguntas frecuentes resueltas como consultas SQL.

## Modelo de datos

| Tabla | Una fila por | Contenido |
|---|---|---|
| `samples` | muestra | bioproject, run, biosample, platform, country, collection_date |
| `variants` | variante única | chrom, position, ref, alt, var_type, gene, effect_basic, aa_change |
| `calls` | variante encontrada en una muestra | qual, filter, depth, info |

La anotación funcional depende solo de la variante, así que vive en `variants`
y se escribe una vez. La calidad y la profundidad dependen de la pareja
muestra-variante, así que viven en `calls`, que resuelve la relación de muchos
a muchos entre muestras y variantes.

Restricciones: `UNIQUE (chrom, position, ref, alt)` garantiza variantes únicas;
`UNIQUE (sample_id, variant_id)` evita duplicados al recargar; las claves
foráneas impiden filas huérfanas.

## Requisitos

- Python 3.8 o superior (solo biblioteca estándar)
- sqlite3 en línea de comandos, opcional, para lanzar sql/queries.sql

## Uso

Cargar la base de datos:

    python scripts/load_db.py \
      --variants data/example/variants_annotated_example.tsv \
      --db data/tobrfv.db --overwrite

Salida:

    Filas leídas:        16
    Filas descartadas:   0
    Muestras cargadas:   1
    Variantes únicas:    16
    Llamadas (calls):    16
    Filas huérfanas:     0

Consultar por gen:

    python scripts/query_db.py --db data/tobrfv.db --gene p126

    position  ref  alt  var_type  gene       effect_basic       aa_change
    --------  ---  ---  --------  ---------  -----------------  ---------------------
    680       T    C    SNV       p126;p183  synonymous_snv     p126:L202L;p183:L202L
    3026      T    C    SNV       p126;p183  nonsynonymous_snv  p126:Y984H;p183:Y984H

Otras búsquedas: `--position 3026`, `--sample ERR3891481`, `--aa Y984H`,
`--frecuentes 10`.

Lanzar todas las consultas de ejemplo:

    sqlite3 -header -column data/tobrfv.db < sql/queries.sql

## Consultas incluidas

1. Variantes más frecuentes
2. Variantes no sinónimas por gen o región
3. Muestras que comparten un cambio de aminoácido concreto
4. Variantes por BioProject
5. Variantes por país
6. Reparto por tipo molecular y efecto
7. Muestras con más variantes y profundidad media
8. Variantes dentro de una ventana del genoma

## Datos

`data/example/` contiene una muestra real (ERR3891481, PRJEB36528, Países Bajos,
2020) con 16 variantes. Los datos completos (297 muestras Illumina) se regeneran
con el pipeline `tobrfv-variant-atlas`; los archivos pesados (VCF, BAM, FASTQ)
no se versionan aquí.

## Estructura

    data/example/   muestra de ejemplo
    scripts/        load_db.py (carga) y query_db.py (consulta)
    sql/            schema.sql (esquema) y queries.sql (consultas)

## Registro de avances

- 2026-12-05: estructura inicial del repositorio y README.
- 2026-12-06: esquema relacional, cargador, consultas y buscador CLI.

## Autora

Noelia Viñolo Rivera — Ingeniera Agrícola | MSc Bioinformática
