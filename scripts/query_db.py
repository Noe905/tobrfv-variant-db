#!/usr/bin/env python3
"""Consulta rápida de la base de datos de variantes de ToBRFV.

Ejemplos:
    python scripts/query_db.py --db data/tobrfv.db --position 680
    python scripts/query_db.py --db data/tobrfv.db --gene p126
    python scripts/query_db.py --db data/tobrfv.db --sample ERR3891481
    python scripts/query_db.py --db data/tobrfv.db --aa Y984H
    python scripts/query_db.py --db data/tobrfv.db --frecuentes 10
"""

import argparse
import sqlite3
import sys
from pathlib import Path

BASE = """
SELECT v.position, v.ref, v.alt, v.var_type, v.gene,
       v.effect_basic, v.aa_change, COUNT(c.sample_id) AS n_muestras
FROM variants v
JOIN calls c ON c.variant_id = v.variant_id
"""


def imprimir(filas, cabeceras):
    """Muestra los resultados en columnas alineadas."""
    if not filas:
        print("Sin resultados.")
        return
    anchos = [max(len(str(cab)), *(len(str(f[i])) for f in filas))
              for i, cab in enumerate(cabeceras)]
    linea = "  ".join(str(c).ljust(a) for c, a in zip(cabeceras, anchos))
    print(linea)
    print("  ".join("-" * a for a in anchos))
    for fila in filas:
        print("  ".join(str(v if v is not None else "").ljust(a)
                        for v, a in zip(fila, anchos)))
    print(f"\n{len(filas)} fila(s).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", required=True, type=Path)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--position", type=int, help="Posición exacta en el genoma")
    grupo.add_argument("--gene", help="Gen o región (p126, p183, MP, CP)")
    grupo.add_argument("--sample", help="Identificador de muestra")
    grupo.add_argument("--aa", help="Cambio de aminoácido, p. ej. Y984H")
    grupo.add_argument("--frecuentes", type=int, metavar="N",
                       help="Las N variantes presentes en más muestras")
    args = parser.parse_args()

    if not args.db.exists():
        print(f"ERROR: no existe {args.db}", file=sys.stderr)
        return 1

    con = sqlite3.connect(args.db)
    cur = con.cursor()

    if args.sample:
        sql = BASE + "WHERE c.sample_id = ? GROUP BY v.variant_id ORDER BY v.position"
        par = (args.sample,)
    elif args.position:
        sql = BASE + "WHERE v.position = ? GROUP BY v.variant_id"
        par = (args.position,)
    elif args.gene:
        sql = BASE + "WHERE v.gene LIKE ? GROUP BY v.variant_id ORDER BY v.position"
        par = (f"%{args.gene}%",)
    elif args.aa:
        sql = BASE + "WHERE v.aa_change LIKE ? GROUP BY v.variant_id ORDER BY v.position"
        par = (f"%{args.aa}%",)
    else:
        sql = BASE + "GROUP BY v.variant_id ORDER BY n_muestras DESC, v.position LIMIT ?"
        par = (args.frecuentes,)

    filas = cur.execute(sql, par).fetchall()
    cabeceras = [d[0] for d in cur.description]
    con.close()

    imprimir(filas, cabeceras)
    return 0


if __name__ == "__main__":
    sys.exit(main())
