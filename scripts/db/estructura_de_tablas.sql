-- Describe las tablas indicadas en :'tablas' (separadas por comas) del esquema pedidos, una línea por
-- columna, restricción, llave foránea, índice, disparador y comentario, en un orden estable.
-- Lo usa comparar_con_d07.sh para comparar la base de las migraciones con la de los scripts del D07.
SET search_path = pedidos, public;
WITH tablas AS (SELECT unnest(string_to_array(:'tablas', ',')) AS nombre)
SELECT 'columna      ' || c.table_name || '.' || c.column_name || '  ' || c.data_type
       || coalesce('(' || c.character_maximum_length || ')', '')
       || '  nulo=' || c.is_nullable || '  defecto=' || coalesce(c.column_default, '-') || '  identidad=' || c.is_identity
  FROM information_schema.columns c JOIN tablas t ON t.nombre = c.table_name
 WHERE c.table_schema = 'pedidos'
UNION ALL
SELECT 'restriccion  ' || conrelid::regclass || '  ' || conname || '  ' || pg_get_constraintdef(oid)
  FROM pg_constraint WHERE contype IN ('c', 'u', 'p') AND conrelid::regclass::text IN (SELECT nombre FROM tablas)
UNION ALL
SELECT 'llave        ' || conrelid::regclass || '('
       || (SELECT string_agg(attname, ',') FROM pg_attribute WHERE attrelid = conrelid AND attnum = ANY (conkey))
       || ') -> ' || confrelid::regclass
  FROM pg_constraint WHERE contype = 'f' AND conrelid::regclass::text IN (SELECT nombre FROM tablas)
UNION ALL
SELECT 'indice       ' || indexname || '  ' || regexp_replace(indexdef, '^CREATE (UNIQUE )?INDEX \S+ ON \S+ ', '\1')
  FROM pg_indexes WHERE schemaname = 'pedidos' AND tablename IN (SELECT nombre FROM tablas)
UNION ALL
SELECT 'disparador   ' || tgrelid::regclass || '  ' || tgname
  FROM pg_trigger WHERE NOT tgisinternal AND tgrelid::regclass::text IN (SELECT nombre FROM tablas)
UNION ALL
SELECT 'comentario   ' || c.relname || '  ' || coalesce(obj_description(c.oid, 'pg_class'), '-')
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'pedidos' AND c.relkind = 'r' AND c.relname IN (SELECT nombre FROM tablas)
UNION ALL
SELECT 'comentario   ' || a.attrelid::regclass || '.' || a.attname || '  ' || coalesce(col_description(a.attrelid, a.attnum), '-')
  FROM pg_attribute a
 WHERE a.attrelid::regclass::text IN (SELECT nombre FROM tablas) AND a.attnum > 0 AND NOT a.attisdropped
ORDER BY 1;
