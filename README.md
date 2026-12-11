# Sistema de Seguimiento de Correspondencia
Proyecto desarrollado para la materia de Programación Web III - Universidad Mayor de San Andrés.

## Equipo de Desarrollo
* **Jesús Quisbert Coaquira** - Base de Datos
* **Kevin Fernando Mamani Gutiérrez** - Backend (Inciso B), Frontend (Inciso D) y QA/Documentación (Inciso E)
* **Josue Ramirez Mamani** - Lógica de derivación, cambio de estados y reportes

## 1. Cómo instalar dependencias
Para instalar las librerías necesarias, ejecutar el siguiente comando:
pip install -r requirements.txt

## 2. Cómo ejecutar migraciones (Base de Datos)
Este proyecto utiliza una base de datos MySQL. Para configurar la base de datos, se debe importar el archivo `correspondencia.sql` (ubicado en la carpeta `database`) en su gestor de MySQL (por ejemplo, phpMyAdmin o MySQL Workbench).

## 3. Cómo correr el servidor
Para iniciar la aplicación, ejecutar:
python app.py

## Tecnologías utilizadas
* **Backend:** Python, Flask, JWT
* **Base de Datos:** MySQL
* **Interfaz de usuario:** HTML, Bootstrap, JavaScript

## Detalle de mi Participación (Kevin Fernando Mamani Gutiérrez)
Como parte fundamental del equipo, asumí múltiples roles para garantizar la entrega completa y funcional del sistema:

### Inciso B: Backend y Seguridad (JWT)
*   Configuración del entorno virtual y librerías necesarias para Flask.
*   Conexión exitosa a la base de datos MySQL.
*   Implementación del sistema de autenticación con JSON Web Tokens (JWT).
*   Desarrollo de los endpoints principales: Login, Perfil protegido, CRUD de Documentos, Derivaciones y Reportes.

### Inciso D: Frontend y UI
*   Diseño y desarrollo de la interfaz gráfica con HTML, CSS y Bootstrap.
*   Creación de un Dashboard interactivo con menú lateral.
*   Conexión del frontend con la API mediante JavaScript (Fetch API).
*   Renderizado dinámico de tablas de documentos y reportes.

### Inciso E: QA, Documentación y Gestión Git
*   Gestión del repositorio en GitHub (ramas, merges y resolución de conflictos).
*   Pruebas de integración (Frontend + Backend + Base de Datos).
*   Unificación de la documentación técnica y preparación del entregable final (PDF y ZIP).