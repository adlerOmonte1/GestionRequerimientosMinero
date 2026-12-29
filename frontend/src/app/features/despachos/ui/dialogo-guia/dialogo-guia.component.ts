import { DOCUMENT } from '@angular/common';
import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogModule } from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';

import { GuiaDeDespacho } from '@models/despacho.model';
import { prepararHojaDeGuia } from '../../reglas/presentacion-guia';

export interface DatosDialogoGuia {
  guia: GuiaDeDespacho;
}

/**
 * La guía de despacho en A4 (W17, CU-05.3). «Descargar para imprimir» abre la impresión del
 * navegador, que también guarda como PDF; los estilos de impresión dejan solo la hoja.
 */
@Component({
  selector: 'app-dialogo-guia',
  standalone: true,
  imports: [MatButtonModule, MatDialogModule, MatIconModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dialogo-guia.component.html',
})
export class DialogoGuiaComponent {
  private readonly documento = inject(DOCUMENT);

  protected readonly hoja = prepararHojaDeGuia(inject<DatosDialogoGuia>(MAT_DIALOG_DATA).guia);

  protected imprimir(): void {
    this.documento.defaultView?.print();
  }
}
