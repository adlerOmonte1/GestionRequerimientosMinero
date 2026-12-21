// Producción: la API se sirve desde el mismo origen que la aplicación (nginx, D06 §10), así que la
// dirección es relativa. Es el archivo por defecto; desarrollo lo reemplaza con `fileReplacements`.
export const environment = {
  production: true,
  nombreEntorno: 'production',
  apiUrl: '/api/v1',
};
