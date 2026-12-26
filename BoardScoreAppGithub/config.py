import os

# -----------------------------------------------------------------------------
# CONFIGURACIÓN DE BOARDSCORE
# Valores que pueden cambiar entre equipos sin tocar la lógica de las rutas.
# -----------------------------------------------------------------------------

# Conexión a MySQL (XAMPP: usuario root, sin contraseña).
# Se pueden cambiar con variables de entorno sin tocar el código.
CONFIG_DB = {
    "host": os.environ.get("BOARDSCORE_DB_HOST", "localhost"),
    "user": os.environ.get("BOARDSCORE_DB_USER", "root"),
    "password": os.environ.get("BOARDSCORE_DB_PASSWORD", ""),
    "database": os.environ.get("BOARDSCORE_DB_NAME", "BoardScore"),
}

# Clave que usa Flask para firmar la sesión. En producción, definir la variable
# de entorno BOARDSCORE_SECRET_KEY; el valor de abajo es solo para desarrollo.
CLAVE_SECRETA = os.environ.get("BOARDSCORE_SECRET_KEY", "clave-solo-para-desarrollo")

# Avatar que recibe un usuario nuevo, o quien tenía un avatar que se desactivó.
AVATAR_PREDETERMINADO_ID = 1

# Reglas de los formularios (las mismas que valida JavaScript en el navegador).
MINIMO_CARACTERES_USUARIO = 3
MAXIMO_CARACTERES_USUARIO = 15
MINIMO_CARACTERES_CONTRASENA = 8
MAXIMO_CARACTERES_CONTRASENA = 50
MAXIMO_CARACTERES_NOMBRE_SALA = 40
CANTIDAD_DIGITOS_CODIGO = 6
MAXIMO_CARACTERES_NOMBRE_JUEGO = 40
MINIMO_CARACTERES_DESCRIPCION = 10
MAXIMO_CARACTERES_DESCRIPCION = 300
MINIMO_CARACTERES_NOMBRE_AVATAR = 2
MAXIMO_CARACTERES_NOMBRE_AVATAR = 20
MINIMO_CARACTERES_NOMBRE_ADMIN = 2
MAXIMO_CARACTERES_NOMBRE_ADMIN = 15

# Puntos que da cada puesto en el resumen final del torneo (fijos, no se editan).
PUNTOS_POR_PUESTO = {
    1: 10,
    2: 8,
    3: 6,
    4: 5,
    5: 4,
    6: 3,
    7: 2,
    8: 1,
}

# Fichas del Modo Fichas, en el orden en que se muestran, y su valor sugerido.
# El "codigo" se usa en los name del formulario (val_blanca, val_roja, etc.)
# y la "clase" en las clases CSS de cada color (chip-white, chip-red, etc.).
FICHAS = [
    {"codigo": "blanca", "clase": "white", "color": "Blanca", "valor_sugerido": 1000},
    {"codigo": "roja", "clase": "red", "color": "Roja", "valor_sugerido": 5000},
    {"codigo": "azul", "clase": "blue", "color": "Azul", "valor_sugerido": 10000},
    {"codigo": "verde", "clase": "green", "color": "Verde", "valor_sugerido": 25000},
    {"codigo": "negra", "clase": "black", "color": "Negra", "valor_sugerido": 100000},
]
DINERO_SUGERIDO = 50000
