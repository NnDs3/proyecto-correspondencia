from .db import get_connection


def _consultar(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def documentos_pendientes(id_unidad=None):
    sql = """
        SELECT d.id_documento, d.codigo, d.remitente, d.asunto, d.estado,
               u.nombre AS unidad_actual, us.nombre AS responsable_actual,
               d.fecha_recepcion,
               TIMESTAMPDIFF(HOUR, d.fecha_recepcion, NOW()) AS horas_pendiente
        FROM documentos d
        JOIN unidades u ON u.id_unidad = d.id_unidad_actual
        LEFT JOIN usuarios us ON us.id_usuario = d.id_responsable_actual
        WHERE d.estado <> 'finalizado'
    """
    params = []
    if id_unidad:
        sql += " AND d.id_unidad_actual = %s"
        params.append(id_unidad)
    sql += " ORDER BY d.fecha_recepcion ASC"
    return _consultar(sql, params)


def pendientes_por_unidad():
    return _consultar("""
        SELECT u.nombre AS unidad, COUNT(d.id_documento) AS pendientes
        FROM unidades u
        LEFT JOIN documentos d
               ON d.id_unidad_actual = u.id_unidad AND d.estado <> 'finalizado'
        GROUP BY u.id_unidad, u.nombre
        ORDER BY pendientes DESC
    """)


def tiempos_atencion():
    documentos = _consultar("""
        SELECT d.codigo, d.asunto, u.nombre AS unidad_final,
               d.fecha_recepcion, d.fecha_finalizacion,
               TIMESTAMPDIFF(HOUR, d.fecha_recepcion, d.fecha_finalizacion)
                   AS horas_atencion
        FROM documentos d
        JOIN unidades u ON u.id_unidad = d.id_unidad_actual
        WHERE d.estado = 'finalizado'
        ORDER BY d.fecha_finalizacion DESC
    """)
    horas = [d["horas_atencion"] for d in documentos]
    promedio = round(sum(horas) / len(horas), 2) if horas else None
    return {"promedio_horas": promedio, "documentos": documentos}


def historial_documento(id_documento):
    return _consultar("""
        SELECT dv.fecha_derivacion, uo.nombre AS desde, ud.nombre AS hacia,
               us.nombre AS responsable_destino, dv.observacion
        FROM derivaciones dv
        JOIN unidades uo ON uo.id_unidad = dv.id_unidad_origen
        JOIN unidades ud ON ud.id_unidad = dv.id_unidad_destino
        LEFT JOIN usuarios us ON us.id_usuario = dv.id_responsable_destino
        WHERE dv.id_documento = %s
        ORDER BY dv.fecha_derivacion ASC
    """, (id_documento,))