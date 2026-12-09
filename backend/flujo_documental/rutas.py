from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from . import reportes, servicio
from .servicio import ErrorDeFlujo

flujo_bp = Blueprint("flujo_documental", __name__, url_prefix="/api")


@flujo_bp.errorhandler(ErrorDeFlujo)
def manejar_error(e):
    return jsonify({"error": e.mensaje}), e.codigo


@flujo_bp.post("/documentos/<int:id_documento>/derivar")
@jwt_required()
def derivar(id_documento):
    datos = request.get_json(silent=True) or {}
    for campo in ("id_unidad_destino", "id_responsable_destino"):
        if campo not in datos:
            raise ErrorDeFlujo(f"Falta el campo {campo}")
    resultado = servicio.derivar_documento(
        id_documento,
        datos["id_unidad_destino"],
        datos["id_responsable_destino"],
        datos.get("observacion"),
    )
    return jsonify(resultado), 200


@flujo_bp.put("/documentos/<int:id_documento>/estado")
@jwt_required()
def actualizar_estado(id_documento):
    datos = request.get_json(silent=True) or {}
    if "estado" not in datos:
        raise ErrorDeFlujo("Falta el campo estado")
    resultado = servicio.cambiar_estado(
        id_documento, datos["estado"], datos.get("id_responsable")
    )
    return jsonify(resultado), 200


@flujo_bp.get("/documentos/<int:id_documento>/historial")
def historial(id_documento):
    return jsonify(reportes.historial_documento(id_documento))


@flujo_bp.get("/reportes/pendientes")
def pendientes():
    unidad = request.args.get("unidad", type=int)
    return jsonify(reportes.documentos_pendientes(unidad))


@flujo_bp.get("/reportes/pendientes-por-unidad")
def pendientes_por_unidad():
    return jsonify(reportes.pendientes_por_unidad())


@flujo_bp.get("/reportes/tiempos-atencion")
def tiempos_atencion():
    return jsonify(reportes.tiempos_atencion())