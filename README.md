# Docker Full-Stack Application (Node.js/Express + Flask)

**Student / Author:** Gajjala Shivani Reddy  
**Assignment:** Tutedude DevOps — Docker Assignment  
**Reference Repository:** https://github.com/Toto3107/flaskp

## Project Structure

```text
Docker_Shivani/
├── backend/
│   ├── app.py              # Flask REST API (/health, /submit, /submittodoitem, /process, /submissions)
│   ├── requirements.txt    # Flask==3.1.3
│   ├── Dockerfile          # Python 3.12-slim container image
│   └── .dockerignore
├── frontend/
│   ├── server.js           # Node.js + Express server & backend proxy
│   ├── package.json        # Express dependency
│   ├── package-lock.json
│   ├── Dockerfile          # Node 20-alpine container image
│   ├── .dockerignore
│   └── public/
│       ├── index.html      # To-Do Item Form (Flask Assignment 2 style)
│       └── style.css       # Modern responsive styling
├── docker-compose.yaml     # Multi-container orchestration on bridge network `app-network`
├── .gitignore              # Excludes node_modules, venv, __pycache__, .vscode, .env, logs
├── README.md
├── REPO_AND_DOCKER_LINKS.txt
├── screenshots/            # Real terminal and browser verification screenshots
└── Docker_Shivani_Documentation.docx
```

## Architecture

- **Frontend (`express-frontend`)**: Runs on port `3000`. Serves the To-Do Item HTML form and proxies API requests (`/api/submit`, `/api/process`, `/api/submissions`, `/health`) to `BACKEND_URL` (`http://backend:5000` in Docker Compose).
- **Backend (`flask-backend`)**: Runs on port `5000`. Validates and processes form submissions, persists records to `/app/data/submissions.json` (mounted to Docker volume `backend-data`), and exposes `/health`, `/submit`, `/submittodoitem`, `/process`, and `/submissions`.
- **Network (`app-network`)**: Custom Docker bridge network connecting both services via Docker DNS.

## Running Locally (Without Docker)

```powershell
# Terminal 1 - Start Flask Backend
cd backend
pip install -r requirements.txt
python app.py

# Terminal 2 - Start Express Frontend
cd frontend
npm install
npm start
```

Open `http://localhost:3000` in your browser.

## Running with Docker & Docker Compose

```powershell
# Build and start both containers on the shared bridge network
docker compose up --build -d

# Check container status and network
docker compose ps
docker network ls

# View logs
docker compose logs -f

# Stop and remove containers
docker compose down
```

## Pushing Images to Docker Hub

Replace `<dockerhub-username>` with your Docker Hub username:

```powershell
docker login

docker build -t <dockerhub-username>/docker-shivani-backend:latest ./backend
docker build -t <dockerhub-username>/docker-shivani-frontend:latest ./frontend

docker push <dockerhub-username>/docker-shivani-backend:latest
docker push <dockerhub-username>/docker-shivani-frontend:latest
```

## Pushing Code to GitHub

```powershell
git init
git add .
git commit -m "Initial commit: Containerized Express frontend and Flask backend with Docker Compose"
git branch -M main
git remote add origin https://github.com/GajjalaShivaniReddy/docker-fullstack-assignment.git
git push -u origin main
```
