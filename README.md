# Cloud MLOps LLM API

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128.0+-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![MLflow](https://img.shields.io/badge/MLflow-3.8.1+-orange.svg)](https://mlflow.org/)

API REST de inferencia con modelos de lenguaje (LLM) construida con FastAPI, que implementa patrones de producción como Circuit Breaker, Rate Limiting, Observabilidad con OpenTelemetry y gestión de prompts con MLflow.

## 🚀 Características Principales

- **API REST FastAPI**: Endpoints optimizados para inferencia de LLM
- **Gestión de Prompts con MLflow**: Versionado y registro de prompts como artefactos
- **Circuit Breaker**: Protección contra fallos en cascada del servicio LLM
- **Rate Limiting**: Control de tráfico por endpoint y cliente
- **Observabilidad Completa**: 
  - Logging estructurado
  - Métricas con OpenTelemetry
  - Tracing distribuido
  - Integración con Azure Monitor
- **Arquitectura en Contenedores**: Despliegue completo con Docker Compose
- **Seguridad**: Autenticación con API Keys
- **Storage de Objetos**: MinIO para almacenamiento de artefactos
- **Base de Datos**: PostgreSQL para tracking de MLflow

## 📋 Tabla de Contenidos

- [Arquitectura](#-arquitectura)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Uso](#-uso)
- [Endpoints](#-endpoints)
- [Desarrollo](#-desarrollo)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Tecnologías](#-tecnologías)

## 🏗 Arquitectura

El sistema está compuesto por los siguientes servicios:

```
┌─────────────────┐
│   LLM API       │  ← FastAPI (Puerto 8080)
│   (FastAPI)     │
└────────┬────────┘
         │
    ┌────┴────┬────────────┬──────────┐
    │         │            │          │
┌───▼────┐ ┌─▼──────┐ ┌───▼─────┐ ┌──▼──────┐
│ MLflow │ │ MinIO  │ │ Postgres│ │   LLM   │
│ Server │ │ (S3)   │ │   DB    │ │Provider │
└────────┘ └────────┘ └─────────┘ └─────────┘
```

### Componentes

1. **API Service**: Aplicación FastAPI con endpoints de inferencia
2. **MLflow Server**: Gestión de experimentos y artefactos (prompts)
3. **MinIO**: Storage S3-compatible para artefactos
4. **PostgreSQL**: Backend de MLflow para metadata
5. **LLM Provider**: Integración con Google Gemini (extensible a otros proveedores).

## 📦 Requisitos

- Docker & Docker Compose
- [Task](https://taskfile.dev/) (opcional, para comandos simplificados)
- Python 3.11+ (para desarrollo local)
- API Key de proveedor LLM Google Gemini

## 🔧 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/jeffangel/challenge-mle
cd challenge-mle
```

### 2. Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```bash
# App Config
SERVICE_NAME=genia-llm-service
SERVICE_TITLE=GenIA - LLM Inference API
SERVICE_VERSION=1.0.0
SERVICE_FAILURE_THRESHOLD=3
SERVICE_RECOVERY_TIME_SECONDS=30

ENVIRONMENT=local
OBSERVABILITY_BACKEND=stdout
LOG_LEVEL=INFO

# LLM Configuration
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.5

GOOGLE_API_KEY=key

# MLflow
MLFLOW_TRACKING_URI=http://mlflow-server:5000 # o usar MLflow desplegado para la demostración http://34.67.255.134:5000
MLFLOW_EXPERIMENT_NAME=prompt-registry

BUCKET_ARTIFACTS=mlflow-artifacts

# Prompt Registry
PROMPT_ARTIFACTS_FOLDER=prompts
PROMPT_DOMAIN=economics
PROMPT_AUDIENCE=managers

PROMPT_EXPLAIN_RUN_ID=ff96abe3f2fe45d3b5826bd20a69250c
PROMPT_EXPLAIN_ID=explain_concept_llm
PROMPT_EXPLAIN_VERSION=1

# Rate Limiting
RATE_LIMITS={"infer": {"requests": 10, "window_seconds": 60}, "chat": {"requests": 3, "window_seconds": 60}}

# Infrastructure - PostgreSQL
POSTGRES_USER=mlflow
POSTGRES_PASSWORD=mlflow
POSTGRES_DB=mlflow

# Infrastructure - MinIO / S3
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin

AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
AWS_REGION_NAME=us-east-1
AWS_S3_USE_PATH_STYLE=true

MLFLOW_S3_ENDPOINT_URL=http://minio:9000 # o usar Minio desplegado para la demostración http://34.67.255.134:9000

# Security / Secrets
SERVICE_API_KEY=test

```

### 3. Levantar los servicios

#### Con Task (recomendado):

```bash
task up
```

#### Con Docker Compose:

```bash
docker compose up -d --build
```

### 4. Registrar prompts en MLflow

El registro de prompts se realiza mediante el Taskfile, evitando el uso directo
de `docker exec` y asegurando reproducibilidad.

```bash
task up
task prompts:register
```

El prompt queda versionado y almacenado como artefacto en MLflow.


**Importante**: Después de registrar el prompt, copia el `run_id` generado y actualiza `PROMPT_EXPLAIN_RUN_ID` en tu archivo `.env`, luego reinicia el servicio.

## ⚙ Configuración

### Configuración de Prompts

Los prompts se definen en archivos YAML en el directorio `prompts/`:

```yaml
    id: explain_concept_llm
    version: 1
    stage: dev
    use_case: explicacion_general
    llm_family: gpt

    description: >
    Explica un concepto o tema utilizando únicamente el conocimiento general
    del modelo de lenguaje, sin apoyarse en documentación externa.

    inputs:
    domain: string
    question: string
    audience: string

    output:
    format: paragraphs
    tone: claro_y_profesional
    language: es

    prompt: |
    Eres un asistente experto en {{ domain }}.

    Tu tarea es explicar el siguiente tema de forma clara, estructurada
    y comprensible para una audiencia {{ audience }}.

    --- TEMA ---
    {{ question }}

    --- INSTRUCCIONES ---
    - Usa únicamente tu conocimiento general.
    - No asumas acceso a documentación interna ni a fuentes externas.
    - Evita tecnicismos innecesarios si la audiencia no es experta.
```

### Rate Limiting

Configurar límites por endpoint en `.env`:

```json
{
  "infer": {"requests": 10, "window_seconds": 60},
  "chat": {"requests": 20, "window_seconds": 60}
}
```

### Circuit Breaker

Configurar en `.env`:

```bash
SERVICE_FAILURE_THRESHOLD=3        # Fallos antes de abrir circuito
SERVICE_RECOVERY_TIME_SECONDS=30   # Tiempo antes de reintentar
```

## 🎯 Uso

### Verificar estado del servicio

```bash
curl http://localhost:8080/health
```

Respuesta:
```json
{
    "status": "ok",
    "uptime_seconds": 40.283055,
    "dependencies": {
        "llm": "closed"
    }
}
```

### Inferencia con LLM

```bash
curl -X POST http://localhost:8080/infer \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "question": "¿Qué es el aprendizaje supervisado?"
  }'
```

Respuesta:
```json
{
  "answer": "El aprendizaje supervisado es un tipo de machine learning...",
  "model": "gemini-2.5-flash",
  "latency_ms": 1234.56,
  "tokens_used": 150
}
```

### Acceder a MLflow UI

Abre en tu navegador:
```
http://localhost:5000
```

### Acceder a MinIO Console

Abre en tu navegador:
```
http://localhost:9001
```

Credenciales: `minioadmin` / `minioadmin`

## 🔌 Endpoints

| Método | Endpoint | Descripción | Autenticación |
|--------|----------|-------------|---------------|
| GET | `/health` | Health check del servicio | No |
| POST | `/infer` | Inferencia con LLM | API Key |
| POST | `/chat` | Endpoint de chat (mock) | API Key |

### Documentación Interactiva

FastAPI genera documentación automática:

- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

## 🛠 Desarrollo

### Instalación local

```bash
# Crear entorno virtual
uv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
uv sync
```

### Ejecutar API localmente

```bash
task api:run 
```

### Comandos útiles con Task

```bash
task ps                     # Ver estado de contenedores
task logs                   # Ver logs en tiempo real
task down                   # Detener servicios
task clean                  # Limpiar todo (incluye volúmenes)
task restart                # Reiniciar servicios
task rebuild                # Reconstruir sin cache
task api:run                # Levantar el API en modo local
task prompts:register       # Registrar un prompt en mlflow para usarlo en inferencia
```

## 📁 Estructura del Proyecto

```
challenge-mle/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Punto de entrada FastAPI
│   ├── settings.py             # Configuración con Pydantic
│   ├── schemas.py              # Modelos de datos
│   ├── errors.py               # Manejadores de errores
│   ├── llm/
│   │   ├── client.py           # Cliente LLM
│   │   ├── llm_service.py      # Servicio de inferencia
│   │   ├── circuit_breaker.py  # Implementación Circuit Breaker
│   │   └── exceptions.py       # Excepciones personalizadas
│   ├── observability/
│   │   ├── logging.py          # Configuración de logging
│   │   ├── middleware.py       # Middleware de observabilidad
│   │   └── otel_factory.py     # OpenTelemetry setup
│   ├── prompts/
│   │   ├── loader.py           # Carga de prompts desde MLflow
│   │   ├── registry.py         # Registro de prompts
│   │   ├── render.py           # Renderizado con Jinja2
│   │   └── service.py          # Servicio de prompts
│   ├── routers/
│   │   ├── health.py           # Endpoint de salud
│   │   ├── infer.py            # Endpoint de inferencia
│   │   └── chat.py             # Endpoint de chat
│   ├── secrets/
│   │   ├── base.py             # Base para gestión de secretos
│   │   ├── env.py              # Secrets desde variables de entorno
│   │   └── factory.py          # Factory de secretos
│   ├── security/
│   │   ├── api_key.py          # Validación de API Keys
│   │   ├── dependencies.py     # Dependencias de seguridad
│   │   └── rate_limit.py       # Rate limiting
│   └── startup/
│       ├── bootstrap.py        # Inicialización de la app
│       └── prompts.py          # Carga inicial de prompts
├── docker/
│   ├── app/
│   │   └── Dockerfile          # Dockerfile para la API
│   └── external_services/
│       └── mlflow/
│           └── Dockerfile      # Dockerfile para MLflow
├── prompts/
│   └── llm/
│       └── explain_concept_llm_v1.yaml  # Prompts
├── scripts/
│   └── register_prompt.py      # Script para registrar prompts
├── docker-compose.yml          # Orquestación de servicios
├── pyproject.toml              # Configuración del proyecto
├── requirements.txt            # Dependencias
├── Taskfile.yml               # Comandos con Task
└── README.md                   # Este archivo
```

## 🔍 Características Técnicas

### Observabilidad

- **Logging**: Logging estructurado con contexto enriquecido
- **Métricas**: Contadores y histogramas para latencia, errores, etc.
- **Tracing**: Trazas distribuidas para seguimiento de requests
- **Backends**: Soporte para stdout (local) y es extensible a otros proveedores mediante encapsulamiento (prod)

### Patrones de Resiliencia

- **Circuit Breaker**: Previene fallos en cascada
- **Rate Limiting**: Protección contra abuso
- **Health Checks**: Monitoreo de disponibilidad
- **Graceful Shutdown**: Cierre ordenado de conexiones

### Seguridad

- **API Key Authentication**: Autenticación basada en headers
- **Rate Limiting por Cliente**: Control de acceso individual
- **Validación de Entrada**: Validación con Pydantic

## 🧪 Tecnologías

| Categoría | Tecnologías |
|-----------|-------------|
| **Framework** | FastAPI, Uvicorn |
| **LLM** | Google Gemini |
| **MLOps** | MLflow, MinIO |
| **Database** | PostgreSQL |
| **Observability** | OpenTelemetry |
| **Containerization** | Docker, Docker Compose |
| **Templates** | Jinja2 |
| **Validation** | Pydantic |

## 📊 Monitoreo

### Métricas disponibles

- `infer_requests_total`: Total de solicitudes de inferencia
- `infer_errors_total`: Total de errores
- `infer_latency_ms`: Histograma de latencia

### Logs estructurados

Todos los logs incluyen:
- `timestamp`: Marca de tiempo
- `level`: Nivel de log
- `message`: Mensaje descriptivo
- `extra`: Contexto adicional (endpoint, latencia, modelo, etc.)

## 📝 Licencia

Este proyecto está bajo la licencia [MIT](LICENSE).

---