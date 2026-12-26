# BoardScore — Aplicación con Flask y MySQL

**BoardScore** is a web app to keep score in board-game tournaments with friends.
A host creates a room, players join with a 6-digit code, and the app records each
round (podium mode or poker-style chips mode) and shows live standings and final results.

- **Stack:** Python (Flask), MySQL, Jinja templates, HTML, CSS, JavaScript (fetch API)
- **Features:** player and admin roles, rooms with join codes, game library and favorites,
  podium and chip modes, statistics, and an admin panel for users, games, and avatars
- **Context:** team project for the Web and Mobile Programming course, Artificial
  Intelligence Engineering, Pontificia Universidad Católica Argentina (UCA), 2026

---


Esta carpeta convierte las pantallas de `BoardScoreUSER` y `BoardScoreADMIN_nuevo`
en una sola aplicación Flask conectada a la base `BoardScore`. Sigue la misma
organización que el ejemplo `08_turnos_integrado` de la materia.

## Antes de la primera vez

1. Abrir XAMPP y prender **MySQL**.
2. En phpMyAdmin, entrar a la base **BoardScore** → pestaña **SQL** y ejecutar
   **una sola vez** el archivo `02_boardscore_cambios.sql`. Agrega:
   - en `usuario`, las columnas `activo` (para bloquear) y `fecha_registro`;
   - la tabla `sala_usuario` (quiénes están en cada sala).
3. Tener instalados Flask y el conector de MySQL:

   ```bash
   python3 -m pip install Flask mysql-connector-python
   ```

## Ejecutar

En una terminal ubicada en esta carpeta:

```bash
python3 app.py
```

Abrir `http://127.0.0.1:5000/`. Para apagar el servidor: **Control + C**.

Para probar la app, registrá un usuario desde `/registro`. Para entrar al panel de
administración (`/admin`) hace falta un usuario con rol de administrador en la base.
El login detecta el rol: un administrador entra directo al panel.

## Estructura

```text
BoardScoreApp/
├── app.py                 rutas Flask: sesión, formularios y qué pantalla mostrar
├── config.py              conexión a MySQL, reglas de validación, puntos por puesto, fichas
├── modulos/
│   ├── usuarios.py        login, registro, perfil, avatares, bloqueo
│   ├── salas.py           crear sala, unirse con código, participantes, resultados
│   ├── juegos.py          biblioteca, favoritos, catálogo del admin, revisión
│   ├── partidas.py        crear partidas, podio, estadísticas
│   ├── fichas.py          validación y reparto de fichas, pozo (antes era JavaScript)
│   └── validaciones.py    reglas de usuario, mail y contraseña
├── utilidades/            _mysql_db.py y request_utils.py de la materia, sin cambios
├── templates/             pantallas del jugador (Jinja)
│   └── admin/             pantallas del panel de administración
└── static/                css y js del jugador; static/admin para el panel
```

## Recorrido del juego

1. **Lobby**: crear una sala (se genera un código de 6 números) o unirse con un código.
2. **Sala de espera**: el anfitrión ve los participantes y elige el juego; los
   demás tocan «Actualizar estado» para ver si ya arrancó.
3. **Modo Podio**: se crea la partida y cada jugador carga su posición (puede repetir la de otro si empataron).
   El anfitrión revisa, corrige si hace falta y toca "Guardar Resultados": recién ahí la ronda suma puntos.
4. **Modo Fichas**: el anfitrión configura las fichas. «Calcular distribución»
   usa **fetch**: Python valida, calcula el reparto y devuelve la tabla en HTML
   (`/fichas/calcular`). «Confirmar y empezar» guarda el reparto. En el juego se
   apuesta al pozo y el anfitrión entrega el pozo al que gana cada mano; al terminar, cada uno carga su posición y el anfitrión guarda los resultados.
### Dónde se usa fetch (sin recargar la página)

Mismo patrón que el ejemplo "09 - fetch" de la materia: el formulario se manda
con `fetch(formulario.action, {method: "POST", body: new FormData(formulario)})`,
Flask devuelve un template parcial (empieza con `_`) y JavaScript lo pone con `innerHTML`.

| Pantalla | Acción | Ruta | Devuelve |
|---|---|---|---|
| Configurar fichas | Calcular distribución | `POST /fichas/calcular` | `_reparto_fichas.html` |
| Juego con fichas | Apostar | `POST /partidas/<id>/apostar` | `_juego_fichas.html` |
| Juego con fichas | Entregar el pozo (anfitrión) | `POST /partidas/<id>/entregar-pozo` | `_juego_fichas.html` |
| Juego con fichas | Actualizar | `GET /partidas/<id>/juego/estado` | `_juego_fichas.html` |
| Podio | Cargar mi posición | `POST /partidas/<id>/posicion` | `_podio_jugador.html` |
| Podio | Guardar resultados (anfitrión) | `POST /partidas/<id>/resultados` | `_podio_anfitrion.html` |
| Podio | Actualizar | `GET /partidas/<id>/podio/estado` | el parcial que corresponda |

Si sale bien responde 200; si los datos están mal, 400 (con el mensaje adentro);
si no es el anfitrión, 403; si se cerró la sesión, 401.

5. **Terminar torneo**: cierra la sala y muestra los resultados finales con los
   puntos de `PUNTOS_POR_PUESTO` (config.py).

## Fichas sin columnas nuevas

- El valor de cada ficha en una partida se guarda en la tabla `ficha` (color y
  valor). Si la combinación no existe, se agrega una fila.
- El pozo no se guarda: se calcula como fichas repartidas menos las que tienen
  los jugadores en `ficha_usuario_partida`.
