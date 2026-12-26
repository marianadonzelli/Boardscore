-- =============================================================================
-- BoardScore - Cambios en la base para la parte de Python (Flask)
-- Agrega solo lo que la app necesita guardar y que todavía no tenía lugar en
-- las tablas. No borra ni modifica ningún dato existente.
--
-- Cómo usarlo: phpMyAdmin → base BoardScore → pestaña SQL → pegar todo → Continuar.
-- Se corre UNA sola vez.
-- =============================================================================

USE BoardScore;

-- -----------------------------------------------------------------------------
-- 1. USUARIO: estado (activo o bloqueado) y fecha de registro
--    Pantalla: Admin → Usuarios (columnas "Registro" y "Estado", botón Bloquear).
--    Un usuario con activo = FALSE no puede iniciar sesión.
-- -----------------------------------------------------------------------------
ALTER TABLE usuario
  ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE,
  ADD COLUMN fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP;


-- -----------------------------------------------------------------------------
-- 2. SALA_USUARIO: quiénes están en cada sala
--    Pantallas: Sala de espera del anfitrión y del jugador ("Participantes").
--    Se carga cuando alguien crea la sala o se une con el código.
--    Con estos datos se sabe quiénes juegan cada partida de la sala.
-- -----------------------------------------------------------------------------
CREATE TABLE sala_usuario (
  id INT AUTO_INCREMENT PRIMARY KEY,
  sala_id INT NOT NULL,
  usuario_id INT NOT NULL,
  fecha_union DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_sala_usuario UNIQUE (sala_id, usuario_id),
  CONSTRAINT fk_sala_usuario_sala
    FOREIGN KEY (sala_id) REFERENCES sala(id),
  CONSTRAINT fk_sala_usuario_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuario(id)
);

-- Datos para las salas que ya existen: el creador de cada sala...
INSERT INTO sala_usuario (sala_id, usuario_id, fecha_union)
SELECT id, usuario_id, fecha_creacion
FROM sala;

-- ...y los que jugaron alguna partida en ella (INSERT IGNORE saltea a los que
-- ya se cargaron arriba, porque la combinación sala + usuario es única).
INSERT IGNORE INTO sala_usuario (sala_id, usuario_id, fecha_union)
SELECT DISTINCT partida.sala_id, partida_usuario.usuario_id, partida.fecha_hora
FROM partida_usuario
INNER JOIN partida ON partida.id = partida_usuario.partida_id;


-- -----------------------------------------------------------------------------
-- 3. PARTIDA: si el anfitrión ya revisó y guardó los resultados de la ronda
--    Pantalla: Podio del anfitrión (botón "Guardar Resultados").
--    Cada jugador propone su puesto; el anfitrión corrige si hace falta y guarda.
--    Recién ahí la ronda suma puntos y se puede jugar la siguiente.
-- -----------------------------------------------------------------------------
ALTER TABLE partida
  ADD COLUMN confirmada BOOLEAN NOT NULL DEFAULT FALSE;

-- Las partidas que ya estaban cargadas se toman como confirmadas.
UPDATE partida SET confirmada = TRUE;
