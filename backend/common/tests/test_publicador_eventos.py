"""Observer (D08 §3.2): los casos de uso publican eventos y los suscriptores reaccionan."""

from common.eventos import EventoDominio, PublicadorEventos


def _evento(nombre="UsuarioCreado"):
    return EventoDominio(nombre=nombre, accion="CREAR", entidad="usuario", entidad_id=1)


def test_cada_suscriptor_recibe_cada_evento_publicado():
    primero, segundo = [], []
    publicador = PublicadorEventos()
    publicador.suscribir(primero.append)
    publicador.suscribir(segundo.append)

    evento = _evento()
    publicador.publicar(evento)

    assert primero == [evento]
    assert segundo == [evento]


def test_sin_suscriptores_publicar_no_hace_nada():
    PublicadorEventos().publicar(_evento())
