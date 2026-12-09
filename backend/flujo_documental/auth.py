from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def token_requerido(f):
    @wraps(f)
    def decorado(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "Token faltante, acceso denegado"}), 403
        try:
            token = token.split(" ")[1]
            g.usuario = jwt.decode(
                token, current_app.config["SECRET_KEY"], algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "El token ha expirado"}), 401
        except (jwt.InvalidTokenError, IndexError):
            return jsonify({"error": "Token inválido"}), 401
        return f(*args, **kwargs)

    return decorado