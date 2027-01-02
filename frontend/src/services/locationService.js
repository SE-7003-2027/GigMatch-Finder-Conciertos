const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;
const LIM_DE_CIUDADES_DEFAULT = 100;

export async function getUbicacionUsuario(idSpotify) {
    const res = await fetch(`${BACKEND_URL}/api/location/user/${encodeURIComponent(idSpotify)}`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error("Error al obtener la ubicación guardada");
    return res.json();
}

export async function detectarUbicacionIP() {
    const res = await fetch(`${BACKEND_URL}/api/location/detect`);
    if (!res.ok) throw new Error("No se pudo detectar la ubicación por IP");
    return res.json();
}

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
    if (!res.ok) throw new Error("Error al guardar la ubicación");
    return res.json();
}

export async function getPaises() {
    const res = await fetch(`${BACKEND_URL}/api/location/countries`);
    if (!res.ok) throw new Error("Error al cargar países");
    return res.json();
}

export async function getCiudades(codigoPais, limite = LIM_DE_CIUDADES_DEFAULT) {
    const res = await fetch(
        `${BACKEND_URL}/api/location/countries/${encodeURIComponent(codigoPais)}/cities?limite=${limite}`
    );
    if (!res.ok) throw new Error("Error al cargar ciudades");
    return res.json();
}