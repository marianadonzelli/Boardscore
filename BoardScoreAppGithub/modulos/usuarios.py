# -----------------------------------------------------------------------------
# USUARIOS
# Registro, inicio de sesión, perfil y administración de usuarios y avatares.
# -----------------------------------------------------------------------------

from datetime import datetime

from config import (
    AVATAR_PREDETERMINADO_ID,
    CONFIG_DB,
    MAXIMO_CARACTERES_NOMBRE_AVATAR,
    MINIMO_CARACTERES_NOMBRE_AVATAR,
)
from modulos.validaciones import validar_contrasena, validar_email, validar_usuario
from utilidades._mysql_db import insertDB, selectDB, updateDB


# =============================================================================
# 1. BÚSQUEDAS
# =============================================================================
def buscar_usuario_por_email(email):
    sql = """
        SELECT usuario.id, usuario.usuario, usuario.email, usuario.contrasena,
               usuario.es_admin, usuario.activo, avatares.emoji
        FROM usuario
        INNER JOIN avatares ON avatares.id = usuario.avatar_id
        WHERE usuario.email = %s
    """
    usuarios = selectDB(CONFIG_DB, sql, (email,), dictionary=True)
    usuario = None

    if usuarios:
        usuario = usuarios[0]

    return usuario


def buscar_usuario_por_id(usuario_id):
    sql = """
        SELECT usuario.id, usuario.usuario, usuario.email, usuario.avatar_id,
               usuario.es_admin, avatares.emoji
        FROM usuario
        INNER JOIN avatares ON avatares.id = usuario.avatar_id
        WHERE usuario.id = %s
    """
    usuarios = selectDB(CONFIG_DB, sql, (usuario_id,), dictionary=True)
    usuario = None

    if usuarios:
        usuario = usuarios[0]

    return usuario


def usuario_sigue_activo(usuario_id):
    """Devuelve True si el usuario existe y no está bloqueado."""
    sql = "SELECT activo FROM usuario WHERE id = %s"
    usuarios = selectDB(CONFIG_DB, sql, (usuario_id,))
    activo = False

    if usuarios and usuarios[0][0]:
        activo = True

    return activo


def existe_otro_usuario(campo, valor, usuario_id):
    """Devuelve True si otro usuario ya usa ese alias o ese mail."""
    sql = "SELECT id FROM usuario WHERE " + campo + " = %s AND id <> %s"
    usuarios = selectDB(CONFIG_DB, sql, (valor, usuario_id))
    existe = False

    if usuarios:
        existe = True

    return existe


# =============================================================================
# 2. INICIO DE SESIÓN
# =============================================================================
def verificar_credenciales(email, contrasena):
    """Devuelve el usuario si el mail y la contraseña coinciden, y un mensaje de error."""
    usuario = buscar_usuario_por_email(email.strip())
    resultado = None
    mensaje = ""

    if usuario is None or usuario["contrasena"] != contrasena:
        mensaje = "Email o contraseña incorrectos."
    elif not usuario["activo"]:
        mensaje = "Tu cuenta está bloqueada. Comunicate con un administrador."
    else:
        resultado = usuario

    return resultado, mensaje


# =============================================================================
# 3. REGISTRO Y PERFIL
# =============================================================================
def crear_usuario(datos):
    usuario = datos.get("usuario", "").strip()
    email = datos.get("email", "").strip()
    contrasena = datos.get("contrasena", "")
    confirmacion = datos.get("confirmar-contrasena", "")
    errores = {}
    resultado = False

    errores["usuario"] = validar_usuario(usuario)
    errores["email"] = validar_email(email)
    errores["contrasena"] = validar_contrasena(contrasena)
    errores["confirmar"] = ""

    if confirmacion != contrasena:
        errores["confirmar"] = "Las contraseñas no coinciden."

    if errores["usuario"] == "" and existe_otro_usuario("usuario", usuario, 0):
        errores["usuario"] = "Ese nombre de usuario ya está en uso."

    if errores["email"] == "" and existe_otro_usuario("email", email, 0):
        errores["email"] = "Ya hay una cuenta con ese mail."

    if hay_errores(errores):
        errores["general"] = "Revisá los datos marcados."
    else:
        sql = """
            INSERT INTO usuario
            (usuario, email, contrasena, avatar_id, es_admin, activo, fecha_registro)
            VALUES (%s, %s, %s, %s, FALSE, TRUE, %s)
        """
        valores = (usuario, email, contrasena, AVATAR_PREDETERMINADO_ID, datetime.now())
        filas_insertadas = insertDB(CONFIG_DB, sql, valores)

        if filas_insertadas is None:
            errores["general"] = "No se pudo crear la cuenta. Probá de nuevo."
        else:
            resultado = True

    return resultado, errores


def actualizar_perfil(usuario_id, datos, validar_nombre):
    """Actualiza alias/nombre, mail, avatar y, si se escribió, la contraseña.

    validar_nombre es la función que revisa el nombre: el jugador usa un alias y
    el administrador su nombre, y cada uno tiene reglas distintas.
    """
    usuario = datos.get("usuario", "").strip()
    email = datos.get("email", "").strip()
    contrasena = datos.get("contrasena", "")
    confirmacion = datos.get("confirmar-contrasena", "")
    avatar_id = datos.get("avatar", "")
    errores = {}
    resultado = False

    errores["usuario"] = validar_nombre(usuario)
    errores["email"] = validar_email(email)
    errores["contrasena"] = ""
    errores["confirmar"] = ""

    # La contraseña es opcional: solo se valida si se escribió una nueva.
    if contrasena != "" or confirmacion != "":
        errores["contrasena"] = validar_contrasena(contrasena)

        if errores["contrasena"] == "" and confirmacion != contrasena:
            errores["confirmar"] = "Las contraseñas no coinciden."

    if errores["usuario"] == "" and existe_otro_usuario("usuario", usuario, usuario_id):
        errores["usuario"] = "Ese nombre ya está en uso."

    if errores["email"] == "" and existe_otro_usuario("email", email, usuario_id):
        errores["email"] = "Ya hay otra cuenta con ese mail."

    if not hay_errores(errores):
        if avatar_id == "":
            sql = "UPDATE usuario SET usuario = %s, email = %s WHERE id = %s"
            valores = (usuario, email, usuario_id)
        else:
            sql = "UPDATE usuario SET usuario = %s, email = %s, avatar_id = %s WHERE id = %s"
            valores = (usuario, email, avatar_id, usuario_id)

        filas = updateDB(CONFIG_DB, sql, valores)

        if filas is not None and contrasena != "":
            sql = "UPDATE usuario SET contrasena = %s WHERE id = %s"
            filas = updateDB(CONFIG_DB, sql, (contrasena, usuario_id))

        if filas is None:
            errores["general"] = "No se pudieron guardar los cambios."
        else:
            resultado = True

    return resultado, errores


def hay_errores(errores):
    encontrado = False

    for mensaje in errores.values():
        if mensaje != "":
            encontrado = True

    return encontrado


# =============================================================================
# 4. AVATARES
# =============================================================================
def listar_avatares(solo_activos):
    if solo_activos:
        sql = "SELECT id, emoji, nombre, activo FROM avatares WHERE activo = TRUE ORDER BY id"
    else:
        sql = "SELECT id, emoji, nombre, activo FROM avatares ORDER BY id"

    avatares = selectDB(CONFIG_DB, sql, dictionary=True)
    return avatares


def crear_avatar(datos):
    emoji = datos.get("emoji", "").strip()
    nombre = datos.get("nombre", "").strip()
    errores = {"emoji": "", "nombre": ""}
    resultado = False

    if emoji == "":
        errores["emoji"] = "Pegá o escribí un emoji."
    elif len(emoji) > 10:
        errores["emoji"] = "Escribí un solo emoji."
    elif selectDB(CONFIG_DB, "SELECT id FROM avatares WHERE emoji = %s", (emoji,)):
        errores["emoji"] = "Ese emoji ya está en la lista."

    if len(nombre) < MINIMO_CARACTERES_NOMBRE_AVATAR or len(nombre) > MAXIMO_CARACTERES_NOMBRE_AVATAR:
        errores["nombre"] = (
            "El nombre tiene que tener entre " + str(MINIMO_CARACTERES_NOMBRE_AVATAR)
            + " y " + str(MAXIMO_CARACTERES_NOMBRE_AVATAR) + " caracteres."
        )
    elif selectDB(CONFIG_DB, "SELECT id FROM avatares WHERE nombre = %s", (nombre,)):
        errores["nombre"] = "Ya hay un avatar con ese nombre."

    if not hay_errores(errores):
        sql = "INSERT INTO avatares (emoji, nombre, activo) VALUES (%s, %s, TRUE)"
        filas = insertDB(CONFIG_DB, sql, (emoji, nombre))

        if filas is None:
            errores["nombre"] = "No se pudo agregar el avatar."
        else:
            resultado = True

    return resultado, errores


def cambiar_estado_avatar(avatar_id, activo):
    """Activa o desactiva un avatar. Quien tenía uno desactivado pasa al predeterminado."""
    resultado = False

    if avatar_id != AVATAR_PREDETERMINADO_ID:
        filas = updateDB(CONFIG_DB, "UPDATE avatares SET activo = %s WHERE id = %s", (activo, avatar_id))

        if filas is not None and not activo:
            sql = "UPDATE usuario SET avatar_id = %s WHERE avatar_id = %s"
            filas = updateDB(CONFIG_DB, sql, (AVATAR_PREDETERMINADO_ID, avatar_id))

        if filas is not None:
            resultado = True

    return resultado


# =============================================================================
# 5. ADMINISTRACIÓN DE USUARIOS
# =============================================================================
def listar_jugadores():
    """Lista los usuarios que no son administradores y cuántas partidas jugaron."""
    sql = """
        SELECT usuario.id, usuario.usuario, usuario.email, usuario.activo,
               usuario.fecha_registro, avatares.emoji,
               COUNT(partida_usuario.id) AS partidas
        FROM usuario
        INNER JOIN avatares ON avatares.id = usuario.avatar_id
        LEFT JOIN partida_usuario ON partida_usuario.usuario_id = usuario.id
        WHERE usuario.es_admin = FALSE
        GROUP BY usuario.id, usuario.usuario, usuario.email, usuario.activo,
                 usuario.fecha_registro, avatares.emoji
        ORDER BY usuario.usuario
    """
    jugadores = selectDB(CONFIG_DB, sql, dictionary=True)
    return jugadores


def cambiar_estado_usuario(usuario_id, activo):
    """Bloquea (activo = False) o desbloquea a un jugador. Nunca a un administrador."""
    sql = "UPDATE usuario SET activo = %s WHERE id = %s AND es_admin = FALSE"
    filas = updateDB(CONFIG_DB, sql, (activo, usuario_id))
    resultado = False

    if filas:
        resultado = True

    return resultado
