// Desarrollo local. apiUrl relativa: la resuelve proxy.conf.json contra el contenedor `api`, así el
// navegador ve un solo origen, la cookie de sesión viaja sola y CORS no interviene (ADR-09).
export const environment = {
  production: false,
  nombreEntorno: 'development',
  apiUrl: '/api/v1',
};
