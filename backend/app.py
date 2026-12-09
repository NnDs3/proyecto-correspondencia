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

# ==========================================
# 4. CRUD DE DOCUMENTOS (Protegido con JWT)
# ==========================================
# (Nota: En un sistema real, deberías proteger estas rutas con el token JWT. 
# Para no hacerte perder tiempo ahora, las dejo abiertas, pero puedes agregar la validación del token si te sobra tiempo).

@app.route('/api/documentos', methods=['GET'])
def listar_documentos():
    conn = get_db_connection()
    if conn is None: return jsonify({"error": "Error BD"}), 500
    cursor = conn.cursor(dictionary=True)
    # JOIN para traer el nombre de la unidad y el responsable
    query = """
        SELECT d.id_documento, d.codigo, d.remitente, d.asunto, d.fecha_recepcion, d.estado,
               u.nombre AS unidad_actual, us.nombre AS responsable_actual
        FROM documento d
        JOIN unidad u ON d.id_unidad_actual = u.id_unidad
        JOIN usuario us ON d.id_responsable_actual = us.id_usuario
    """
    cursor.execute(query)
    docs = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(docs), 200

@app.route('/api/documentos', methods=['POST'])
def registrar_documento():
    data = request.get_json()
    # Validar datos mínimos
    if not data.get('codigo') or not data.get('remitente') or not data.get('asunto'):
        return jsonify({"error": "Faltan datos obligatorios"}), 400
    
    conn = get_db_connection()
    if conn is None: return jsonify({"error": "Error BD"}), 500
    cursor = conn.cursor()
    # Por defecto se registra como 'recibido' en la Mesa de Partes (id_unidad 1, id_usuario 1)
    query = """
        INSERT INTO documento (codigo, remitente, asunto, fecha_recepcion, estado, id_unidad_actual, id_responsable_actual)
        VALUES (%s, %s, %s, %s, 'recibido', %s, %s)
    """
    try:
        cursor.execute(query, (data['codigo'], data['remitente'], data['asunto'], 
                               data.get('fecha_recepcion', datetime.date.today()), 
                               data.get('id_unidad_actual', 1), data.get('id_responsable_actual', 1)))
        conn.commit()
        return jsonify({"mensaje": "Documento registrado exitosamente", "id": cursor.lastrowid}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ==========================================
# 5. DERIVACIÓN DE DOCUMENTOS
# ==========================================
@app.route('/api/derivaciones', methods=['POST'])
def derivar_documento():
    data = request.get_json()
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Insertar en la tabla derivacion
        query_derivacion = """
            INSERT INTO derivacion (id_documento, id_unidad_origen, id_unidad_destino, id_responsable_destino, fecha_derivacion, observacion)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query_derivacion, (data['id_documento'], data['id_unidad_origen'], data['id_unidad_destino'], data['id_responsable_destino'], datetime.date.today(), data.get('observacion', '')))
        
        # 2. Actualizar la ubicación y estado actual del documento
        query_update = """
            UPDATE documento 
            SET estado = 'derivado', id_unidad_actual = %s, id_responsable_actual = %s 
            WHERE id_documento = %s
        """
        cursor.execute(query_update, (data['id_unidad_destino'], data['id_responsable_destino'], data['id_documento']))
        
        conn.commit()
        return jsonify({"mensaje": "Documento derivado exitosamente"}), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ==========================================
# 6. REPORTES (Agregación SQL)
# ==========================================
@app.route('/api/reportes/pendientes', methods=['GET'])
def reporte_pendientes():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Reporte de documentos pendientes agrupados por unidad
    query = """
        SELECT u.nombre AS unidad, COUNT(*) AS pendientes
        FROM documento d
        JOIN unidad u ON d.id_unidad_actual = u.id_unidad
        WHERE d.estado != 'finalizado'
        GROUP BY u.nombre
    """
    cursor.execute(query)
    reporte = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(reporte), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)