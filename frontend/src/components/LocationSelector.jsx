import { useEffect, useRef, useState } from 'react';
import {
    detectarUbicacionIP,
    getCiudades,
    getPaises,
    getUbicacionUsuario,
    guardarUbicacionUsuario,
} from '../services/locationService';

export default function LocationSelector({ idSpotify, onUbicacionChange }) {
    const [ubicacion, setUbicacion] = useState(null);
    const [abierto, setAbierto] = useState(false);
    const [cargando, setCargando] = useState(true);
    const [guardando, setGuardando] = useState(false);
    const [error, setError] = useState(null);

    const [paises, setPaises] = useState([]);
    const [ciudades, setCiudades] = useState([]);
    const [paisSeleccionado, setPaisSeleccionado] = useState('');
    const [ciudadSeleccionada, setCiudadSeleccionada] = useState('');

    const dropdownRef = useRef(null);

    // 1. Cargar ubicación inicial: BD -> si no existe (404), detectar por IP y guardar
    useEffect(() => {
        if (!idSpotify) return;

        const inicializar = async () => {
            setCargando(true);
            setError(null);
            try {
                let actual = await getUbicacionUsuario(idSpotify);

                if (!actual) {
                    const detectada = await detectarUbicacionIP();
                    actual = await guardarUbicacionUsuario(idSpotify, detectada);
                }

                setUbicacion(actual);
                onUbicacionChange?.(actual);
            } catch (err) {
                console.error('Error al inicializar ubicación:', err);
                setError('NO SE PUDO DETECTAR TU UBICACIÓN.');
            } finally {
                setCargando(false);
            }
        };

        inicializar();
    }, [idSpotify]);

    // Cerrar ventana al hacer clic fuera
    useEffect(() => {
        const handleClickOutside = (e) => {
            if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
                setAbierto(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // 2. Abrir menú y cargar países la primera vez
    const handleAbrirMenu = async () => {
        const nuevoEstado = !abierto;
        setAbierto(nuevoEstado);

        if (nuevoEstado) {
            setError(null);
            setPaisSeleccionado(ubicacion?.codigoPais || 'MX');
            setCiudadSeleccionada(ubicacion?.ciudad || '');

            if (paises.length === 0) {
                try {
                    const lista = await getPaises();
                    setPaises(lista);
                } catch {
                    setError('ERROR AL CARGAR PAÍSES.');
                }
            }
        }
    };

    // 3. Cargar ciudades al cambiar el país
    useEffect(() => {
        if (!abierto || !paisSeleccionado) return;

        const cargarCiudades = async () => {
            try {
                const lista = await getCiudades(paisSeleccionado);
                setCiudades(lista);
            } catch {
                setCiudades([]);
            }
        };

        cargarCiudades();
    }, [abierto, paisSeleccionado]);

    // Guardar selección manual en BD
    const handleGuardar = async (e) => {
        e.preventDefault();
        if (!paisSeleccionado) return;

        setGuardando(true);
        setError(null);
        try {
            const ciudadObj = ciudades.find((c) => c.nombre === ciudadSeleccionada);

            const guardada = await guardarUbicacionUsuario(idSpotify, {
                codigoPais: paisSeleccionado,
                ciudad: ciudadObj ? ciudadObj.nombre : null,
                lat: ciudadObj ? ciudadObj.lat : null,
                lon: ciudadObj ? ciudadObj.lon : null,
            });

            setUbicacion(guardada);
            onUbicacionChange?.(guardada);
            setAbierto(false);
        } catch {
            setError('NO SE PUDO GUARDAR LA UBICACIÓN.');
        } finally {
            setGuardando(false);
        }
    };

    // Re-detectar por IP y actualizar BD
    const handleDetectarIP = async () => {
        setGuardando(true);
        setError(null);
        try {
            const detectada = await detectarUbicacionIP();
            const guardada = await guardarUbicacionUsuario(idSpotify, detectada);
            setUbicacion(guardada);
            onUbicacionChange?.(guardada);
            setAbierto(false);
        } catch {
            setError('NO SE PUDO DETECTAR POR IP.');
        } finally {
            setGuardando(false);
        }
    };

    const etiqueta = cargando
        ? 'DETECTANDO...'
        : ubicacion
            ? ubicacion.ciudad
                ? `${ubicacion.ciudad}, ${ubicacion.codigoPais}`
                : ubicacion.pais || ubicacion.codigoPais
            : 'ELEGIR UBICACIÓN';

    return (
        <div className="relative" ref={dropdownRef}>
            {/* Botón en el Header */}
            <button
                type="button"
                onClick={handleAbrirMenu}
                title="Cambiar ubicación para conciertos"
                className="text-[10px] text-[#4a1230] bg-white hover:bg-[#f5ebd6] px-4 py-3 border-2 border-[#8b1f4d] shadow-[3px_3px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none flex items-center gap-2.5 cursor-pointer transition-transform"
            >
                <svg
                    width="13"
                    height="14"
                    viewBox="0 0 11 12"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                    shapeRendering="crispEdges"
                    className="shrink-0"
                    style={{ imageRendering: 'pixelated' }}
                    aria-hidden="true"
                >
                    <path
                        d="M3 0h5v1h1v1h1v3H9v1H8v1H7v1H6v1H5V8H4V7H3V6H2V5H1V2h1V1h1V0zm1 2v2h3V2H4z"
                        fill="#8b1f4d"
                    />
                    <path d="M1 10h9v1H1v-1zm-1 1h11v1H0v-1z" fill="#8b1f4d" />
                </svg>
                <span className="max-w-[170px] truncate uppercase">{etiqueta}</span>
            </button>

            {/* Ventana desplegable retro */}
            {abierto && (
                <form
                    onSubmit={handleGuardar}
                    className="absolute right-0 mt-3 w-[320px] bg-[#d9d9d9] border-4 border-[#111111] shadow-[6px_6px_0_#111111] z-50"
                >
                    {/* Barra de título */}
                    <div className="bg-[#7b2b3a] text-white px-3 py-2 text-[9px] flex justify-between items-center border-b-2 border-[#111111]">
                        <span className="tracking-wider">UBICACIÓN</span>
                        <button
                            type="button"
                            onClick={() => setAbierto(false)}
                            className="bg-[#d9d9d9] hover:bg-white text-[#111111] border-2 border-[#111111] px-1.5 py-0.5 text-[8px] cursor-pointer"
                            aria-label="Cerrar selector de ubicación"
                        >
                            X
                        </button>
                    </div>

                    {/* Contenido */}
                    <div className="p-4 flex flex-col gap-3.5">
                        <div className="flex flex-col gap-1.5">
                            <label className="text-[8px] text-[#111111]">PAÍS</label>
                            <select
                                value={paisSeleccionado}
                                onChange={(e) => {
                                    setPaisSeleccionado(e.target.value);
                                    setCiudadSeleccionada('');
                                }}
                                className="w-full bg-[#e0cba5] text-[#111111] text-[8px] px-2.5 py-2 border-2 border-[#111111] outline-none cursor-pointer"
                                required
                            >
                                <option value="">SELECCIONA UN PAÍS</option>
                                {paises.map((p) => (
                                    <option key={p.codigo} value={p.codigo}>
                                        {p.nombre.toUpperCase()} ({p.codigo})
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div className="flex flex-col gap-1.5">
                            <label className="text-[8px] text-[#111111]">CIUDAD (OPCIONAL)</label>
                            <select
                                value={ciudadSeleccionada}
                                onChange={(e) => setCiudadSeleccionada(e.target.value)}
                                disabled={!paisSeleccionado || ciudades.length === 0}
                                className="w-full bg-[#e0cba5] text-[#111111] text-[8px] px-2.5 py-2 border-2 border-[#111111] outline-none cursor-pointer disabled:opacity-50"
                            >
                                <option value="">TODO EL PAÍS</option>
                                {ciudades.map((c) => (
                                    <option key={`${c.nombre}-${c.lat}`} value={c.nombre}>
                                        {c.nombre.toUpperCase()}
                                    </option>
                                ))}
                            </select>
                        </div>

                        {error && (
                            <p className="text-[8px] text-[#a31d37] bg-[#fdf2f4] border-2 border-[#f8b4c0] p-2 leading-relaxed">
                                {error}
                            </p>
                        )}

                        <button
                            type="button"
                            onClick={handleDetectarIP}
                            disabled={guardando}
                            className="w-full bg-[#e0cba5] hover:bg-[#ebd9b8] text-[#111111] border-2 border-[#111111] shadow-[2px_2px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none py-2 text-[8px] cursor-pointer disabled:opacity-50"
                        >
                            DETECTAR AUTOMÁTICAMENTE
                        </button>

                        <div className="flex justify-end gap-2 pt-1">
                            <button
                                type="button"
                                onClick={() => setAbierto(false)}
                                className="bg-[#d9d9d9] hover:bg-white text-[#111111] border-2 border-[#111111] shadow-[2px_2px_0_#111111] px-3 py-2 text-[8px] cursor-pointer"
                            >
                                CANCELAR
                            </button>
                            <button
                                type="submit"
                                disabled={guardando || !paisSeleccionado}
                                className="bg-[#8b1f4d] hover:bg-[#a12459] text-white border-2 border-[#111111] shadow-[2px_2px_0_#111111] active:translate-x-0.5 active:translate-y-0.5 active:shadow-none px-3.5 py-2 text-[8px] cursor-pointer disabled:opacity-50"
                            >
                                {guardando ? 'GUARDANDO...' : 'GUARDAR'}
                            </button>
                        </div>
                    </div>
                </form>
            )}
        </div>
    );
}