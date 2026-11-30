from unittest.mock import AsyncMock, MagicMock
from core.database import get_db
from core.models import Ubicacion, Usuario
from main import app

def test_listar_paises(client):
    response = client.get("api/location/countries")

    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    assert len(data) > 0
    assert "codigo" in data[0]
    assert "nombre" in data[0]

def test_resolver_ubicacion_manual_invalida(client):
    response = client.get("/api/location/resolve?pais=XX")

    assert response.status_code == 404
    assert "no válido" in response.json()["detail"].lower()

def test_listar_ciudades_validas(client):
    """Verifica la carga de ciudades para un país válido (ej. México)."""
    response = client.get("/api/location/countries/MX/cities")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert "nombre" in data[0]
    assert "lat" in data[0]

def test_resolver_ubicacion_manual_valida(client):
    """Verifica la resolución exitosa con coordenadas y radio."""
    response = client.get("/api/location/resolve?pais=MX&ciudad=mexico city")
    
    assert response.status_code == 200
    data = response.json()
    assert data["codigoPais"] == "MX"
    assert data["origen"] == "manual"
    assert "radioKm" in data
    assert data["latlong"] is not None

def _crear_mock_db(resultados_select: list):
    """
    Crea una sesión asíncrona simulada.
    Cada elemento en `resultados_select` corresponde a lo que devolverá
    `result.scalars().first()` en cada `await db.execute(...)` consecutivo.
    """
    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()

    respuestas = []
    for valor in resultados_select:
        res = MagicMock()
        res.scalars.return_value.first.return_value = valor
        respuestas.append(res)

    db.execute = AsyncMock(side_effect=respuestas)
    return db


def test_obtener_ubicacion_usuario_existente(client):
    """Devuelve 200 y los datos formateados si el usuario ya tiene ubicación en BD."""
    ubicacion_fake = Ubicacion(
        idspotify="user_123",
        ciudad="Mexico City",
        codigopais="MX",
        latitud=19.4326,
        longitud=-99.1332,
    )
    mock_db = _crear_mock_db([ubicacion_fake])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/location/user/user_123")
        assert response.status_code == 200
        data = response.json()
        assert data["codigoPais"] == "MX"
        assert data["ciudad"] == "Mexico City"
        assert data["origen"] == "bd"
        assert data["latlong"] == "19.4326,-99.1332"
        assert data["radioKm"] is not None
    finally:
        app.dependency_overrides.clear()


def test_obtener_ubicacion_usuario_no_guardada(client):
    """Devuelve 404 si el usuario aún no tiene ubicación (dispara fallback por IP en el front)."""
    mock_db = _crear_mock_db([None])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/location/user/user_nuevo")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_guardar_ubicacion_con_ciudad(client):
    """Guarda (insert) una ubicación completa con ciudad y coordenadas."""
    usuario_fake = Usuario(idspotify="user_123", nombre="Hermes")
    # 1er select: existe Usuario; 2do select: aún no existe Ubicacion
    mock_db = _crear_mock_db([usuario_fake, None])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        payload = {
            "codigoPais": "MX",
            "ciudad": "Monterrey",
            "lat": 25.6866,
            "lon": -100.3161,
        }
        response = client.put("/api/location/user/user_123", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["codigoPais"] == "MX"
        assert data["ciudad"] == "Monterrey"
        assert data["latlong"] == "25.6866,-100.3161"
        assert data["radioKm"] is not None
        mock_db.add.assert_called_once()
        mock_db.commit.assert_awaited_once()
    finally:
        app.dependency_overrides.clear()


def test_guardar_ubicacion_solo_pais(client):
    """Permite guardar 'TODO EL PAÍS' (ciudad, lat y lon en null)."""
    usuario_fake = Usuario(idspotify="user_123", nombre="Hermes")
    ubicacion_existente = Ubicacion(
        idspotify="user_123",
        ciudad="Mexico City",
        codigopais="MX",
        latitud=19.4326,
        longitud=-99.1332,
    )
    # 1er select: existe Usuario; 2do select: ya existe Ubicacion (update)
    mock_db = _crear_mock_db([usuario_fake, ubicacion_existente])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        payload = {
            "codigoPais": "LV",
            "ciudad": None,
            "lat": None,
            "lon": None,
        }
        response = client.put("/api/location/user/user_123", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["codigoPais"] == "LV"
        assert data["ciudad"] is None
        assert data["latlong"] is None
        assert data["radioKm"] is None
        mock_db.commit.assert_awaited_once()
    finally:
        app.dependency_overrides.clear()


def test_guardar_ubicacion_usuario_inexistente(client):
    """Devuelve 404 si se intenta guardar ubicación para un usuario que no existe en BD."""
    mock_db = _crear_mock_db([None])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        payload = {"codigoPais": "MX", "ciudad": "Guadalajara"}
        response = client.put("/api/location/user/no_existe", json=payload)
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_guardar_ubicacion_pais_invalido(client):
    """Devuelve 400 si el código ISO de 2 letras no corresponde a ningún país."""
    usuario_fake = Usuario(idspotify="user_123", nombre="Hermes")
    mock_db = _crear_mock_db([usuario_fake])

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        payload = {"codigoPais": "XX", "ciudad": None}
        response = client.put("/api/location/user/user_123", json=payload)
        assert response.status_code == 400
    finally:
        app.dependency_overrides.clear()