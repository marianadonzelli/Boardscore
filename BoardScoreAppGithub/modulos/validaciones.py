# -----------------------------------------------------------------------------
# VALIDACIONES COMPARTIDAS
# Python repite en el servidor las mismas reglas que JavaScript revisa en el
# navegador: así los datos se controlan aunque alguien saltee el JavaScript.
# Cada función devuelve un mensaje de error, o "" si el dato es válido.
# -----------------------------------------------------------------------------

from config import (
    MAXIMO_CARACTERES_CONTRASENA,
    MAXIMO_CARACTERES_USUARIO,
    MINIMO_CARACTERES_CONTRASENA,
    MINIMO_CARACTERES_USUARIO,
)


def validar_usuario(usuario):
    mensaje = ""
    caracteres_validos = True

    for caracter in usuario:
        if not (caracter.isalnum() or caracter == "_"):
            caracteres_validos = False

    if usuario == "":
        mensaje = "Ingresá un nombre de usuario."
    elif len(usuario) < MINIMO_CARACTERES_USUARIO or len(usuario) > MAXIMO_CARACTERES_USUARIO:
        mensaje = (
            "El nombre debe tener entre " + str(MINIMO_CARACTERES_USUARIO)
            + " y " + str(MAXIMO_CARACTERES_USUARIO) + " caracteres."
        )
    elif not caracteres_validos:
        mensaje = "Usá solo letras, números y guion bajo ( _ ), sin espacios."

    return mensaje


def validar_email(email):
    mensaje = ""
    posicion_arroba = email.find("@")

    if email == "":
        mensaje = "Ingresá tu mail."
    elif " " in email or posicion_arroba < 1 or "." not in email[posicion_arroba:]:
        mensaje = "El mail no tiene un formato válido."
    elif len(email) > 50:
        mensaje = "El mail puede tener hasta 50 caracteres."

    return mensaje


def validar_contrasena(contrasena):
    mensaje = ""
    tiene_letra = False
    tiene_numero = False

    for caracter in contrasena:
        if caracter.isalpha():
            tiene_letra = True
        if caracter.isdigit():
            tiene_numero = True

    if contrasena == "":
        mensaje = "Ingresá una contraseña."
    elif len(contrasena) < MINIMO_CARACTERES_CONTRASENA:
        mensaje = "La contraseña debe tener al menos " + str(MINIMO_CARACTERES_CONTRASENA) + " caracteres."
    elif len(contrasena) > MAXIMO_CARACTERES_CONTRASENA:
        mensaje = "La contraseña puede tener hasta " + str(MAXIMO_CARACTERES_CONTRASENA) + " caracteres."
    elif not tiene_letra or not tiene_numero:
        mensaje = "La contraseña debe tener al menos una letra y un número."

    return mensaje


def convertir_entero(texto):
    """Devuelve el número entero escrito en el texto, o None si no es un entero."""
    numero = None
    texto_limpio = texto.strip()

    if texto_limpio.isdigit():
        numero = int(texto_limpio)

    return numero
