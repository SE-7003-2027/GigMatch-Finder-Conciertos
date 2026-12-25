/* 
 Script para la creacion de la base de datos de Gigmatch
 */
-- Creacion del esquema
DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;
------------- TABLAS CON SOLO LLAVES PRIMARIAS -----------------
--  Tabla: usuario
CREATE TABLE usuario(
    idSpotify VARCHAR(100),
    nombre VARCHAR(100)
);
-- Restricciones usuario
-- Dominio
ALTER TABLE usuario
ALTER COLUMN idSpotify
SET NOT NULL;
ALTER TABLE usuario
ALTER COLUMN nombre
SET NOT NULL;
ALTER TABLE usuario
ADD CONSTRAINT usuario_nombre_letras CHECK(nombre <> '');
-- Entidad
ALTER TABLE usuario
ADD CONSTRAINT usuario_pkey PRIMARY KEY (idSpotify);
-- Comentarios
COMMENT ON TABLE usuario IS 'Tabla que almacena la informacion general de los usuarios.';
COMMENT ON COLUMN usuario.idSpotify IS 'Identificador unico de el usuario en Spotify.';
COMMENT ON COLUMN usuario.nombre IS 'Nombre del usuario.';
COMMENT ON CONSTRAINT usuario_pkey ON usuario IS 'Llave primaria de la tabla usuario.';
COMMENT ON CONSTRAINT usuario_nombre_letras ON usuario IS 'Restriccion CHECK que evita que el nombre este vacio.';
------------- TABLAS CON LLAVES PRIMARIAS Y FORANEAS -----------------
--  Tabla: token
CREATE TABLE token (
    idSpotify VARCHAR(100),
    accessToken TEXT,
    refreshToken TEXT,
    expiresAt TIMESTAMP
);
-- Restricciones token
-- Dominio
ALTER TABLE token
ALTER COLUMN idSpotify
SET NOT NULL;
ALTER TABLE token
ALTER COLUMN accessToken
SET NOT NULL;
ALTER TABLE token
ALTER COLUMN refreshToken
SET NOT NULL;
ALTER TABLE token
ALTER COLUMN expiresAt
SET NOT NULL;
-- Entidad (idSpotify funciona como PK garantizando la relacion 1 a 1)
ALTER TABLE token
ADD CONSTRAINT token_pkey PRIMARY KEY (idSpotify);
-- Referencial
ALTER TABLE token
ADD CONSTRAINT token_fkey_idSpotify FOREIGN KEY (idSpotify) REFERENCES usuario(idSpotify) ON DELETE CASCADE ON UPDATE CASCADE;
-- Comentarios
COMMENT ON TABLE token IS 'Tabla que almacena las credenciales de acceso de Spotify cifradas';
COMMENT ON COLUMN token.idSpotify IS 'ID de Spotify del usuario (PK y FK).';
COMMENT ON COLUMN token.accessToken IS 'Token de acceso cifrado para consumir APIs.';
COMMENT ON COLUMN token.refreshToken IS 'Token de refresco cifrado para renovar la sesion.';
COMMENT ON COLUMN token.expiresAt IS 'Fecha y hora exacta en la que el accessToken pierde validez.';
COMMENT ON CONSTRAINT token_pkey ON token IS 'Llave primaria de la tabla token.';
-- Tabla: ubicacion
CREATE TABLE ubicacion(
    idSpotify VARCHAR(100),
    ciudad VARCHAR(100),
    codigoPais CHAR(2),
    latitud NUMERIC(9, 6),
    longitud NUMERIC(9, 6)
);
-- Restricciones ubicacion
-- Dominio
ALTER TABLE ubicacion
ALTER COLUMN idSpotify
SET NOT NULL;
ALTER TABLE ubicacion
ALTER COLUMN codigoPais
SET NOT NULL;
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_ciudad_no_vacia CHECK (
        ciudad IS NULL
        OR TRIM(ciudad) <> ''
    );
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_pais_iso CHECK (codigoPais ~ '^[A-Z]{2}$');
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_latitud_rango CHECK (
        latitud BETWEEN -90 AND 90
    );
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_longitud_rango CHECK (
        longitud BETWEEN -180 AND 180
    );
-- Entidad (relacion 1 a 1 con usuario)
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_pkey PRIMARY KEY (idSpotify);
-- Referencial
ALTER TABLE ubicacion
ADD CONSTRAINT ubicacion_fkey_idSpotify FOREIGN KEY (idSpotify) REFERENCES usuario(idSpotify) ON DELETE CASCADE ON UPDATE CASCADE;
-- Comentarios
COMMENT ON TABLE ubicacion IS 'Tabla que almacena la ubicacion del usuario para filtrar conciertos en Ticketmaster.';
COMMENT ON COLUMN ubicacion.idSpotify IS 'ID de Spotify del usuario (PK y FK).';
COMMENT ON COLUMN ubicacion.ciudad IS 'Nombre de la ciudad del usuario (ej. Mexico City).';
COMMENT ON COLUMN ubicacion.codigoPais IS 'Codigo ISO 3166-1 alpha-2 del pais en mayusculas (ej. MX, US).';
COMMENT ON COLUMN ubicacion.latitud IS 'Latitud geografica opcional para busquedas por radio.';
COMMENT ON COLUMN ubicacion.longitud IS 'Longitud geografica opcional para busquedas por radio.';
COMMENT ON CONSTRAINT ubicacion_pkey ON ubicacion IS 'Llave primaria de la tabla ubicacion.';