"""Códigos PED, DES y MAN-AAAA-NNNNN (RN18). El número lo entrega la función
`pedidos.siguiente_correlativo` del D07, que bloquea el contador hasta el COMMIT."""

from datetime import datetime

from django.db import connection


def generar_codigo(prefijo: str, momento: datetime) -> str:
    """Se llama dentro de la transacción que crea el registro. Ejemplo: ('PED', 18/12/2026)
    → 'PED-2026-00001'; el siguiente, '...00002'; en 2027 vuelve a '...00001'."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT pedidos.siguiente_correlativo(%s, %s)", [prefijo, momento])
        return cursor.fetchone()[0]
