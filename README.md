# ⚖️ LegalIA — Suite de Inteligencia Artificial Jurídica

[![AliceLabs](https://img.shields.io/badge/AliceLabs-LegalTech-blue.svg)](https://alicelabs.site)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2016-black.svg)](https://nextjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue.svg)](https://www.typescriptlang.org)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB.svg)](https://www.python.org)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)

**LegalIA** es una plataforma integral de **Inteligencia Artificial Legal** desarrollada por **AliceLabs LLC**, diseñada específicamente para el marco procesal, sustantivo y jurisprudencial del Ecuador y Latinoamérica.

Combina modelos LLM de frontera (Anthropic Claude 3.5 Sonnet / Haiku y Google Gemini), orquestación paralela de **6 agentes especializados en enjambre**, generación estructurada de demandas y escritos judiciales de 4 niveles, análisis OCR de providencias y una base legislativa indexada de **3,847+ artículos**.

---

## Evalúa el flujo con un expediente ficticio

1. Usa hechos inventados y prepara un borrador de escrito; no cargues cédulas, expedientes reservados ni datos de clientes para probar la aplicación.
2. Revisa cada cita y plazo contra la fuente oficial vigente. Identifica qué afirmaciones del borrador necesitan respaldo, en vez de aceptar las conclusiones del modelo.
3. Antes de usar el resultado en un caso real, haz que lo revise un profesional. El sistema no sustituye asesoría jurídica ni presenta escritos ante un tribunal.

Este repositorio separa la [API FastAPI](backend/main.py) de la [interfaz Next.js](frontend/package.json). Para reproducirlo, consulta la configuración y las dependencias fijadas en cada subproyecto; las integraciones externas requieren credenciales propias. Una revisión del código no confirma disponibilidad de un despliegue.

## 🏛️ Arquitectura del Sistema

```mermaid
graph TD
    User([Abogado / Firma Jurídica]) --> Frontend[Frontend Next.js 16 / PWA]
    Frontend --> API[API Gateway FastAPI]
    
    subgraph "LegalIA Engine"
        API --> S1[EnjambreService: 6 Agentes en Paralelo]
        API --> S2[EscritosService: Generador Niveles I a IV]
        API --> S3[AsistenteService: Streaming Chat IA]
        API --> S4[OCRService: Google Cloud Vision]
        API --> S5[ExportService: Generación PDF / DOCX]
    end
    
    subgraph "Base de Conocimiento y Datos"
        S1 & S2 & S3 --> DB_Leyes[(Base Legislativa: 3,847 Arts. CRE, COIP, COGEP, CC, CT...)]
        S1 & S2 & S3 --> Firestore[(Firebase Firestore: Usuarios, Casos, Historial)]
    end
    
    subgraph "Integraciones Externas"
        API --> Stripe[Stripe Billing & Subscriptions]
        API --> LLM_Anthropic[Anthropic Claude API]
        API --> LLM_Gemini[Google Gemini GenAI API]
    end
```

---

## 🚀 Características Principales

### 1. 🐝 Modo Enjambre (6 Agentes en Paralelo)
Permite ingresar los hechos de un caso complejo y someterlo al análisis simultáneo de 6 inteligencias especializadas:
- 🔍 **Investigador Legal**: Identifica artículos aplicables, fallos de la Corte Nacional de Justicia (CNJ) y Corte Constitucional (CCE).
- ♟️ **Estratega Procesal**: Define la vía procesal óptima, competencia judicial, medidas cautelares y teoría del caso.
- ✍️ **Redactor de Escritos**: Estructura el plan de acción procesal, términos urgentes y cláusulas indispensables.
- 🛡️ **Contraargumentador**: Anticipa excepciones previas, pruebas y defensas de la contraparte.
- 📊 **Analista de Pruebas**: Evalúa pertinencia, conducencia, utilidad de la prueba y cadena de custodia.
- 💰 **Liquidador**: Calcula indemnizaciones laborales, liquidaciones, intereses legales y costas procesales.

### 2. 📝 Generador de Escritos Jurídicos (Niveles I - IV)
Genera demandas, contestaciones, recursos y minutas con streaming en tiempo real:
- **Nivel I (Estándar)**: Escritos de mero trámite y peticiones concretas.
- **Nivel II (Profesional)**: Demandas formales con cuantía, hechos numerados y fundamentos de derecho.
- **Nivel III (Litigación Avanzada)**: Capítulos de legitimación, procedibilidad y teoría del caso desarrollada.
- **Nivel IV (Casación & Constitucional)**: Cargos casacionales fundamentados bajo causales COGEP/COIP y acciones extraordinarias de protección.

### 3. 📚 Base Legislativa Indexada (3,847+ Artículos)
- **CRE 2008**: Constitución de la República del Ecuador (444 arts.)
- **COIP**: Código Orgánico Integral Penal (730 arts.)
- **COGEP**: Código Orgánico General de Procesos (347 arts.)
- **CC**: Código Civil (2,424 arts.)
- **CT**: Código del Trabajo (643 arts.)
- **LORTI**, **LOSEP**, **COPCI**, **COOTAD**, **LOSNCP**, **Jurisprudencia CNJ y CCE**.

### 4. 📄 Analista OCR de Documentos
Escaneo inteligente de providencias judiciales, actas y contratos escaneados para extraer hechos, términos procesales y resoluciones.

### 5. 🎨 Experiencia de Usuario Premium
- Temas de interfaz diseñados para despachos jurídicos: **Marfil**, **Oscuro** y **Azul Marino**.
- Soporte multidispositivo: Web Desktop, simulación PWA y modo móvil.

---

## 🛠️ Estructura del Monorepo

```
LegalIA/
├── backend/                  # API REST FastAPI (Python 3.12)
│   ├── api/                  # Routers y endpoints HTTP/Streaming
│   ├── core/                 # Inicialización de Firebase, Auth y Config
│   ├── models/               # Modelos Pydantic y base legislativa
│   ├── services/             # Servicios de Enjambre, Escritos, OCR, Stripe
│   ├── Dockerfile            # Contenedor optimizado de producción
│   └── requirements.txt      # Dependencias de Python
├── frontend/                 # Aplicación Web Next.js 14 (TypeScript)
│   ├── src/
│   │   ├── app/              # Next.js App Router (Layouts, Estilos globales)
│   │   ├── components/       # Componentes visuales y pestañas (Home, Escritos, Enjambre...)
│   │   └── lib/              # Store global (Zustand), API client y utilidades
│   ├── package.json          # Dependencias de Node.js
│   └── Dockerfile            # Contenedor de producción Next.js
├── docker-compose.yml        # Orquestación de servicios en local y producción
├── .env.example              # Plantilla de variables de entorno
├── .gitignore                # Reglas de exclusión de Git
└── README.md                 # Documentación técnica
```

---

## ⚙️ Instalación y Ejecución Rápida

### Opción 1: Con Docker Compose (Recomendado)

```bash
# 1. Clonar el repositorio
git clone https://github.com/alicelabsllc/LegalIA.git
cd LegalIA

# 2. Configurar variables de entorno
cp .env.example backend/.env

# 3. Levantar servicios
docker compose up -d --build
```

La aplicación estará disponible en:
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **Backend API Docs**: [http://localhost:8080/docs](http://localhost:8080/docs)

### Opción 2: Ejecución Manual en Local

#### Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

#### Frontend:
```bash
cd frontend
npm install
npm run dev
```

---

## 🔐 Seguridad y Buenas Prácticas
- Las claves secretas (`ANTHROPIC_API_KEY`, `FIREBASE_CREDENTIALS_JSON`, `STRIPE_SECRET_KEY`) se inyectan estrictamente por variables de entorno.
- Autenticación segura basada en tokens Bearer de Firebase Auth.
- Políticas CORS restrictivas configurables en variables de entorno.

---

## 🏢 Créditos y Licencia

Desarrollado y mantenido por **[AliceLabs LLC](https://alicelabs.site)**.  
Todos los derechos reservados.
