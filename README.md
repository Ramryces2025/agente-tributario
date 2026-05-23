# Tax Agent API

Backend en `Python + FastAPI` para un Agente Asistente Tributario Autónomo con `Ollama`, `LangChain`, `Qdrant`, `PostgreSQL` y flujo `RAG`.

## Requisitos

- Docker y Docker Compose
- Modelos locales en Ollama

## Puesta en marcha

1. Crear el archivo de entorno:

```bash
cp .env.example .env
```

2. Levantar la infraestructura:

```bash
docker compose up -d --build
```

3. Descargar modelos en Ollama:

```bash
docker exec -it tax_agent_ollama ollama pull qwen2.5:3b
docker exec -it tax_agent_ollama ollama pull nomic-embed-text
```

4. Las migraciones se ejecutan automáticamente al arrancar `api`.

Si quieres forzarlas manualmente:

```bash
docker compose exec api alembic upgrade head
```

5. Abrir Swagger:

```text
http://localhost:8000/docs
```

## Endpoints principales

- `GET /api/v1/health`
- `GET /api/v1/health/dependencies`
- `POST /api/v1/documents/ingest-url`
- `POST /api/v1/documents/upload`
- `GET /api/v1/documents`
- `GET /api/v1/documents/{document_id}`
- `DELETE /api/v1/documents/{document_id}`
- `POST /api/v1/research/query`
- `POST /api/v1/research/run`
- `GET /api/v1/episodes`
- `GET /api/v1/episodes/{episode_id}`
- `POST /api/v1/feedback`
- `GET /api/v1/admin/policies`
- `POST /api/v1/admin/policies/reset`

## Uso de endpoints

### `GET /api/v1/health`

Parámetros requeridos:
- ninguno

Ejemplo:

```bash
curl http://localhost:8000/api/v1/health
```

### `GET /api/v1/health/dependencies`

Parámetros requeridos:
- ninguno

Ejemplo:

```bash
curl http://localhost:8000/api/v1/health/dependencies
```

### `POST /api/v1/documents/ingest-url`

Parámetros requeridos en body JSON:
- `url`: URL pública del PDF
- `title`: título del documento
- `document_type`: usar `pdf`

Parámetros opcionales:
- `metadata`: objeto JSON con metadatos del documento

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/documents/ingest-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Manual/Practicos/IRPF/IRPF-2024/ManualRenta2024Tomo1_es_es.pdf",
    "title": "Manual Renta 2024 Tomo 1",
    "document_type": "pdf",
    "metadata": {
      "source": "Agencia Tributaria",
      "tax_year": "2024"
    }
  }'
```

### `POST /api/v1/documents/upload`

Parámetros requeridos en `multipart/form-data`:
- `file`: archivo PDF
- `title`: título del documento

Parámetros opcionales:
- `metadata`: objeto JSON serializado como texto

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@ManualRenta2024Tomo1_es_es.pdf;type=application/pdf" \
  -F "title=Manual Renta 2024 Tomo 1" \
  -F 'metadata={"source":"Agencia Tributaria","tax_year":"2024"}'
```

### `GET /api/v1/documents`

Parámetros requeridos:
- ninguno

Ejemplo:

```bash
curl http://localhost:8000/api/v1/documents
```

### `GET /api/v1/documents/{document_id}`

Parámetros requeridos:
- `document_id`: UUID del documento

Ejemplo:

```bash
curl http://localhost:8000/api/v1/documents/00000000-0000-0000-0000-000000000000
```

### `DELETE /api/v1/documents/{document_id}`

Parámetros requeridos:
- `document_id`: UUID del documento

Ejemplo:

```bash
curl -X DELETE http://localhost:8000/api/v1/documents/00000000-0000-0000-0000-000000000000
```

### `POST /api/v1/research/query`

Parámetros requeridos en body JSON:
- `question`: pregunta contra el corpus

Parámetros opcionales:
- `top_k`: número de chunks a recuperar
- `include_sources`: incluir o no las fuentes

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/research/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Qué gastos puede deducir un autónomo en estimación directa?",
    "top_k": 6,
    "include_sources": true
  }'
```

### `POST /api/v1/research/run`

Parámetros requeridos en body JSON:
- `goal`: objetivo de investigación fiscal

Parámetros opcionales:
- `tax_year`: año fiscal
- `autonomous_mode`: ejecutar el ciclo autónomo
- `max_steps`: máximo de pasos
- `policy_name`: política RL a usar
- `include_sources`: incluir fuentes en la respuesta

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/research/run \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "Analizar la situación fiscal de un ingeniero de software autónomo en España, comparar los regímenes fiscales aplicables, identificar gastos deducibles y proponer estrategias de optimización fiscal, incluyendo riesgos y restricciones legales.",
    "tax_year": "2024",
    "autonomous_mode": true,
    "max_steps": 8,
    "policy_name": "balanced",
    "include_sources": true
  }'
```

### `GET /api/v1/episodes`

Parámetros opcionales de query:
- `limit`: máximo de resultados
- `offset`: desplazamiento de paginación

Ejemplo:

```bash
curl "http://localhost:8000/api/v1/episodes?limit=20&offset=0"
```

### `GET /api/v1/episodes/{episode_id}`

Parámetros requeridos:
- `episode_id`: UUID del episodio

Ejemplo:

```bash
curl http://localhost:8000/api/v1/episodes/00000000-0000-0000-0000-000000000000
```

### `POST /api/v1/feedback`

Parámetros requeridos en body JSON:
- `episode_id`: UUID del episodio
- `rating`: entero entre 1 y 5
- `is_answer_useful`: booleano
- `detected_hallucination`: booleano

Parámetros opcionales:
- `comments`: comentario libre

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "episode_id": "00000000-0000-0000-0000-000000000000",
    "rating": 5,
    "comments": "La respuesta fue útil.",
    "is_answer_useful": true,
    "detected_hallucination": false
  }'
```

### `GET /api/v1/admin/policies`

Parámetros requeridos:
- ninguno

Ejemplo:

```bash
curl http://localhost:8000/api/v1/admin/policies
```

### `POST /api/v1/admin/policies/reset`

Parámetros requeridos en body JSON:
- `confirm`: debe ser `true`

Ejemplo:

```bash
curl -X POST http://localhost:8000/api/v1/admin/policies/reset \
  -H "Content-Type: application/json" \
  -d '{"confirm": true}'
```

## Corpus inicial sugerido

- Manual práctico de Renta 2024 Tomo 1
- Manual práctico de Renta 2024 Tomo 2

Pueden cargarse con `POST /api/v1/documents/ingest-url`.

## Pruebas

```bash
pytest app/tests
```

## Notas de implementación

- La lógica de negocio está fuera de los routers.
- El backend usa repositorios SQLAlchemy para trazabilidad y persistencia.
- Ollama se usa como runtime local del LLM y del modelo de embeddings.
- Qdrant almacena los vectores del corpus indexado.
- La indexación en Qdrant se envía por lotes configurables con `QDRANT_UPSERT_BATCH_SIZE` para soportar PDFs grandes.
