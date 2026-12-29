/** Los filtros de la búsqueda (CU-09.3): todos los que llegan deben cumplirse (CA3.1). */
export interface FiltroBusqueda {
  buscar: string;
  desde: string;
  hasta: string;
}

/** Las listas que se pueden exportar a Excel (CU-10.3). */
export type RecursoExportable = 'pedidos' | 'despachos' | 'ordenes';
