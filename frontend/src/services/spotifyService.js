const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

/**
 * Obtiene los artistas principales de un usuario desde Spotify.
 * @param {string} idSpotify ID unico asignado al usuario por Spotify
 * @returns {Promise<Array>} Una promesa que se resuelve en un array con los artistas principales del usuario.
 */
export async function getTopArtists(idSpotify) {
    try {
        const response = await fetch(`${BACKEND_URL}/api/spotify/${idSpotify}/top-artists`);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || 'Fallo de conexión al cargar los artistas desde Spotify.');
        }

        return await response.json();
    } catch (error) {
        console.error('Error en getTopArtists:', error);
        throw error;
    }
}

/**
 * Obtiene artistas recomendados basados en el Top de Spotify del usuario (vía Deezer).
 * @param {string} idSpotify ID unico asignado al usuario por Spotify
 * @returns {Promise<Array>} Lista de artistas recomendados con imagen y artista base.
 */
export async function getRecommendedArtists(idSpotify) {
    const response = await fetch(
        `${BACKEND_URL}/api/events/recommended-artists?id_spotify=${encodeURIComponent(idSpotify)}`
    );

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'No se pudieron cargar los artistas recomendados.');
    }

    return await response.json();
}