import { HttpInterceptorFn } from '@angular/common/http';

export const conexionInterceptor: HttpInterceptorFn = (req, next) => {
  return next(req);
};
