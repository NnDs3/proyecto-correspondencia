from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import jwt
import datetime
from flask_bcrypt import Bcrypt

app = Flask(__name__)
CORS(app) # Permite que el frontend (HTML/JS) se conecte sin errores
bcrypt = Bcrypt(app)

# --- CONFIGURACIÓN ---
# Clave secreta para firmar los tokens JWT (En producción debe ser más segura)
app.config['SECRET_KEY'] = 'clave_secreta_institucional_2026'

# Configuración de la Base de Datos (Cámbiala según lo que haya hecho tu compañero del Inciso A)
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'correspondencia',
    'port': 3307
}
# Función para conectar a la BD
def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"Error conectando a MySQL: {e}")
        return None

# ==========================================
# 1. RUTA DE INICIO (Para probar que corre)
# ==========================================
@app.route('/')
def inicio():
    return jsonify({"mensaje": "API del Sistema de Correspondencia funcionando"})

# ==========================================
# 2. CONFIGURACIÓN JWT: RUTA DE LOGIN
# ==========================================
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Faltan credenciales"}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({"error": "Error de conexión a la BD"}), 500

    cursor = conn.cursor(dictionary=True)
    # Buscamos al usuario por email (Tabla 'usuario' del PDF)
    cursor.execute("SELECT * FROM usuario WHERE email = %s", (email,))
    user = cursor.fetchone()
    
    cursor.close()
    conn.close()

    if user:
        # Aquí compararíamos la contraseña. 
        # NOTA: Como en el PDF los hashes son de prueba ('hash_demo_1'), 
        # de momento haremos una validación directa para que puedan probar.
        # Cuando el Inciso A cree la BD real, usa: bcrypt.check_password_hash(user['password_hash'], password)
        
        if password == user['password_hash']: # Cambiar esto a bcrypt en producción
            
            # Generar el Token JWT
            token = jwt.encode({
                'id_usuario': user['id_usuario'],
                'email': user['email'],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=2) # El token dura 2 horas
            }, app.config['SECRET_KEY'], algorithm='HS256')

            return jsonify({
                "mensaje": "Login exitoso",
                "token": token
            }), 200
        else:
            return jsonify({"error": "Contraseña incorrecta"}), 401
    else:
        return jsonify({"error": "Usuario no encontrado"}), 404

# ==========================================
# 3. EJEMPLO DE RUTA PROTEGIDA CON JWT
# ==========================================
@app.route('/api/perfil', methods=['GET'])
def perfil():
    # Obtener el token del encabezado (Header) de la petición
    token = request.headers.get('Authorization')
    
    if not token:
        return jsonify({"error": "Token faltante, acceso denegado"}), 403
    
    try:
        # El token suele venir como "Bearer <token>"
        token = token.split(" ")[1] 
        # Decodificar el token
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        
        return jsonify({
            "mensaje": "Acceso concedido a ruta protegida",
            "usuario_data": data
        }), 200
        
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "El token ha expirado"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Token inválido"}), 401

if __name__ == '__main__':
    app.run(debug=True, port=5000)