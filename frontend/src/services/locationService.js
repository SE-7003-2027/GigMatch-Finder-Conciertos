import { lanzarErrorHttp } from './errorService.js';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;
const ID_SERVICE = 'location';
const LIM_DE_CIUDADES_DEFAULT = 100;

/**
 * Devuelve la ubicacion guardada del usuario o `null` si no hay registro (404).
 * @throws {ServiceError | Error} Si ocurre un error HTTP distinto a 404
 */
export async function getUbicacionUsuario(idSpotify) {
    const res = await fetch(`${BACKEND_URL}/api/location/user/${encodeURIComponent(idSpotify)}`);
    if (res.status === 404) return null;
    if (!res.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            res,
            'Error al obtener la ubicación guardada',
            'getUbicacionUsuario'
        );
    }
    return res.json();
}

/**
 * Detecta la ubicación aproximada del usuario mediante su IP.
 */
export async function detectarUbicacionIP() {
    const res = await fetch(`${BACKEND_URL}/api/location/detect`);
    if (!res.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            res,
            'No se pudo detectar la ubicación por IP',
            'detectarUbicacionIP'
        );
    }
    return res.json();
}

/**
 * Registra o actualiza la preferencia de ubicacion del usuario.
 */
export async function guardarUbicacionUsuario(idSpotify, ubicacion) {
    const res = await fetch(`${BACKEND_URL}/api/location/user/${encodeURIComponent(idSpotify)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            codigoPais: ubicacion.codigoPais,
            ciudad: ubicacion.ciudad || null,
            lat: ubicacion.lat ?? null,
            lon: ubicacion.lon ?? null,
        }),
    });
    if (!res.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            res,
            'Error al guardar la ubicación',
            'guardarUbicacionUsuario'
        );
    }
    return res.json();
}

/**
 * Devuelve la lista de paises disponibles para conciertos.
 */
export async function getPaises() {
    const res = await fetch(`${BACKEND_URL}/api/location/countries`);
    if (!res.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            res,
            'Error al cargar países',
            'getPaises'
        );
    }
    return res.json();
}

/**
 * Devuelve las ciudades de un pais dado el codigo de su pais.
 */
export async function getCiudades(codigoPais, limite = LIM_DE_CIUDADES_DEFAULT) {
    const res = await fetch(
        `${BACKEND_URL}/api/location/countries/${encodeURIComponent(codigoPais)}/cities?limite=${limite}`
    );
    if (!res.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            res,
            'Error al cargar ciudades',
            'getCiudades'
        );
    }
    return res.json();
}