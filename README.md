# CV Extractor – Application d’Extraction Automatique de CV (Full Python, sans IA)

Mini-application full Python :
- Frontend : Streamlit (port 8501)
- Backend : FastAPI (port 8000)
- Extraction sans IA (règles + regex) : nom, prénom, email, téléphone, diplôme principal
- Téléchargement du JSON final côté frontend
- Docker compose : backend + frontend
- Tests unitaires : email, téléphone, diplôme

## Arborescence

\`\`\`
cv-extractor/
  backend/
  frontend/
  docker/
  tests/
  docker-compose.yml
  README.md
\`\`\`

## Lancement en local

### Backend

Depuis la racine du projet :

\`\`\`bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
\`\`\`

API : http://localhost:8000

### Frontend

Dans un autre terminal, toujours depuis la racine :

\`\`\`bash
source .venv/bin/activate
pip install -r frontend/requirements.txt
streamlit run frontend/app.py --server.port 8501
\`\`\`

UI : http://localhost:8501

## Tests unitaires

\`\`\`bash
pip install pytest
pytest
\`\`\`

## Docker

Depuis la racine :

\`\`\`bash
docker-compose up --build
\`\`\`

- Backend : http://localhost:8000
- Frontend : http://localhost:8501

## Endpoint API

### POST /api/v1/upload-cv

Entrée : fichier PDF/DOCX (multipart form-data, champ: file)

Exemple cURL :

\`\`\`bash
curl -X POST "http://localhost:8000/api/v1/upload-cv" -F "file=@mon_cv.pdf"
\`\`\`

Réponse :

\`\`\`json
{
  "first_name": "Alain",
  "last_name": "Bernard",
  "email": "xxxx@gmail.com",
  "phone": "+336xxxxxxx",
  "degree": "Master Informatique"
}
\`\`\`
