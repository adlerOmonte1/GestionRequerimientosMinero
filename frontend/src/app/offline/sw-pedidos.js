/*
 * Service worker de la aplicación (D06 §8.4): el de Angular, que la deja abrir sin señal, más el
 * envío de los borradores en segundo plano (CU-02.3 CA3.2). Los avisos de Web Push y el abrir su
 * registro al tocarlos (CU-08.1 CA1.5) los resuelve `ngsw-worker.js` con lo que envía el servidor.
 *
 * Es JavaScript suelto porque el navegador lo ejecuta aparte de la aplicación: no puede importar
 * sus servicios. Los nombres de la base y de la sincronización son los mismos que usan
 * `borradores.service.ts` y `sincronizacion.service.ts`.
 */
importScripts('./ngsw-worker.js');

const NOMBRE_DE_LA_BASE = 'consmin-pedidos';
const ALMACEN_DE_BORRADORES = 'borradores';
const ETIQUETA_DE_SINCRONIZACION = 'enviar-borradores';
const RUTA_DE_LA_API = '/api/v1';

self.addEventListener('sync', (evento) => {
  if (evento.tag === ETIQUETA_DE_SINCRONIZACION) {
    // Si se rechaza, el navegador vuelve a intentarlo más tarde.
    evento.waitUntil(enviarBorradores());
  }
});

async function enviarBorradores() {
  const usuario = await pedirAlServidor('/sesion/actual/');
  const { token } = await pedirAlServidor('/sesion/csrf/');
  const base = await abrirBase();
  const borradores = await esperar(almacen(base, 'readonly').getAll());

  for (const borrador of borradores) {
    // Los de quien tiene la sesión abierta que no salieron por falta de señal y no fueron rechazados.
    const esperaSenal = borrador.enviar_al_volver_la_senal && borrador.error === null;
    if (borrador.usuario_id === usuario.id && esperaSenal) {
      await enviarBorrador(base, borrador, token);
    }
  }
  await avisarALasVentanas();
}

async function enviarBorrador(base, borrador, token) {
  const respuesta = await fetch(`${RUTA_DE_LA_API}/pedidos/`, {
    method: 'POST',
    credentials: 'same-origin',
    headers: encabezados(borrador, token),
    body: cuerpo(borrador),
  });
  if (respuesta.status === 200 || respuesta.status === 201) {
    await esperar(almacen(base, 'readwrite').delete(borrador.uuid_cliente)); // CA3.6
    return;
  }
  if (respuesta.status === 400) {
    const rechazo = await respuesta.json();
    await esperar(almacen(base, 'readwrite').put({ ...borrador, error: rechazo.mensaje }));
    return;
  }
  throw new Error(`No se pudo enviar el borrador: ${respuesta.status}`);
}

function tieneFotos(borrador) {
  return borrador.fotos.some((foto) => foto !== null);
}

/** Con fotos el navegador pone el `Content-Type` del formulario; sin ellas, es JSON. */
function encabezados(borrador, token) {
  const comunes = { 'X-CSRFToken': token };
  return tieneFotos(borrador) ? comunes : { ...comunes, 'Content-Type': 'application/json' };
}

function cuerpo(borrador) {
  if (!tieneFotos(borrador)) {
    return JSON.stringify(borrador.pedido);
  }
  const formulario = new FormData();
  formulario.set('pedido', JSON.stringify(borrador.pedido));
  borrador.fotos.forEach((foto, posicion) => {
    if (foto !== null) {
      formulario.set(`foto_${posicion}`, foto, `foto_${posicion}.jpg`);
    }
  });
  return formulario;
}

async function pedirAlServidor(ruta) {
  const respuesta = await fetch(`${RUTA_DE_LA_API}${ruta}`, { credentials: 'same-origin' });
  if (!respuesta.ok) {
    throw new Error(`Sin sesión o sin servidor: ${respuesta.status}`);
  }
  return respuesta.json();
}

function abrirBase() {
  const apertura = indexedDB.open(NOMBRE_DE_LA_BASE, 1);
  apertura.onupgradeneeded = () => {
    apertura.result.createObjectStore(ALMACEN_DE_BORRADORES, { keyPath: 'uuid_cliente' });
  };
  return esperar(apertura);
}

function almacen(base, modo) {
  return base.transaction(ALMACEN_DE_BORRADORES, modo).objectStore(ALMACEN_DE_BORRADORES);
}

/** Convierte un pedido de IndexedDB en una promesa. */
function esperar(pedido) {
  return new Promise((resolver, rechazar) => {
    pedido.onsuccess = () => resolver(pedido.result);
    pedido.onerror = () => rechazar(pedido.error);
  });
}

async function avisarALasVentanas() {
  const ventanas = await self.clients.matchAll({ type: 'window' });
  for (const ventana of ventanas) {
    ventana.postMessage({ tipo: ETIQUETA_DE_SINCRONIZACION });
  }
}
