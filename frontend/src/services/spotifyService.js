import { lanzarErrorHttp, ServiceError } from './errorService.js';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;
const ID_SERVICE = 'spotify';
const isDev = import.meta.env.DEV;

/**
 * Obtiene los artistas principales de un usuario desde Spotify.
 * @param {string} idSpotify ID unico asignado al usuario por Spotify
 * @returns {Promise<Array>} Una promesa que se resuelve en un array con los artistas principales del usuario.
 * @throws {ServiceError | Error}
 */
export async function getTopArtists(idSpotify) {
    try {
        const response = await fetch(`${BACKEND_URL}/api/spotify/${idSpotify}/top-artists`);

        if (!response.ok) {
            await lanzarErrorHttp(
                ID_SERVICE,
                response,
                'No fue posible obtener tu top de artistas desde Spotify.',
                'getTopArtists'
            );
        }

        return await response.json();
    } catch (error) {
        if (error instanceof ServiceError) {
            throw error;
        }
        if (isDev) {
            console.error(`[${ID_SERVICE}] getTopArtists fallo de red o parsing:`, error);
        }
        throw new ServiceError('Estás sin conexión.', error);
    }
}

/**
 * Obtiene artistas recomendados basados en el Top de Spotify del usuario (vía Deezer).
 * @param {string} idSpotify ID unico asignado al usuario por Spotify
 * @returns {Promise<Array>} Lista de artistas recomendados con imagen y artista base.
 * @throws {ServiceError | Error}
 */
export async function getRecommendedArtists(idSpotify) {
    const response = await fetch(
        `${BACKEND_URL}/api/events/recommended-artists?id_spotify=${encodeURIComponent(idSpotify)}`
    );

    if (!response.ok) {
        await lanzarErrorHttp(
            ID_SERVICE,
            response,
            'No se pudieron cargar los artistas recomendados.',
            'getRecommendedArtists'
        );
    }

    return await response.json();
}