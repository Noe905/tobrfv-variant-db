# tobrfv-variant-db

Base de datos SQLite para explorar las variantes genómicas del virus del fruto
marrón rugoso del tomate (ToBRFV), obtenidas a partir de un pipeline Snakemake
sobre 297 muestras Illumina (referencia NC_028478.1).

## Estado

En construcción. Proyecto de aprendizaje de SQL y diseño de bases de datos
aplicado a datos genómicos reales.

## Estructura prevista

- `data/example/` — subconjunto pequeño de datos para poder probar el proyecto
- `scripts/` — carga de datos y consultas desde Python
- `sql/` — esquema de la base de datos y consultas de ejemplo

## Autora

Noelia Viñolo Rivera — Ingeniera Agrícola | MSc Bioinformática

## Registro de avances

- 2026-12-05: estructura inicial del repositorio y README.
- Próximo paso: diseñar el esquema (samples, variants, calls) a partir de config/samples_master.tsv y la salida de annotate_variants.py
