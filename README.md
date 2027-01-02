<div align="center">
  <h1>🎸 GigMatch</h1>
  <p><em>"In a world where everything is being digitized, don't forget the magic of live music!"</em></p>

  [![Status](https://img.shields.io/badge/Status-Functional%20MVP-success.svg)](#-project-status)
  [![Español](https://img.shields.io/badge/Readme-Español-blueviolet.svg)](README_es.md)
</div>

Within every passion, there is an artist who inspires you. **GigMatch** was born to centralize the local music scene, ensuring you never again miss the raw energy of a live stage.

**Discover local concerts and musical events, connecting directly with your favorite artists.**

---

## 🚀 Project Status
**GigMatch** is a **functional and operational MVP** that fosters user connection with live music. It is in a stable stage, open to optimizations and new features that enrich the user experience.

### 📍 What's Live Today
Currently, **GigMatch** integrates a complete flow that starts by recognizing the user's musical taste to determine events of interest through:

- **Spotify Authentication:** Sign in via OAuth 2.0 and secure session management.
- **Music Profile:** Extraction and display of the user's top artists.
- **Music Recommendations:** Integration with MetaBrainz ListenBrainz API to suggest similar artists and expand event discovery.
- **Geolocation:** Automatic location detection and manual selection to manage geographic preferences.
- **Upcoming Concerts:** Connection to the Ticketmaster Discovery API and a complete flow for browsing and redirecting to ticket purchases.

### 🎯 Expected Contributions
To continuously improve the user experience, the project is open to contributions; some suggested areas for improvement include:

- **Integration Optimization:** Improving response times and query accuracy across Spotify, MetaBrainz, and Ticketmaster.
- **Direct Search:** Adding a search bar to look up concerts at specific venues or by individual artists.

## 🛠️ Technologies
| Layer | Technologies | Responsibility |
| :--- | :--- | :--- |
| **Frontend** | React, Vite, JavaScript | GUI and API consumption |
| **Backend** | Python, FastAPI, Uvicorn | REST API, authentication, and external service integration |
| **Database** | PostgreSQL, Docker Compose | User persistence and encrypted sessions |
| **Quality & CI/CD** | Pytest, Postman, GitHub Actions | Automated testing, API validation, and integration workflows |


### 🔌 External Integrations (APIs)
* **[Spotify Web API](https://developer.spotify.com/documentation/web-api):** OAuth 2.0 authentication and user listening history extraction.
* **[MetaBrainz ListenBrainz](https://metabrainz.org/):** Recommendation and retrieval of "Similar Artists".
* **[Ticketmaster Discovery API](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/):** Search for concerts, festivals, and ticket availability.
* **[IP API](https://ip-api.com/docs):** User geolocation to recommend nearby events.



## ⚙️ Installation and Local Setup

### ✅ Prerequisites
- **[Python 3.12+](https://www.python.org/downloads/)** (with `venv` support)
- **[Node.js (LTS)](https://nodejs.org/)** and `npm`
- **[Docker and Docker Compose](https://docs.docker.com/get-docker/)**

### 👷 Initial Setup
Clone the repository and create the environment variable files:
- `backend/.env` file using the [`backend/.env.example`](backend/.env.example) template as a reference. 
- `frontend/.env` file using the [`frontend/.env.example`](frontend/.env.example) template as a reference. 

Then, expand the instructions for your operating system:

> **Note:** If your workflow uses **WSL 2**, follow the commands under the **Linux** tab and make sure to enable WSL integration in *Docker Desktop > Settings > Resources > WSL Integration*.

<details>
<summary><img src="https://img.shields.io/badge/Linux-d3d3d3?style=flat-square&logo=linux&logoColor=black" alt="Linux"></summary>

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```
</details>

<details>
<summary><img src="https://img.shields.io/badge/macOS-d3d3d3?style=flat-square&logo=apple&logoColor=black" alt="macOS"></summary>

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```
</details>

<details>
<summary><img src="https://img.shields.io/badge/Windows-d3d3d3?style=flat-square&logo=windows&logoColor=black" alt="Windows"></summary>

For **PowerShell**:

```powershell
# Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

</details>



### 🎶 Starting the System
The project runs three simultaneous services in local development and requires **two open terminals**:

#### Terminal for Database and Backend
From the `backend/` directory, start PostgreSQL and activate the virtual environment before launching the server:

```bash
cd backend

# Start the PostgreSQL database (port 5432)
docker compose up -d

# Activate the virtual environment
source venv/bin/activate        # Linux / macOS / WSL
# .\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# Start the FastAPI server (port 8000)
uvicorn main:app --reload
```

#### Terminal for Frontend
In a new terminal, navigate to the `frontend/` directory and start the GUI:

```bash
cd frontend

# React + Vite client (port 5173)
npm run dev
```

Once the services are running, with the default configuration the application will be available at [`http://localhost:5173`](http://localhost:5173) and the interactive API documentation (Swagger) at [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs). If you modified the ports or hosts in your environment variables, refer to the URLs configured locally.

> **Note:** When finished, stop the database container by running `docker compose stop` inside `backend/` (or `docker compose down` to remove the container while preserving the volume data).

### 💻 Running Tests
Requires a **third terminal** with the virtual environment activated inside `backend/`:

```bash
cd backend

# Activate the virtual environment
source venv/bin/activate        # Linux / macOS / WSL
# .\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# Run the tests
pytest
```


## 📋 Project Management
Requirement and task tracking is managed through [GitHub Projects](https://github.com/orgs/SE-7003-2027/projects/1).

## 🤝 Contributing

If you're interested in contributing to GigMatch, please make sure to read our [Contributing Guide](CONTRIBUTING.md) **before submitting a pull request**.

### 👥 Team & Contributors

<a href="https://github.com/SE-7003-2027/GigMatch-Finder-Conciertos/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=SE-7003-2027/GigMatch-Finder-Conciertos" alt="Contributors" />
</a>