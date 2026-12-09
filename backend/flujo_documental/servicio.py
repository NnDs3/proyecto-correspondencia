from .db import get_connection

TRANSICIONES = {
    "recibido": {"derivado", "en atencion"},
    "derivado": {"derivado", "en atencion"},
    "en atencion": {"derivado", "finalizado"},
    "finalizado": set(),
}


class ErrorDeFlujo(Exception):
    def __init__(self, mensaje, codigo=400):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo


def _obtener_documento(cur, id_documento):
    cur.execute(
        "SELECT * FROM documentos WHERE id_documento = %s FOR UPDATE",
        (id_documento,),
    )
    doc = cur.fetchone()
    if not doc:
        raise ErrorDeFlujo("Documento no encontrado", 404)
    return doc


def _validar_responsable(cur, id_usuario, id_unidad):
    cur.execute(
        "SELECT id_usuario FROM usuarios WHERE id_usuario = %s AND id_unidad = %s",
        (id_usuario, id_unidad),
    )
    if not cur.fetchone():
        raise ErrorDeFlujo(
            "El responsable no existe o no pertenece a la unidad indicada", 400
        )


def derivar_documento(id_documento, id_unidad_destino,
                      id_responsable_destino=None, observacion=None):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        doc = _obtener_documento(cur, id_documento)

        if "derivado" not in TRANSICIONES[doc["estado"]]:
            raise ErrorDeFlujo(
                f"No se puede derivar un documento en estado '{doc['estado']}'", 409
            )
        if doc["id_unidad_actual"] == id_unidad_destino:
            raise ErrorDeFlujo("El documento ya se encuentra en esa unidad", 409)

        cur.execute("SELECT id_unidad FROM unidades WHERE id_unidad = %s",
                    (id_unidad_destino,))
        if not cur.fetchone():
            raise ErrorDeFlujo("La unidad destino no existe", 404)

        if id_responsable_destino is not None:
            _validar_responsable(cur, id_responsable_destino, id_unidad_destino)

        cur.execute(
            """INSERT INTO derivaciones
               (id_documento, id_unidad_origen, id_unidad_destino,
                id_responsable_destino, observacion)
               VALUES (%s, %s, %s, %s, %s)""",
            (id_documento, doc["id_unidad_actual"], id_unidad_destino,
             id_responsable_destino, observacion),
        )
        cur.execute(
            """UPDATE documentos
               SET estado = 'derivado', id_unidad_actual = %s,
                   id_responsable_actual = %s
               WHERE id_documento = %s""",
            (id_unidad_destino, id_responsable_destino, id_documento),
        )
        conn.commit()
        return {
            "mensaje": "Documento derivado correctamente",
            "id_documento": id_documento,
            "unidad_origen": doc["id_unidad_actual"],
            "unidad_destino": id_unidad_destino,
            "estado": "derivado",
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def cambiar_estado(id_documento, nuevo_estado, id_responsable=None):
    if nuevo_estado not in TRANSICIONES:
        raise ErrorDeFlujo(
            "Estado no válido. Use: recibido, derivado, en atencion o finalizado"
        )
    if nuevo_estado == "derivado":
        raise ErrorDeFlujo("Para derivar un documento use el endpoint /derivar")

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        doc = _obtener_documento(cur, id_documento)

        if nuevo_estado not in TRANSICIONES[doc["estado"]]:
            raise ErrorDeFlujo(
                f"Transición no permitida: '{doc['estado']}' -> '{nuevo_estado}'", 409
            )

        if nuevo_estado == "en atencion":
            responsable = id_responsable or doc["id_responsable_actual"]
            if responsable is None:
                raise ErrorDeFlujo(
                    "Debe asignarse un responsable para atender el documento"
                )
            _validar_responsable(cur, responsable, doc["id_unidad_actual"])
            cur.execute(
                """UPDATE documentos SET estado = 'en atencion',
                   id_responsable_actual = %s WHERE id_documento = %s""",
                (responsable, id_documento),
            )
        elif nuevo_estado == "finalizado":
            cur.execute(
                """UPDATE documentos SET estado = 'finalizado',
                   fecha_finalizacion = NOW() WHERE id_documento = %s""",
                (id_documento,),
            )

        conn.commit()
        return {
            "mensaje": "Estado actualizado correctamente",
            "id_documento": id_documento,
            "estado_anterior": doc["estado"],
            "estado_nuevo": nuevo_estado,
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()