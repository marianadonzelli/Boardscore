# -----------------------------------------------------------------------------
# FICHAS
# Todo lo que antes hacía js/fichas.js ahora lo hace Python:
#   - validar los valores de las fichas y el dinero por participante;
#   - calcular cuántas fichas de cada color recibe cada jugador;
#   - guardar el reparto en la base y manejar el pozo durante el juego
#     (apostar, y que el anfitrión entregue el pozo al que ganó la mano).
#
# Cómo se guardan los valores sin cambiar la base:
#   la tabla ficha tiene un color y un valor. Si en una partida la Blanca vale
#   1000, se busca la fila ("Blanca", 1000); si no existe, se agrega. Después
#   ficha_usuario_partida apunta a esa fila con la cantidad de cada jugador.
#
# Cómo se calcula el pozo sin una columna nueva:
#   pozo de un color = fichas repartidas de ese color − fichas que tienen los jugadores.
# -----------------------------------------------------------------------------

from config import CONFIG_DB, FICHAS
from modulos.validaciones import convertir_entero
from utilidades._mysql_db import insertDB, selectDB, updateDB


# =============================================================================
# 1. VALIDACIÓN DE LA CONFIGURACIÓN (antes: validarFichas y validarDinero)
# =============================================================================
def leer_configuracion(datos):
    """Lee los valores de las fichas y el dinero, y los valida.

    Devuelve (valores, dinero, errores). valores es una lista con el valor de
    cada ficha en el orden de FICHAS. errores tiene un mensaje para "fichas" y
    otro para "dinero" ("" si están bien).
    """
    valores = []
    errores = {"fichas": "", "dinero": ""}

    for ficha in FICHAS:
        valor = convertir_entero(datos.get("val_" + ficha["codigo"], ""))

        if (valor is None or valor <= 0) and errores["fichas"] == "":
            errores["fichas"] = "La ficha " + ficha["color"] + " necesita un valor mayor a 0 y sin decimales."

        valores.append(valor)

    if errores["fichas"] == "" and hay_valores_repetidos(valores):
        errores["fichas"] = "Hay dos o más fichas con el mismo valor. Cada color tiene que valer distinto."

    dinero = convertir_entero(datos.get("dinero_participante", ""))

    if datos.get("dinero_participante", "").strip() == "":
        errores["dinero"] = "Ingresá el dinero por participante."
    elif dinero is None or dinero <= 0:
        errores["dinero"] = "El dinero tiene que ser mayor a 0 y sin decimales."
    elif errores["fichas"] == "" and dinero % min(valores) != 0:
        errores["dinero"] = (
            "El dinero tiene que ser múltiplo de la ficha más chica ("
            + formato_plata(min(valores)) + ")."
        )

    return valores, dinero, errores


def hay_valores_repetidos(valores):
    repetidos = False

    for i in range(len(valores)):
        for j in range(i + 1, len(valores)):
            if valores[i] == valores[j]:
                repetidos = True

    return repetidos


def formato_plata(numero):
    """Escribe un número como plata con puntos de miles: 142000 → "$142.000"."""
    texto = "{:,}".format(int(numero)).replace(",", ".")
    return "$" + texto


# =============================================================================
# 2. CÁLCULO DEL REPARTO (antes: calcularReparto)
# =============================================================================
def calcular_reparto(valores, dinero):
    """Devuelve cuántas fichas de cada color recibe cada jugador.

    1. Se ordenan las fichas de menor a mayor valor (solo las que entran en el dinero).
    2. Cada color recibe una parte parecida del dinero que va quedando.
    3. Lo que sobra se completa con las fichas más grandes que todavía entren.
    """
    cantidades = []

    for valor in valores:
        cantidades.append(0)

    posiciones = []

    for posicion in range(len(valores)):
        if valores[posicion] <= dinero:
            posiciones.append(posicion)

    # Ordena las posiciones según el valor de su ficha, de menor a mayor.
    ordenadas = []

    for valor in sorted(valores):
        for posicion in posiciones:
            if valores[posicion] == valor:
                ordenadas.append(posicion)

    restante = dinero

    for i in range(len(ordenadas)):
        posicion = ordenadas[i]
        colores_que_faltan = len(ordenadas) - i
        parte = restante / colores_que_faltan
        cantidad = int(parte // valores[posicion])
        cantidades[posicion] = cantidad
        restante = restante - cantidad * valores[posicion]

    for i in range(len(ordenadas) - 1, -1, -1):
        posicion = ordenadas[i]
        cantidad = restante // valores[posicion]
        cantidades[posicion] = cantidades[posicion] + cantidad
        restante = restante - cantidad * valores[posicion]

    return cantidades


def armar_tabla(participantes, cantidades, valores):
    """Arma las filas de la tabla de reparto: una por participante (antes: mostrarTabla)."""
    total = 0

    for i in range(len(cantidades)):
        total = total + cantidades[i] * valores[i]

    filas = []

    for participante in participantes:
        filas.append({
            "nombre": participante["usuario"],
            "cantidades": cantidades,
            "total": formato_plata(total),
        })

    return filas


# =============================================================================
# 3. GUARDAR EL REPARTO EN LA BASE
# =============================================================================
def obtener_ficha_id(color, valor):
    """Busca la ficha con ese color y valor; si no existe, la agrega."""
    sql = "SELECT id FROM ficha WHERE color = %s AND valor = %s ORDER BY id LIMIT 1"
    fichas = selectDB(CONFIG_DB, sql, (color, valor))
    ficha_id = None

    if fichas == []:
        insertDB(CONFIG_DB, "INSERT INTO ficha (color, valor) VALUES (%s, %s)", (color, valor))
        fichas = selectDB(CONFIG_DB, sql, (color, valor))

    if fichas:
        ficha_id = fichas[0][0]

    return ficha_id


def repartir_fichas(partida_id, valores, cantidades):
    """Le da a cada jugador de la partida sus fichas iniciales."""
    sql = "SELECT id FROM partida_usuario WHERE partida_id = %s"
    jugadores = selectDB(CONFIG_DB, sql, (partida_id,))
    resultado = jugadores is not None

    if resultado:
        for i in range(len(FICHAS)):
            ficha_id = obtener_ficha_id(FICHAS[i]["color"], valores[i])

            for jugador in jugadores:
                sql = """
                    INSERT INTO ficha_usuario_partida (partida_usuario_id, ficha_id, cantidad)
                    VALUES (%s, %s, %s)
                """
                filas = insertDB(CONFIG_DB, sql, (jugador[0], ficha_id, cantidades[i]))

                if filas is None:
                    resultado = False

    return resultado


# =============================================================================
# 4. DURANTE EL JUEGO: FICHAS DEL JUGADOR Y POZO
# =============================================================================
def obtener_estado_juego(partida_id, usuario_id, dinero):
    """Devuelve las fichas del jugador, el pozo de cada color y el total del pozo."""
    sql = """
        SELECT ficha.id AS ficha_id, ficha.color, ficha.valor,
               SUM(ficha_usuario_partida.cantidad) AS en_manos,
               COUNT(ficha_usuario_partida.id) AS jugadores
        FROM ficha_usuario_partida
        INNER JOIN partida_usuario ON partida_usuario.id = ficha_usuario_partida.partida_usuario_id
        INNER JOIN ficha ON ficha.id = ficha_usuario_partida.ficha_id
        WHERE partida_usuario.partida_id = %s
        GROUP BY ficha.id, ficha.color, ficha.valor
        ORDER BY ficha.valor
    """
    colores = selectDB(CONFIG_DB, sql, (partida_id,), dictionary=True)
    estado = None

    if colores is not None:
        valores = []

        for color in colores:
            valores.append(color["valor"])

        # Lo que recibió cada jugador al empezar sale del mismo cálculo del reparto.
        iniciales = calcular_reparto(valores, dinero)
        mis_fichas = buscar_mis_fichas(partida_id, usuario_id)
        total_pozo = 0

        for i in range(len(colores)):
            color = colores[i]
            # Nombre de la clase CSS de la ficha: "Blanca" -> "ficha-blanca".
            color["codigo"] = color["color"].lower()
            repartidas = iniciales[i] * color["jugadores"]
            color["pozo"] = repartidas - int(color["en_manos"])
            color["mias"] = mis_fichas.get(color["ficha_id"], 0)
            color["valor_texto"] = formato_corto(color["valor"])
            total_pozo = total_pozo + color["pozo"] * color["valor"]

        estado = {
            "colores": colores,
            "total_pozo": total_pozo,
            "total_pozo_texto": formato_plata(total_pozo),
        }

    return estado


def buscar_mis_fichas(partida_id, usuario_id):
    """Devuelve un diccionario {ficha_id: cantidad} con las fichas del jugador."""
    sql = """
        SELECT ficha_usuario_partida.ficha_id, ficha_usuario_partida.cantidad
        FROM ficha_usuario_partida
        INNER JOIN partida_usuario ON partida_usuario.id = ficha_usuario_partida.partida_usuario_id
        WHERE partida_usuario.partida_id = %s AND partida_usuario.usuario_id = %s
    """
    filas = selectDB(CONFIG_DB, sql, (partida_id, usuario_id))
    fichas = {}

    if filas is not None:
        for fila in filas:
            fichas[fila[0]] = fila[1]

    return fichas


def formato_corto(valor):
    """Escribe valores grandes en forma corta: 100000 → "100K"."""
    texto = str(valor)

    if valor >= 100000 and valor % 1000 == 0:
        texto = str(valor // 1000) + "K"

    return texto


def apostar(partida_id, usuario_id, datos):
    """Pasa fichas del jugador al pozo. Devuelve (resultado, mensaje)."""
    ficha_id = convertir_entero(datos.get("ficha_id", ""))
    cantidad = convertir_entero(datos.get("cantidad", ""))
    mis_fichas = buscar_mis_fichas(partida_id, usuario_id)
    resultado = False
    mensaje = ""

    if ficha_id is None or ficha_id not in mis_fichas:
        mensaje = "Elegí una ficha para apostar."
    elif cantidad is None or cantidad <= 0:
        mensaje = "Ingresá cuántas fichas querés apostar."
    elif cantidad > mis_fichas[ficha_id]:
        mensaje = "No tenés tantas fichas de ese color."
    else:
        filas = actualizar_mis_fichas(partida_id, usuario_id, ficha_id, mis_fichas[ficha_id] - cantidad)

        if filas is None:
            mensaje = "No se pudo registrar la apuesta."
        else:
            resultado = True
            mensaje = "✓ Apostaste " + str(cantidad) + " ficha(s) al pozo."

    return resultado, mensaje


def entregar_pozo(partida_id, datos, jugadores, dinero):
    """El anfitrión le entrega todas las fichas del pozo al jugador que ganó la mano.

    Solo el anfitrión llama a esta función (lo controla la ruta en app.py), así
    nadie puede quedarse con el pozo por su cuenta.
    """
    ganador_id = convertir_entero(datos.get("ganador_id", ""))
    ganador = None
    resultado = False
    mensaje = "No se pudo entregar el pozo."

    for jugador in jugadores:
        if jugador["id"] == ganador_id and jugador["posicion"] != 0:
            ganador = jugador

    if ganador is None:
        mensaje = "Elegí a qué jugador le entregás el pozo."
    else:
        estado = obtener_estado_juego(partida_id, ganador_id, dinero)

        if estado is not None and estado["total_pozo"] == 0:
            mensaje = "El pozo está vacío, no hay nada para entregar."
        elif estado is not None:
            resultado = True

            for color in estado["colores"]:
                if color["pozo"] > 0:
                    nueva_cantidad = color["mias"] + color["pozo"]
                    filas = actualizar_mis_fichas(partida_id, ganador_id, color["ficha_id"], nueva_cantidad)

                    if filas is None:
                        resultado = False

            if resultado:
                mensaje = "✓ " + ganador["usuario"] + " se llevó el pozo de " + estado["total_pozo_texto"] + "."

    return resultado, mensaje


def actualizar_mis_fichas(partida_id, usuario_id, ficha_id, cantidad):
    sql = """
        UPDATE ficha_usuario_partida
        SET cantidad = %s
        WHERE ficha_id = %s
          AND partida_usuario_id = (
              SELECT id FROM partida_usuario WHERE partida_id = %s AND usuario_id = %s
          )
    """
    filas = updateDB(CONFIG_DB, sql, (cantidad, ficha_id, partida_id, usuario_id))
    return filas
