-- Consultas de ejemplo para tobrfv-variant-db
-- Uso:  sqlite3 data/tobrfv.db < sql/queries.sql
--       o copiar una consulta suelta en  sqlite3 data/tobrfv.db

-- 1. Variantes más frecuentes: en cuántas muestras aparece cada una
SELECT v.position, v.ref, v.alt, v.gene, v.effect_basic, v.aa_change,
       COUNT(c.sample_id) AS n_muestras
FROM variants v
JOIN calls c ON c.variant_id = v.variant_id
GROUP BY v.variant_id
ORDER BY n_muestras DESC, v.position
LIMIT 20;

-- 2. Variantes no sinónimas agrupadas por gen o región
SELECT v.gene, COUNT(DISTINCT v.variant_id) AS n_variantes
FROM variants v
WHERE v.effect_basic LIKE '%nonsynonymous%'
GROUP BY v.gene
ORDER BY n_variantes DESC;

-- 3. Muestras que comparten un cambio de aminoácido concreto
--    (cambiar 'Y984H' por el que interese)
SELECT s.sample_id, s.country, s.collection_date, v.position, v.aa_change
FROM calls c
JOIN variants v ON v.variant_id = c.variant_id
JOIN samples  s ON s.sample_id  = c.sample_id
WHERE v.aa_change LIKE '%Y984H%'
ORDER BY s.country, s.collection_date;

-- 4. Número de variantes distintas por BioProject
SELECT s.bioproject,
       COUNT(DISTINCT s.sample_id)  AS n_muestras,
       COUNT(DISTINCT c.variant_id) AS n_variantes
FROM samples s
LEFT JOIN calls c ON c.sample_id = s.sample_id
GROUP BY s.bioproject
ORDER BY n_variantes DESC;

-- 5. Variantes por país
SELECT s.country,
       COUNT(DISTINCT s.sample_id)  AS n_muestras,
       COUNT(DISTINCT c.variant_id) AS n_variantes
FROM samples s
LEFT JOIN calls c ON c.sample_id = s.sample_id
GROUP BY s.country
ORDER BY n_variantes DESC;

-- 6. Reparto por tipo molecular y efecto
SELECT var_type, effect_basic, COUNT(*) AS n
FROM variants
GROUP BY var_type, effect_basic
ORDER BY n DESC;

-- 7. Muestras con más variantes detectadas
SELECT s.sample_id, s.country, COUNT(c.variant_id) AS n_variantes,
       ROUND(AVG(c.depth), 1) AS profundidad_media
FROM samples s
JOIN calls c ON c.sample_id = s.sample_id
GROUP BY s.sample_id
ORDER BY n_variantes DESC
LIMIT 20;

-- 8. Variantes en una ventana del genoma (p. ej. la región de la MP)
SELECT position, ref, alt, gene, effect_basic, aa_change
FROM variants
WHERE position BETWEEN 4900 AND 5700
ORDER BY position;
