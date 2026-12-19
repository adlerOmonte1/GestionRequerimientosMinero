import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { map } from 'rxjs';

import { AuthService } from './auth.service';
import { Perfil } from './sesion.modelos';

/**
 * Deja pasar solo a los perfiles que la ruta declara en `data: { perfiles: [...] }`.
 * Es ayuda de navegación: aunque alguien llegue por la dirección, la API responde 403 (RNF11, CA1.6).
 */
export const perfilGuard: CanActivateFn = (ruta) => {
  const router = inject(Router);
  const permitidos = (ruta.data['perfiles'] ?? []) as Perfil[];
  return inject(AuthService)
    .asegurarSesion()
    .pipe(
      map((usuario) => (usuario && permitidos.includes(usuario.rol) ? true : router.createUrlTree(['/']))),
    );
};
