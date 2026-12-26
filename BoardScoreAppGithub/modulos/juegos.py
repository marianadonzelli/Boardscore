# -----------------------------------------------------------------------------
# JUEGOS
# Biblioteca del jugador, favoritos, catálogo del admin y revisión de juegos.
# -----------------------------------------------------------------------------

from datetime import datetime

from config import (
    CONFIG_DB,
    MAXIMO_CARACTERES_DESCRIPCION,
    MAXIMO_CARACTERES_NOMBRE_JUEGO,
    MINIMO_CARACTERES_DESCRIPCION,
)
from utilidades._mysql_db import deleteDB, insertDB, selectDB, updateDB


# =============================================================================
# 1. BIBLIOTECA DEL JUGADOR
# =============================================================================
def listar_biblioteca(usuario_id):
    """Devuelve un diccionario con las cuatro listas de la biblioteca.

    - todos:   juegos aprobados y visibles para todos.
    - fichas:  los de "todos" que se juegan con fichas.
    - favs:    los favoritos del usuario.
    - creados: los que creó el usuario (en cualquier estado de revisión).
    """
    sql = """
        SELECT juego.id, juego.nombre, juego.descripcion, juego.con_fichas,
               juego.usuario_id, juego.visible, juego.estado_revision,
               favorito.id AS favorito_id
        FROM juego
        LEFT JOIN favorito ON favorito.juego_id = juego.id AND favorito.usuario_id = %s
        WHERE (juego.visible = TRUE AND juego.estado_revision = 'aprobado')
           OR juego.usuario_id = %s
        ORDER BY juego.nombre
    """
    juegos = selectDB(CONFIG_DB, sql, (usuario_id, usuario_id), dictionary=True)
    biblioteca = None

    if juegos is not None:
        biblioteca = {"todos": [], "fichas": [], "favs": [], "creados": []}

        for juego in juegos:
            juego["es_favorito"] = juego["favorito_id"] is not None
            juego["es_mio"] = juego["usuario_id"] == usuario_id
            juego["nombre_corto"] = obtener_nombre_corto(juego["nombre"])
            juego["nombre_largo"] = len(juego["nombre_corto"]) > 6
            publico = juego["visible"] and juego["estado_revision"] == "aprobado"

            if publico:
                biblioteca["todos"].append(juego)

                if juego["con_fichas"]:
                    biblioteca["fichas"].append(juego)

            if juego["es_favorito"] and publico:
                biblioteca["favs"].append(juego)

            if juego["es_mio"]:
                biblioteca["creados"].append(juego)

    return biblioteca


def obtener_nombre_corto(nombre):
    """Primera palabra del nombre en mayúsculas: "Generala Nocturna" → "GENERALA"."""
    palabras = nombre.split(" ")
    nombre_corto = palabras[0].upper()
    return nombre_corto


def validar_datos_juego(datos):
    nombre = datos.get("nombre", "").strip()
    descripcion = datos.get("descripcion", "").strip()
    imagen = datos.get("imagen", "").strip()
    errores = {"nombre": "", "descripcion": "", "imagen": ""}

    if nombre == "":
        errores["nombre"] = "Ponele un nombre al juego."
    elif len(nombre) > MAXIMO_CARACTERES_NOMBRE_JUEGO:
        errores["nombre"] = "El nombre puede tener hasta " + str(MAXIMO_CARACTERES_NOMBRE_JUEGO) + " caracteres."

    if len(descripcion) < MINIMO_CARACTERES_DESCRIPCION:
        errores["descripcion"] = (
            "La descripción tiene que tener al menos " + str(MINIMO_CARACTERES_DESCRIPCION) + " caracteres."
        )
    elif len(descripcion) > MAXIMO_CARACTERES_DESCRIPCION:
        errores["descripcion"] = (
            "La descripción puede tener hasta " + str(MAXIMO_CARACTERES_DESCRIPCION) + " caracteres."
        )

    if imagen != "" and not (imagen.startswith("http://") or imagen.startswith("https://")):
        errores["imagen"] = "El link de la imagen tiene que empezar con http:// o https://"
    elif len(imagen) > 100:
        errores["imagen"] = "El link de la imagen puede tener hasta 100 caracteres."

    return errores


def nombre_repetido(nombre, juego_id):
    sql = "SELECT id FROM juego WHERE LOWER(nombre) = LOWER(%s) AND id <> %s"
    juegos = selectDB(CONFIG_DB, sql, (nombre, juego_id))
    repetido = False

    if juegos:
        repetido = True

    return repetido


def tiene_errores(errores):
    encontrado = False

    for mensaje in errores.values():
        if mensaje != "":
            encontrado = True

    return encontrado


def crear_juego_usuario(usuario_id, datos):
    """Guarda un juego diseñado por un jugador. Queda pendiente hasta que lo revise un admin."""
    errores = validar_datos_juego(datos)
    resultado = False

    if errores["nombre"] == "" and nombre_repetido(datos["nombre"].strip(), 0):
        errores["nombre"] = "Ya hay un juego con ese nombre."

    if not tiene_errores(errores):
        imagen = datos.get("imagen", "").strip()

        if imagen == "":
            imagen = None

        sql = """
            INSERT INTO juego
            (nombre, descripcion, imagen, con_fichas, usuario_id, visible, estado_revision)
            VALUES (%s, %s, %s, FALSE, %s, FALSE, 'pendiente')
        """
        valores = (datos["nombre"].strip(), datos["descripcion"].strip(), imagen, usuario_id)
        filas = insertDB(CONFIG_DB, sql, valores)

        if filas is None:
            errores["nombre"] = "No se pudo guardar el juego. Probá de nuevo."
        else:
            resultado = True

    return resultado, errores


def cambiar_favorito(usuario_id, juego_id):
    """Si el juego era favorito lo quita; si no, lo agrega."""
    sql = "SELECT id FROM favorito WHERE usuario_id = %s AND juego_id = %s"
    favoritos = selectDB(CONFIG_DB, sql, (usuario_id, juego_id))
    filas = None

    if favoritos:
        filas = deleteDB(CONFIG_DB, "DELETE FROM favorito WHERE id = %s", (favoritos[0][0],))
    elif favoritos is not None:
        sql = "INSERT INTO favorito (juego_id, usuario_id) VALUES (%s, %s)"
        filas = insertDB(CONFIG_DB, sql, (juego_id, usuario_id))

    resultado = filas is not None
    return resultado


def buscar_juego_jugable(juego_id, usuario_id):
    """Devuelve el juego si el usuario lo puede jugar: es público o lo creó él."""
    sql = """
        SELECT id, nombre, con_fichas
        FROM juego
        WHERE id = %s
          AND ((visible = TRUE AND estado_revision = 'aprobado') OR usuario_id = %s)
    """
    juegos = selectDB(CONFIG_DB, sql, (juego_id, usuario_id), dictionary=True)
    juego = None

    if juegos:
        juego = juegos[0]

    return juego


# =============================================================================
# 2. CATÁLOGO DEL ADMINISTRADOR
# =============================================================================
def listar_catalogo():
    """Juegos aprobados, con la cantidad de salas en las que se jugaron."""
    sql = """
        SELECT juego.id, juego.nombre, juego.descripcion, juego.imagen,
               juego.con_fichas, juego.visible,
               COUNT(DISTINCT partida.sala_id) AS salas
        FROM juego
        LEFT JOIN partida ON partida.juego_id = juego.id
        WHERE juego.estado_revision = 'aprobado'
        GROUP BY juego.id, juego.nombre, juego.descripcion, juego.imagen,
                 juego.con_fichas, juego.visible
        ORDER BY juego.nombre
    """
    juegos = selectDB(CONFIG_DB, sql, dictionary=True)

    if juegos is not None:
        for juego in juegos:
            juego["nombre_corto"] = obtener_nombre_corto(juego["nombre"])
            juego["nombre_largo"] = len(juego["nombre_corto"]) > 6

    return juegos


def buscar_juego(juego_id):
    sql = """
        SELECT id, nombre, descripcion, imagen, con_fichas, visible
        FROM juego
        WHERE id = %s
    """
    juegos = selectDB(CONFIG_DB, sql, (juego_id,), dictionary=True)
    juego = None

    if juegos:
        juego = juegos[0]

    return juego


def leer_modo_y_visibilidad(datos):
    con_fichas = datos.get("modo", "podio") == "fichas"
    visible = datos.get("visibilidad", "visible") == "visible"
    return con_fichas, visible


def guardar_juego_admin(usuario_id, juego_id, datos):
    """Crea (juego_id = 0) o modifica un juego del catálogo."""
    errores = validar_datos_juego(datos)
    resultado = False

    if errores["nombre"] == "" and nombre_repetido(datos["nombre"].strip(), juego_id):
        errores["nombre"] = "Ya hay un juego con ese nombre en el catálogo."

    if not tiene_errores(errores):
        con_fichas, visible = leer_modo_y_visibilidad(datos)
        imagen = datos.get("imagen", "").strip()

        if imagen == "":
            imagen = None

        if juego_id == 0:
            sql = """
                INSERT INTO juego
                (nombre, descripcion, imagen, con_fichas, usuario_id, visible,
                 estado_revision, fecha_revision)
                VALUES (%s, %s, %s, %s, %s, %s, 'aprobado', %s)
            """
            valores = (
                datos["nombre"].strip(), datos["descripcion"].strip(), imagen,
                con_fichas, usuario_id, visible, datetime.now(),
            )
            filas = insertDB(CONFIG_DB, sql, valores)
        else:
            sql = """
                UPDATE juego
                SET nombre = %s, descripcion = %s, imagen = %s, con_fichas = %s, visible = %s
                WHERE id = %s
            """
            valores = (
                datos["nombre"].strip(), datos["descripcion"].strip(), imagen,
                con_fichas, visible, juego_id,
            )
            filas = updateDB(CONFIG_DB, sql, valores)

        if filas is None:
            errores["nombre"] = "No se pudo guardar el juego. Probá de nuevo."
        else:
            resultado = True

    return resultado, errores


def cambiar_visibilidad(juego_id, visible):
    filas = updateDB(CONFIG_DB, "UPDATE juego SET visible = %s WHERE id = %s", (visible, juego_id))
    resultado = filas is not None
    return resultado


# =============================================================================
# 3. REVISIÓN DE JUEGOS CREADOS POR JUGADORES
# =============================================================================
def listar_pendientes():
    sql = """
        SELECT juego.id, juego.nombre, juego.descripcion, juego.con_fichas,
               usuario.usuario AS creador
        FROM juego
        INNER JOIN usuario ON usuario.id = juego.usuario_id
        WHERE juego.estado_revision = 'pendiente'
        ORDER BY juego.id
    """
    juegos = selectDB(CONFIG_DB, sql, dictionary=True)
    return juegos


def listar_revisados():
    """Juegos de jugadores (no de admins) que ya fueron aprobados o rechazados."""
    sql = """
        SELECT juego.id, juego.nombre, juego.con_fichas, juego.estado_revision,
               juego.fecha_revision, usuario.usuario AS creador
        FROM juego
        INNER JOIN usuario ON usuario.id = juego.usuario_id
        WHERE juego.estado_revision <> 'pendiente' AND usuario.es_admin = FALSE
        ORDER BY juego.fecha_revision DESC
    """
    juegos = selectDB(CONFIG_DB, sql, dictionary=True)
    return juegos


def revisar_juego(juego_id, aprobado):
    """Aprueba (queda visible en el catálogo) o rechaza un juego pendiente."""
    estado = "rechazado"

    if aprobado:
        estado = "aprobado"

    sql = """
        UPDATE juego
        SET estado_revision = %s, visible = %s, fecha_revision = %s
        WHERE id = %s AND estado_revision = 'pendiente'
    """
    filas = updateDB(CONFIG_DB, sql, (estado, aprobado, datetime.now(), juego_id))
    resultado = False

    if filas:
        resultado = True

    return resultado
