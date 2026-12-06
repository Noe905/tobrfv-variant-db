#!/usr/bin/env python3
"""Carga una tabla de variantes anotadas de ToBRFV en una base de datos SQLite.

Uso:
    python scripts/load_db.py \
        --variants data/example/variants_annotated_example.tsv \
        --db data/tobrfv.db
"""

import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

COLUMNAS_ESPERADAS = [
    "sample", "bioproject", "run", "biosample", "platform", "country",
    "collection_date", "chrom", "position", "ref", "alt", "qual", "filter",
    "feature_id", "gene", "feature_type", "effect_basic", "aa_change", "info",
]

PATRON_DP = re.compile(r"(?:^|;)DP=(\d+)")


def tipo_variante(ref: str, alt: str) -> str:
    """Clasifica la variante comparando longitudes de ref y alt."""
    if len(ref) == 1 and len(alt) == 1:
        return "SNV"
    if len(alt) > len(ref):
        return "insertion"
    if len(alt) < len(ref):
        return "deletion"
    return "complex"


def profundidad(info: str):
    """Extrae el valor DP= del campo INFO del VCF."""
    encontrado = PATRON_DP.search(info or "")
    return int(encontrado.group(1)) if encontrado else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variants", required=True, type=Path,
                        help="TSV de variantes anotadas")
    parser.add_argument("--schema", default=Path("sql/schema.sql"), type=Path,
                        help="Archivo con el esquema SQL")
    parser.add_argument("--db", required=True, type=Path,
                        help="Base de datos SQLite de salida")
    parser.add_argument("--overwrite", action="store_true",
                        help="Borra la base de datos si ya existe")
    args = parser.parse_args()

    # --- Comprobaciones previas ---
    for ruta in (args.variants, args.schema):
        if not ruta.exists():
            print(f"ERROR: no existe {ruta}", file=sys.stderr)
            return 1

    if args.db.exists():
        if args.overwrite:
            args.db.unlink()
        else:
            print(f"ERROR: {args.db} ya existe. Usa --overwrite.", file=sys.stderr)
            return 1

    args.db.parent.mkdir(parents=True, exist_ok=True)

    # --- Crear la base de datos ---
    con = sqlite3.connect(args.db)
    con.executescript(args.schema.read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = ON")
    cur = con.cursor()

    # --- Leer el TSV ---
    with args.variants.open(newline="", encoding="utf-8") as fh:
        lector = csv.DictReader(fh, delimiter="\t")

        faltan = [c for c in COLUMNAS_ESPERADAS if c not in (lector.fieldnames or [])]
        if faltan:
            print(f"ERROR: faltan columnas: {', '.join(faltan)}", file=sys.stderr)
            return 1

        filas_leidas = 0
        descartadas = 0
        muestras = {}
        variantes = {}
        llamadas = []

        for fila in lector:
            filas_leidas += 1

            # Validación: sin estos campos la fila no sirve
            if not fila["sample"] or not fila["position"] or not fila["ref"] or not fila["alt"]:
                descartadas += 1
                continue
            try:
                pos = int(fila["position"])
            except ValueError:
                descartadas += 1
                continue

            muestras[fila["sample"]] = (
                fila["sample"], fila["bioproject"], fila["run"], fila["biosample"],
                fila["platform"], fila["country"], fila["collection_date"],
            )

            clave = (fila["chrom"], pos, fila["ref"], fila["alt"])
            variantes[clave] = (
                fila["chrom"], pos, fila["ref"], fila["alt"],
                tipo_variante(fila["ref"], fila["alt"]),
                fila["feature_id"], fila["gene"], fila["feature_type"],
                fila["effect_basic"], fila["aa_change"],
            )

            try:
                qual = float(fila["qual"]) if fila["qual"] else None
            except ValueError:
                qual = None

            llamadas.append((fila["sample"], clave, qual, fila["filter"],
                             profundidad(fila["info"]), fila["info"]))

    # --- Insertar muestras y variantes ---
    cur.executemany(
        "INSERT OR IGNORE INTO samples "
        "(sample_id, bioproject, run, biosample, platform, country, collection_date) "
        "VALUES (?,?,?,?,?,?,?)", muestras.values())

    cur.executemany(
        "INSERT OR IGNORE INTO variants "
        "(chrom, position, ref, alt, var_type, feature_id, gene, feature_type, "
        " effect_basic, aa_change) VALUES (?,?,?,?,?,?,?,?,?,?)", variantes.values())

    # --- Mapa clave de variante -> variant_id asignado por SQLite ---
    cur.execute("SELECT variant_id, chrom, position, ref, alt FROM variants")
    ids = {(c, p, r, a): vid for vid, c, p, r, a in cur.fetchall()}

    filas_calls = [(s, ids[clave], q, f, d, i) for s, clave, q, f, d, i in llamadas]
    cur.executemany(
        "INSERT OR IGNORE INTO calls "
        "(sample_id, variant_id, qual, filter, depth, info) VALUES (?,?,?,?,?,?)",
        filas_calls)

    con.commit()

    # --- Validación final ---
    huerfanas = cur.execute("PRAGMA foreign_key_check").fetchall()
    n_samples = cur.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
    n_variants = cur.execute("SELECT COUNT(*) FROM variants").fetchone()[0]
    n_calls = cur.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
    con.close()

    print(f"Filas leídas:        {filas_leidas}")
    print(f"Filas descartadas:   {descartadas}")
    print(f"Muestras cargadas:   {n_samples}")
    print(f"Variantes únicas:    {n_variants}")
    print(f"Llamadas (calls):    {n_calls}")
    print(f"Filas huérfanas:     {len(huerfanas)}")
    print(f"Base de datos:       {args.db}")

    return 1 if huerfanas else 0


if __name__ == "__main__":
    sys.exit(main())
