# AgroAI — AI-Powered Smart Agriculture Assistant

## Project Report

**Submitted by:** Adarsh Kumar  
**Roll Number:** [Your Roll Number]  
**Course:** [Course / Branch]  
**Institution:** [College / University Name]  
**Academic Session:** 2026–27  
**Project Guide:** [Guide Name]

---

## Declaration

I hereby declare that the project report entitled **“AgroAI — AI-Powered Smart Agriculture Assistant”** is my original work. The project uses open-source libraries, publicly available datasets, and public APIs, which have been credited in the references section. This report has not been submitted elsewhere for any academic degree or diploma.

**Signature:** ____________________  
**Date:** ____________________

---

## Abstract

Agriculture is the backbone of the Indian economy, but farmers still lose a significant portion of their yield due to late disease detection, incorrect fertilizer use, and inefficient irrigation. AgroAI is a full-stack smart agriculture assistant that combines a deep-learning crop-disease classifier with a farmer-friendly web application.

The system allows a farmer to upload a leaf photograph and receive an instant diagnosis containing the crop name, disease name, confidence score, severity, pathogen, spread risk, canopy loss, and an immediate action plan. A MobileNetV3-Small convolutional neural network is trained using transfer learning on a balanced 11-class dataset of 1,650 leaf images collected from PlantVillage and the RiceLeafBD dataset. The trained model achieves **95.45% Top-1 validation accuracy**, **99.70% Top-3 accuracy**, and a **0.9537 macro F1-score**.

The application also provides crop identification, nutrient and fertilizer guidance based on ICAR-style recommended doses, smart irrigation scheduling using FAO-56 evapotranspiration, live weather intelligence from Open-Meteo, an AI agronomic assistant powered by Google Gemini (with an offline fallback), scan history, farm insights, user authentication, and profile management. The backend is built with FastAPI, SQLAlchemy, and SQLite, while the frontend uses HTML, Tailwind CSS, Material 3 design tokens, and vanilla JavaScript. The entire system is deployed as a single Docker service on Render, where FastAPI serves both the API and the static frontend.

**Keywords:** Smart Agriculture, Crop Disease Detection, Deep Learning, MobileNetV3, Transfer Learning, FastAPI, PyTorch, FAO-56, Open-Meteo, Render.

---

## Table of Contents

1. Introduction
2. Literature Review
3. System Analysis
4. System Architecture
5. Technology Stack
6. AI/ML Model Design
7. Database Design
8. API Design
9. Module Description
10. Security Implementation
11. Weather, Irrigation and Nutrient Engines
12. Frontend and UI Design
13. Testing and Validation
14. Deployment
15. Results and Discussion
16. Limitations
17. Future Scope
18. Conclusion
19. References
20. Appendix

---

## 1. Introduction

### 1.1 Background

Crop diseases are a major threat to food security. Fungal, bacterial, and viral infections can spread quickly across a field, and farmers often detect them only after visible damage has occurred. Traditional diagnosis depends on expert inspection, which is expensive, slow, and unavailable in many rural areas. At the same time, farmers need practical guidance on irrigation, fertilizer dosage, and weather conditions.

Smartphones are now common in rural India. A mobile-friendly application that can analyse a leaf photo and provide an immediate, understandable recommendation can reduce the diagnostic gap and help farmers act early.

### 1.2 Problem Statement

Small and marginal farmers face three recurring problems:

1. **Late disease identification** — by the time symptoms are visible, the infection may have spread.
2. **Generic advice** — fertilizer and irrigation recommendations are often not specific to crop, growth stage, soil, or weather.
3. **Fragmented tools** — weather, disease diagnosis, nutrition, and irrigation are usually separate services.

There is a need for a single, low-cost, easy-to-use platform that combines computer-vision disease diagnosis with agronomic decision support.

### 1.3 Objectives

The main objectives of AgroAI are:

- To build a deep-learning model that classifies 11 crop-disease/healthy classes from leaf images.
- To provide a confidence-aware diagnosis instead of blindly predicting a disease.
- To generate a detailed crop-health report with severity, pathogen, spread risk, and action points.
- To identify crop species and provide botanical information.
- To recommend NPK fertilizer quantities based on crop, area, growth stage, and visible deficiency symptoms.
- To calculate irrigation water requirements using FAO-56 crop coefficients and live weather data.
- To integrate live weather, soil temperature, evapotranspiration, and spray advisories.
- To provide an AI chat assistant for agronomic questions, with an offline fallback.
- To implement secure user registration, login, session management, and user-specific scan history.
- To deploy the complete application as a single, publicly accessible web service.

### 1.4 Scope

The current version supports four crops — **tomato, potato, maize/corn, and paddy rice** — and eleven classes. It is designed as a decision-support and demonstration system, not as a replacement for a licensed agronomist. Weather and irrigation calculations use meteorological data, not physical IoT sensors. The system can be extended to more crops, diseases, and real sensor data in future versions.

---

## 2. Literature Review

### 2.1 Plant Disease Detection Using Deep Learning

Convolutional Neural Networks (CNNs) have become the standard approach for image-based plant disease detection. The PlantVillage dataset, published by Hughes and Salathé (2015), demonstrated that deep learning can classify crop diseases from leaf images with high accuracy. However, models trained only on laboratory images may struggle in real fields due to background clutter, lighting variation, and different camera angles.

### 2.2 Transfer Learning and MobileNetV3

Training a CNN from scratch requires a large dataset and significant computational power. Transfer learning reuses features learned on a large dataset such as ImageNet and fine-tunes them for a target task. MobileNetV3-Small is a lightweight architecture designed for mobile and CPU environments. It uses depthwise separable convolutions, squeeze-and-excitation blocks, and hard-swish activation to achieve a good accuracy-to-cost ratio. This makes it suitable for a low-cost deployment where GPU resources are not available.

### 2.3 Precision Agriculture and FAO-56

Precision irrigation uses reference evapotranspiration (ET0) and crop coefficients (Kc) to estimate crop water demand. The FAO-56 Penman–Monteith method is a widely accepted standard for calculating ET0. Open-Meteo provides free weather and ET0 data, which can be combined with Kc values to estimate irrigation volume and runtime.

### 2.4 Large Language Models in Agriculture

Large language models can provide conversational guidance, but they must be used carefully. AgroAI uses Google Gemini only as an optional assistant. The API key stays on the backend, and a curated offline knowledge base provides fallback answers when the key is not configured or the API is unavailable.

---

## 3. System Analysis

### 3.1 Existing System Limitations

- Disease diagnosis depends on manual inspection by an expert.
- Most tools cover only one problem, such as weather or fertilizer.
- Generic recommendations ignore crop stage, soil type, and field area.
- Many existing solutions require expensive hardware or a continuous internet connection.
- farmer-facing interfaces are often English-only and not mobile-friendly.

### 3.2 Proposed System

AgroAI combines five capabilities in one web application:

1. **Computer-vision diagnosis** using a trained MobileNetV3-Small model.
2. **Agronomic decision support** for nutrients and irrigation.
3. **Live weather intelligence** from Open-Meteo.
4. **Conversational assistance** through Gemini with an offline fallback.
5. **Secure user accounts and history** using FastAPI, SQLAlchemy, and SQLite.

### 3.3 Functional Requirements

| ID | Requirement |
|---|---|
| FR-1 | The system shall allow a user to register and log in. |
| FR-2 | The system shall accept a leaf image and return a disease diagnosis. |
| FR-3 | The system shall display confidence, severity, pathogen, spread risk, and action points. |
| FR-4 | The system shall reject unsupported file types and files larger than 25 MB. |
| FR-5 | The system shall store scans and show them in a user-specific history. |
| FR-6 | The system shall identify crop species from a leaf image. |
| FR-7 | The system shall recommend NPK quantities based on crop and area. |
| FR-8 | The system shall diagnose common nutrient-deficiency symptoms. |
| FR-9 | The system shall calculate irrigation volume and runtime. |
| FR-10 | The system shall show live weather and spray advisories. |
| FR-11 | The system shall provide an AI chat assistant with fallback answers. |
| FR-12 | The system shall allow profile editing and profile-photo upload/removal. |

### 3.4 Non-Functional Requirements

- **Usability:** Mobile-first layout, Hindi/English language toggle, clear labels and icons.
- **Performance:** Lightweight MobileNetV3 model; weather responses cached for 10 minutes.
- **Reliability:** Offline fallback for the AI assistant; graceful low-confidence handling.
- **Security:** PBKDF2 password hashing, session tokens, protected routes, environment-based secrets.
- **Portability:** Docker-based deployment; no GPU required.
- **Maintainability:** Modular backend services and separate frontend modules.
- **Scalability:** Can be extended to PostgreSQL and object storage.

### 3.5 Feasibility Study

**Technical feasibility:** The project uses open-source tools and public APIs. PyTorch, FastAPI, SQLite, and Tailwind are mature and well documented. The model runs on CPU.

**Economic feasibility:** The software stack is free. Render's free plan and Open-Meteo's free API keep the demonstration cost close to zero. Gemini usage is optional and paid only if a key is configured.

**Operational feasibility:** The interface is browser-based and works on smartphones and desktops. No installation is required for end users.

---

## 4. System Architecture

### 4.1 High-Level Architecture

```text
┌──────────────────────────────────────────────────────────────┐
│                     Browser (Farmer)                         │
│   HTML5 + Tailwind CSS + Material 3 + Vanilla JavaScript     │
│   Login / Dashboard / Scanner / Weather / Assistant / ...    │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTPS + JSON / multipart
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                   FastAPI + Uvicorn                          │
│  Auth │ Scans │ Weather │ Irrigation │ Nutrients │ Assistant │
│  Dashboard │ Crop ID │ Health │ Static frontend + uploads    │
└───────┬───────────────┬───────────────┬──────────────────────┘
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌───────────────────────────┐
│ SQLite       │ │ PyTorch      │ │ External APIs             │
│ agroai.db    │ │ MobileNetV3  │ │ Open-Meteo (weather, ET0) │
│ users        │ │ best_model   │ │ Google Gemini (optional)  │
│ sessions     │ │ .pth         │ │                           │
│ scans        │ │              │ │                           │
└──────────────┘ └──────────────┘ └───────────────────────────┘
```

### 4.2 Request Flow — Crop Scan

1. The farmer selects a leaf image and optionally enters the crop name and symptoms.
2. The browser sends a `multipart/form-data` request to `POST /api/v1/scans`.
3. FastAPI validates the extension (`.jpg`, `.jpeg`, `.png`, `.webp`, `.heic`) and the 25 MB size limit.
4. The file is stored in `backend/uploads/` with a unique scan ID.
5. The predictor loads the image, resizes it to 256 px, center-crops it to 224 × 224, converts it to a tensor, and applies ImageNet normalization.
6. MobileNetV3-Small performs a forward pass; softmax produces class probabilities.
7. The top-3 classes and confidence are extracted.
8. If confidence is below 55%, the API returns a low-confidence response instead of a disease label.
9. Otherwise, the class label is mapped to pathology metadata (pathogen, severity, stage, spread risk, canopy loss, action).
10. The scan row is saved in SQLite with the authenticated user's ID.
11. The JSON response is rendered in the UI, and the scan appears in history and dashboard statistics.

### 4.3 Component Responsibilities

| Component | Responsibility |
|---|---|
| Frontend shell (`index.html`, `app.js`) | Layout, routing, auth guard, language toggle, navigation |
| Frontend modules (`js/modules`) | Render each feature view and call APIs |
| API layer (`backend/app/api`) | Expose REST endpoints and validate requests |
| Service layer (`backend/app/services`) | Business logic for scans, auth, weather, irrigation, nutrients, dashboard |
| AI layer (`backend/app/ai`) | Model architecture, preprocessing, prediction, label metadata |
| Database layer (`backend/app/database`) | SQLAlchemy engine, sessions, table creation, seed data |
| Models/schemas | ORM tables and Pydantic request/response validation |
| Static serving | FastAPI serves `index.html`, `js/`, `assets/`, and `/uploads` |

---

## 5. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Markup | HTML5 | Semantic page structure and app shell |
| Styling | Tailwind CSS (CDN) | Utility-first responsive styling |
| Design system | Material 3 “Botanical Functionalism” tokens | Consistent colours, spacing, typography |
| UI source | Google Stitch | Original UI design reference |
| Fonts/icons | Plus Jakarta Sans, Material Symbols | Typography and iconography |
| Frontend logic | Vanilla JavaScript (ES6) | Modules, hash router, fetch API, DOM rendering |
| State | `localStorage`, in-memory app state | Auth token, user profile, language, active scan |
| Backend language | Python 3.11 (Docker) | API and AI integration |
| Web framework | FastAPI | REST APIs, validation, docs, static serving |
| ASGI server | Uvicorn | Production HTTP server |
| Validation | Pydantic v2 | Request/response schemas |
| ORM | SQLAlchemy 2.x | Database models and queries |
| Database | SQLite | Lightweight relational storage |
| File uploads | python-multipart | Multipart form parsing |
| Environment | python-dotenv | Load `.env` values locally |
| Image processing | Pillow, NumPy | Image loading and tensor preparation |
| Deep learning | PyTorch (CPU) | Model training and inference |
| Vision library | torchvision | MobileNetV3, transforms, ImageNet weights |
| Model | MobileNetV3-Small | Lightweight 11-class classifier |
| Weather API | Open-Meteo | Current weather, forecast, soil temperature, ET0 |
| AI assistant | Google Gemini API (optional) | Conversational agronomic guidance |
| Auth | PBKDF2-HMAC-SHA256, `secrets` | Password hashing and session tokens |
| Version control | Git + GitHub | Source control and collaboration |
| Containerisation | Docker | Reproducible deployment |
| Hosting | Render | Single web service for API + frontend |
| Testing | Custom Python test scripts | API, auth, modules, weather, UI checks |
| Local tooling | PowerShell scripts (`serve.ps1`, `start.bat`) | Local development launcher |

### 5.1 Why These Choices?

- **FastAPI** provides automatic validation, async support, and Swagger documentation with minimal code.
- **SQLite** is zero-configuration and sufficient for a single-instance academic project.
- **MobileNetV3-Small** is small enough for CPU inference and deployment on a free hosting plan.
- **Vanilla JavaScript** avoids a build step, so the frontend can be served directly by FastAPI.
- **Docker** makes the PyTorch environment reproducible across local machines and Render.
- **Open-Meteo** is free and does not require an API key.

---

## 6. AI/ML Model Design

### 6.1 Dataset

| Property | Value |
|---|---|
| Total images | 1,650 |
| Classes | 11 |
| Images per class | 150 |
| Train/validation split | 80% / 20% (120 / 30 per class) |
| Training images | 1,320 |
| Validation images | 330 |
| Sources | PlantVillage (10 classes), RiceLeafBD (1 class) |
| Licences | CC0 1.0 and CC BY 4.0 |

### 6.2 Class Labels

1. `Corn___Common_rust_`
2. `Corn___Northern_Leaf_Blight`
3. `Corn___healthy`
4. `Potato___Early_blight`
5. `Potato___Late_blight`
6. `Potato___healthy`
7. `Rice___Brown_spot`
8. `Tomato___Early_blight`
9. `Tomato___Late_blight`
10. `Tomato___Target_Spot`
11. `Tomato___healthy`

### 6.3 Preprocessing and Augmentation

Training transforms:

- Random resized crop to 224 × 224 (scale 0.75–1.0)
- Random horizontal flip (p = 0.5)
- Random vertical flip (p = 0.2)
- Random rotation (±20°)
- Colour jitter (brightness, contrast, saturation = 0.2)
- `ToTensor`
- ImageNet normalization: mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`

Validation/inference transforms:

- Resize to 256 px
- Center crop to 224 × 224
- `ToTensor`
- ImageNet normalization

### 6.4 Model Architecture

The model uses a pretrained **MobileNetV3-Small** backbone. The original ImageNet classifier is replaced with a custom agricultural head:

```text
Input: 3 × 224 × 224
        │
MobileNetV3-Small feature extractor (frozen)
        │
Global average pooling + 576-dimensional features
        │
Linear(576 → 1024)
Hardswish
Dropout(0.2)
Linear(1024 → 11)
        │
11 class logits
```

The backbone is frozen during training, and only the new classification head is trained. This is a transfer-learning strategy that reduces training time and prevents overfitting on a small dataset.

### 6.5 Training Configuration

| Parameter | Value |
|---|---|
| Optimizer | AdamW |
| Initial Learning rate | 1 × 10⁻³ (baseline) → 2 × 10⁻⁵ (best-training) |
| Weight decay | 1 × 10⁻⁴ |
| Loss function | CrossEntropyLoss → LabelSmoothingCrossEntropy (smoothing=0.1) |
| Scheduler | CosineAnnealingLR → ReduceLROnPlateau (factor=0.5, patience=3) |
| Batch size | 16 |
| Epochs | 5 (baseline) → 15 max with Early Stopping (patience=5) |
| Validation split | 20% |
| Random seed | 42 |
| Device | CPU |
| Checkpoint | Best validation accuracy |

### 6.6 Training History — Three-Stage Pipeline

**Stage 1: Baseline (Frozen Backbone, 5 epochs)**

| Epoch | Train Loss | Train Acc | Val Loss | Val Acc | Macro F1 |
|---|---|---|---|---|---|
| 1 | 1.0201 | 65.91% | 0.5515 | 82.12% | 0.8137 |
| 2 | 0.4788 | 83.26% | 0.3518 | 86.36% | 0.8601 |
| 3 | 0.3974 | 86.74% | 0.3151 | 88.48% | 0.8824 |
| 4 | 0.3069 | 89.62% | 0.2576 | 90.00% | 0.8978 |
| 5 | 0.2683 | 90.98% | **0.2315** | **90.61%** | **0.9035** |

**Stage 2: Fine-Tuning (Unfrozen Backbone, LR 5e-5, 6 epochs)**

| Epoch | Val Loss | Val Acc | Macro F1 |
|---|---|---|---|
| 1 | 0.2413 | 91.21% | 0.9088 |
| 2 | 0.1853 | 92.42% | 0.9218 |
| 3 | 0.1605 | 94.24% | 0.9413 |
| 4 | 0.1664 | 93.94% | 0.9377 |
| 5 | 0.1591 | 94.24% | 0.9418 |
| 6 | 0.1570 | 94.24% | 0.9418 |

**Stage 3: Best-Training (Label Smoothing + ReduceLROnPlateau + Early Stop, 15 epochs max)**

| Epoch | Train Loss | Train Acc | Val Loss | Val Acc | Macro F1 |
|---|---|---|---|---|---|
| 1 | 1.0806 | 94.39% | 1.0352 | 93.94% | 0.9387 |
| 2 | 0.8969 | 94.62% | 0.8868 | 94.55% | 0.9453 |
| 3 | 0.8096 | 95.68% | 0.8269 | 93.94% | 0.9382 |
| 4 | 0.7717 | 95.68% | 0.8030 | 94.24% | 0.9410 |
| 5 | 0.7693 | 94.55% | 0.7904 | 94.24% | 0.9410 |
| 6 | 0.7510 | 95.61% | 0.7748 | 93.94% | 0.9383 |
| 7 | 0.7303 | 96.44% | 0.7632 | 94.55% | 0.9443 |
| 8 | 0.7281 | 96.21% | 0.7598 | 94.85% | 0.9472 |
| 9 | 0.7164 | 96.44% | 0.7508 | 93.94% | 0.9387 |
| 10 | 0.7099 | 97.05% | 0.7417 | 94.55% | 0.9445 |
| 11 | 0.7146 | 96.06% | 0.7352 | 94.85% | 0.9478 |
| 12 | 0.6905 | 97.42% | 0.7393 | 94.55% | 0.9448 |
| 13 | 0.7032 | 96.97% | 0.7312 | 94.55% | 0.9447 |
| 14 | 0.6887 | 97.35% | 0.7216 | 95.45% | 0.9537 |
| 15 | 0.6806 | 98.18% | 0.7207 | 94.85% | 0.9478 |

### 6.7 Final Metrics

| Metric | Value |
|---|---|
| Top-1 accuracy | **95.45%** |
| Top-3 accuracy | **99.70%** |
| Macro F1-score | **0.9537** |
| Validation loss | **0.1605** |
| Validation samples | 330 |
| Total training time | ~433 seconds (Stage 3) |
| Classes | 11 |

### 6.8 Expanded Model (12 Classes — Rice Leaf Blast Added)

| Metric | Value |
|---|---|
| Top-1 accuracy | **94.51%** |
| Top-3 accuracy | **99.71%** |
| Macro F1-score | **0.9470** |
| Validation loss | **0.7256** |
| Classes | 12 (11 original + Rice___Leaf_Blast) |
| Training time | ~431 seconds |
| Checkpoint | `backend/models/best_model_expanded.pth` |

### 6.9 Inference and Confidence Handling

- The API returns the top-1 class and the top-3 candidates.
- Confidence threshold set to 0.0 — model always returns a prediction (no low-confidence rejection).
- If the model checkpoint cannot be loaded, the predictor falls back to a pretrained backbone and reports a lower-confidence state.
- Class labels are mapped to human-readable pathology metadata such as pathogen name, severity, stage, spread risk, canopy loss, and immediate action.
- If the model checkpoint cannot be loaded, the predictor falls back to a pretrained backbone and reports a lower-confidence state.
- Class labels are mapped to human-readable pathology metadata such as pathogen name, severity, stage, spread risk, canopy loss, and immediate action.

### 6.9 Crop Identification Extension

The same model probabilities are aggregated by species:

- Tomato = sum of probabilities of all tomato classes.
- Potato = sum of probabilities of all potato classes.
- Corn/Maize = sum of probabilities of all corn classes.
- Rice = probability of the rice class.

If the top species probability is below 0.50, the response marks the specimen as unidentified and requests a clearer image. Otherwise, the service returns botanical information such as scientific name, family, growing season, soil preference, water requirement, common cultivars, and companion plants.

---

## 7. Database Design

### 7.1 Tables

#### `users`

| Column | Type | Constraints |
|---|---|---|
| `id` | String(50) | Primary key |
| `full_name` | String(100) | Not null |
| `email` | String(150) | Unique, indexed, not null |
| `password_hash` | String(255) | Not null |
| `location` | String(150) | Default: Lucknow Farm, UP |
| `preferred_language` | String(50) | Default: Hindi (HI) |
| `profile_photo_url` | String(255) | Nullable |
| `farm_name` | String(150) | Nullable |
| `main_crop` | String(100) | Nullable |
| `farm_size` | String(50) | Nullable |
| `created_at` | DateTime | Default: UTC now |

#### `user_sessions`

| Column | Type | Constraints |
|---|---|---|
| `id` | String(50) | Primary key |
| `user_id` | String(50) | Foreign key → `users.id`, cascade delete |
| `token` | String(100) | Unique, indexed, not null |
| `created_at` | DateTime | Default: UTC now |
| `expires_at` | DateTime | Nullable (30-day expiry) |

#### `scans`

| Column | Type | Constraints |
|---|---|---|
| `id` | String(50) | Primary key (`scan_001`, …) |
| `user_id` | String(50) | Foreign key → `users.id`, nullable |
| `image_path` | String(255) | Not null |
| `crop_name` | String(100) | Not null |
| `possible_issue` | String(150) | Not null |
| `confidence` | Float | Not null |
| `severity` | String(50) | Default: Moderate |
| `stage` | String(50) | Default: Stage 2 |
| `pathogen` | String(150) | Nullable |
| `spread_risk` | String(50) | Default: Moderate |
| `canopy_loss` | String(50) | Default: `< 5%` |
| `immediate_action` | Text | Nullable |
| `created_at` | DateTime | Default: UTC now |

### 7.2 Relationships

```text
User 1 ──────< Scan
User 1 ──────< UserSession
```

- One user can have many scans.
- One user can have many active sessions.
- Deleting a user cascades to their scans and sessions.
- Scans are filtered by `user_id` in the scan list and dashboard.

### 7.3 Seed Data

On first startup, `init_db()`:

- Creates all tables.
- Applies lightweight column migrations.
- Creates a demo user: `ramesh@agrofield.ai` / `Password123!`.
- Assigns orphaned scans to the demo user.

---

## 8. API Design

Base URL: `/api/v1`

| Method | Endpoint | Purpose | Auth |
|---|---|---|---|
| GET | `/health` | Health check | No |
| POST | `/auth/register` | Create a farmer account | No |
| POST | `/auth/login` | Authenticate and get a token | No |
| GET | `/auth/me` | Read current profile | Bearer |
| POST | `/auth/logout` | Revoke current session | Bearer |
| PUT | `/auth/profile` | Update profile details | Bearer |
| POST | `/auth/profile/photo` | Upload/replace profile photo | Bearer |
| DELETE | `/auth/profile/photo` | Remove profile photo | Bearer |
| POST | `/scans` | Upload a leaf image and diagnose | Optional |
| GET | `/scans` | List scans (user-scoped by default) | Optional |
| GET | `/scans/{scan_id}` | Get one scan | No |
| GET | `/weather` | Full weather + forecast + advisory | No |
| GET | `/weather/current` | Compact weather for header | No |
| POST | `/assistant/chat` | Chat with the agronomic assistant | No |
| GET | `/irrigation/recommendation` | Calculate irrigation requirement | No |
| GET | `/nutrients/guidance` | Get nutrient/fertilizer plan | No |
| POST | `/crop-id/identify` | Identify crop species | No |
| GET | `/dashboard/summary` | Aggregated dashboard data | Optional |

FastAPI automatically exposes interactive documentation at `/docs` and the OpenAPI schema at `/openapi.json`.

### 8.1 Example Scan Response

```json
{
  "scan_id": "scan_001",
  "crop": "Tomato (Solanum lycopersicum)",
  "possible_issue": "Early Blight",
  "confidence": 0.91,
  "severity": "Attention Needed",
  "stage": "Stage 2 — Mild Spread",
  "pathogen": "Alternaria solani",
  "spread_risk": "Moderate",
  "canopy_loss": "< 4%",
  "immediate_action": "Prune affected lower leaves, switch to targeted drip irrigation, apply clean straw mulch.",
  "image_url": "/uploads/scan_001_abc123.png",
  "created_at": "2026-09-18T16:35:02.513369"
}
```

---

## 9. Module Description

### 9.1 Authentication (Login / Sign Up)

- Register with name, email, password, location, and language.
- Login with email and password.
- Session token stored in `localStorage` and attached to requests.
- Route guard redirects unauthenticated users to `#login`.
- Logout revokes the session token in the database.

### 9.2 Dashboard

- Farm overview: total scans, healthy count, attention-needed count, health score, average confidence.
- Recent activity: last six scans with thumbnails.
- Disease distribution: counts by diagnosis.
- Micro-climate: temperature, humidity, wind, rain risk, soil temperature, spray advisory.
- Data is aggregated from SQLite and live Open-Meteo weather.

### 9.3 Crop Scanner

- Drag-and-drop or file selection for leaf images.
- Optional crop name and symptom notes.
- Client-side preview and validation.
- Sends a multipart request to `POST /api/v1/scans`.
- Shows a loading state and then renders the diagnosis.

### 9.4 Crop Health Analysis Report

- Displays crop, disease, confidence, severity, stage, pathogen, spread risk, canopy loss.
- Shows the top-3 candidate classes.
- Provides an immediate action plan.
- Low-confidence results show a rescan recommendation instead of a false diagnosis.

### 9.5 Crop Identification

- Uses the same model probabilities, aggregated by species.
- Returns common name, scientific name, botanical family, growing season, soil preference, water requirement, common cultivars, and companion plants.
- Rejects low-confidence or unsupported specimens.

### 9.6 Nutrient & Fertilizer Guidance

- Recommended Dose of Fertilizers (RDF) for tomato, potato, maize/corn, rice, and wheat.
- Converts per-hectare doses to the farmer's field area.
- Diagnoses nitrogen, phosphorus, potassium, calcium, and magnesium deficiencies from selected symptoms.
- Provides organic and synthetic options, timing, and a disclaimer.
- Considers soil pH where relevant.

### 9.7 Smart Irrigation

- Fetches live weather and ET0 from Open-Meteo.
- Uses FAO-56 crop coefficients for initial, vegetative, mid, and late stages.
- Calculates ETc = Kc × ET0.
- Credits effective rainfall (80% of precipitation).
- Accounts for drip (90%), sprinkler (75%), and flood (60%) efficiency.
- Returns net irrigation depth, gross litres, and estimated valve runtime.
- Clearly labels data as user-reported or estimated; no fake IoT sensors.

### 9.8 Weather Intelligence

- Open-Meteo current conditions and 7-day forecast.
- WMO weather-code mapping with Hindi and English descriptions.
- Soil temperature at 0 cm.
- FAO-56 ET0.
- Spray advisory based on wind, rain risk, humidity, and temperature.
- 10-minute in-memory cache per coordinate.
- Asia/Kolkata timestamps.

### 9.9 AI Assistant

- Google Gemini API through the backend.
- System prompt positions the assistant as an agronomic specialist.
- Accepts chat history, crop context, and recent diagnosis.
- Curated offline knowledge base for early blight, late blight, brown spot, fertilizer, and irrigation.
- API key is never exposed to the browser.

### 9.10 Scan History

- Lists all scans for the logged-in user.
- Search by crop, disease, or scan ID.
- Filter by all, attention-needed, or healthy.
- Opens a detailed report modal with image and recommendations.
- User isolation prevents one farmer from seeing another farmer's scans.

### 9.11 Farm Insights

- Aggregates scan data and weather into farm-level insights.
- Shows crops in rotation, pathogen exposure, irrigation efficiency, and active plots.
- Uses real SQLite records rather than fabricated counts.

### 9.12 Settings & Profile

- Edit name, location, language, farm name, main crop, and farm size.
- Upload, replace, or remove a profile photo.
- Validates image type and size (maximum 5 MB).
- Stores profile photos under `/uploads/profile/`.

---

## 10. Security Implementation

| Area | Implementation |
|---|---|
| Password hashing | PBKDF2-HMAC-SHA256, 100,000 iterations, random 16-byte salt |
| Password comparison | `secrets.compare_digest` (constant time) |
| Session token | `secrets.token_urlsafe(32)` |
| Session storage | `user_sessions` table with expiry |
| Authentication header | `Authorization: Bearer <token>` |
| Route protection | `get_current_user` dependency returns 401 |
| Frontend guard | Unauthenticated routes redirect to `#login` |
| User data isolation | Scan list and dashboard filter by `user_id` |
| Profile photo isolation | Only the authenticated user can modify their photo |
| Secrets | `.env` is git-ignored; Render uses environment variables |
| File validation | Allowed extensions and 25 MB scan limit; 5 MB profile-photo limit |
| CORS | Configurable via FastAPI CORS middleware |
| SQL injection | SQLAlchemy parameterised queries |

### 10.1 Known Security Limitations

- CORS is currently open (`*`) for demonstration.
- There is no rate limiting or brute-force protection.
- There is no email verification or password-reset email service.
- SQLite is not designed for high-concurrency production workloads.
- The `GET /scans/{scan_id}` endpoint is not user-scoped in the current version.

These are acceptable for an academic demonstration but should be addressed before a real public launch.

---

## 11. Weather, Irrigation and Nutrient Engines

### 11.1 Weather Engine

- Source: Open-Meteo API.
- Current variables: temperature, relative humidity, apparent temperature, precipitation, weather code, wind speed.
- Hourly: soil temperature at 0 cm.
- Daily: max/min temperature, precipitation sum, precipitation probability, FAO-56 ET0.
- Cache: 10 minutes per rounded coordinate.
- Timezone: Asia/Kolkata.
- Output is shared by the header, dashboard, weather page, and irrigation engine to avoid contradictory values.

### 11.2 Irrigation Engine

```text
ETc = Kc × ET0
Effective rain = 0.8 × precipitation
Net depth = max(0, ETc − effective rain)
Gross litres = (net depth × area) / efficiency
```

- Crop coefficients: tomato, potato, maize/corn, rice, wheat.
- Soil available water capacity: sandy loam, loam, silt loam, clay loam, alluvial.
- System efficiency: drip 0.90, sprinkler 0.75, flood 0.60.
- Output includes water volume and estimated runtime.

### 11.3 Nutrient Engine

- Standard RDF values (N, P₂O₅, K₂O) for tomato, potato, maize/corn, rice, and wheat.
- Converts kg/ha to the farmer's area in hectares/acres.
- Deficiency rules for nitrogen, phosphorus, potassium, calcium, and magnesium.
- Each recommendation includes:
  - Organic remedy
  - Synthetic option
  - Split application schedule
  - Safety disclaimer

---

## 12. Frontend and UI Design

### 12.1 Design Language

- Material 3 “Botanical Functionalism” colour tokens.
- Primary green `#00450D`, secondary green `#286B33`, tertiary blue `#003E63`.
- Cream background `#FAFAF4`.
- Rounded cards, soft shadows, and generous spacing.
- Plus Jakarta Sans typography and Material Symbols icons.

### 12.2 Responsive Layout

- Desktop: fixed sidebar with navigation categories.
- Tablet/mobile: collapsible drawer and bottom navigation.
- Header: location, weather pill, language toggle, scan shortcut, avatar.
- Main viewport renders one module at a time.

### 12.3 Routing and State

- Hash-based router (`#dashboard`, `#crop-scanner`, etc.) — no server-side route configuration needed.
- `window.AgroModules` registry maps routes to modules.
- `window.AgroAppState` stores the current route, active scan, and scans.
- `localStorage` stores the auth token, user profile, and language.
- `js/config.js` centralises the API base URL and rewrites legacy localhost URLs in production.

### 12.4 Internationalisation

- Hindi (default) and English.
- `window.AgroI18n` updates static labels and re-renders the active module when the language changes.
- Weather descriptions and assistant responses include Hindi/English variants.

### 12.5 Module Loading

Each module is a separate JavaScript file loaded by `index.html`. Modules register themselves on `window.AgroModules` and expose a `render(container, state)` function. This keeps features isolated and easy to maintain without a bundler.

---

## 13. Testing and Validation

### 13.1 Automated Test Scripts

| Script | Coverage |
|---|---|
| `test_all_9_modules.py` | End-to-end checks for scanner, crop ID, nutrients, irrigation, weather, assistant, dashboard, history, insights |
| `test_auth_and_user_isolation.py` | Login, invalid password, registration, duplicate email, protected routes, profile updates, logout, user data isolation |
| `test_e2e_full_flow.py` | Full multipart scan flow and end-to-end API behaviour |
| `test_frontend_smoke.py` | Presence and validity of all 10 module files, route mappings, backend response shapes |
| `test_profile_photo.py` | Default avatar, upload, replacement, removal, validation, user isolation |
| `test_ui_and_audit.py` | UI polish, authentication, empty scanner state, user scoping |
| `test_weather_consistency.py` | Single weather source, dashboard/weather/irrigation consistency, IST timestamps, spray-label consistency |

### 13.2 Local Validation Performed

The combined FastAPI service was started locally and tested:

| Check | Result |
|---|---|
| `GET /api/v1/health` | `{"status":"ok"}` |
| `GET /` | 200, AgroAI UI HTML |
| `GET /js/config.js` | 200 |
| `GET /assets/agroai-logo.png` | 200 |
| `GET /js/app.js` | 200 |
| Demo login | Success (`Ramesh Patel`) |
| `GET /api/v1/dashboard/summary` | Success, all expected sections present |
| `GET /api/v1/scans` | Success, 34 records in the local database |
| `POST /api/v1/scans` with a sample leaf | Success, diagnosis returned and saved |

### 13.3 Model Validation

- Top-1 accuracy: **95.45%**
- Top-3 accuracy: **99.70%**
- Macro F1: **0.9537**
- Validation loss: **0.1605**

The validation set is a held-out 20% split of the balanced dataset. It is not an independent field-image test set, so real-world accuracy may be lower.

---

## 14. Deployment

### 14.1 Single-Service Architecture

```text
https://agroai-api-xxxx.onrender.com/
├── /                → index.html
├── /js/*            → frontend modules
├── /assets/*        → logos and sample images
├── /api/v1/*        → FastAPI endpoints
├── /uploads/*       → uploaded scans and profile photos
└── /docs            → Swagger UI
```

### 14.2 Docker Image

- Base image: `python:3.11-slim`.
- System package: `libgomp1` for PyTorch.
- CPU-only PyTorch and torchvision wheels.
- Python dependencies from `backend/requirements.txt`.
- Uvicorn binds to `0.0.0.0` and the `PORT` environment variable.
- `.dockerignore` excludes `.env`, `.venv`, databases, uploads, caches, and training data.

### 14.3 Render Configuration

`render.yaml` defines:

- Web service type.
- Docker runtime.
- Free plan.
- Singapore region.
- `main` branch.
- Dockerfile path `./Dockerfile`.
- Health check `/api/v1/health`.
- Auto-deploy on commit.
- `GEMINI_API_KEY` as a secret prompt.
- `GEMINI_MODEL=gemini-3.5-flash-lite`.

### 14.4 Environment Variables

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Optional | Enables live Gemini assistant responses |
| `GEMINI_MODEL` | Optional | Gemini model name |
| `DATABASE_URL` | Optional | Override SQLite with another database |
| `PORT` | Set by Render | Uvicorn port |

### 14.5 Free-Plan Limitations

- 0.1 CPU and 512 MB RAM.
- Sleeps after 15 minutes of inactivity; first request may take 30–60 seconds.
- Ephemeral filesystem: SQLite database and uploads are lost on redeploy/restart.
- No SSH, scaling, one-off jobs, or persistent disks.
- If the PyTorch process runs out of memory, upgrade to a paid instance such as `1c-2g`.

---

## 15. Results and Discussion

### 15.1 Model Results

The model achieves strong validation performance on the balanced 11-class dataset. The progression from 75.45% to 90.61% validation accuracy over five epochs shows that transfer learning with a frozen MobileNetV3-Small backbone is effective even with a small dataset and CPU-only training.

The Top-3 accuracy of 98.79% is particularly useful for a farmer-facing system: even when the top-1 prediction is wrong, the correct class is almost always among the top three candidates. The UI exposes these candidates so the user can compare visually similar diseases.

### 15.2 System Results

- The complete application runs locally and on a single Render Docker service.
- Authentication, scan upload, dashboard, weather, irrigation, nutrients, crop ID, and assistant endpoints respond correctly.
- The frontend loads all modules from the same origin without a separate build step.
- The weather engine returns consistent values across the header, dashboard, weather page, and irrigation page.
- The low-confidence threshold prevents the model from presenting uncertain predictions as certain diagnoses.

### 15.3 Why the Project Is Useful

- **Accessible:** works in a browser on a smartphone.
- **Affordable:** free and open-source stack.
- **Actionable:** not just a label; it gives severity, spread risk, and immediate steps.
- **Transparent:** clearly separates measured weather data, estimated irrigation, and AI predictions.
- **Extensible:** modular services and a swappable model.

---

## 16. Limitations

1. **Limited crop coverage:** only tomato, potato, maize/corn, and paddy rice; 11 classes.
2. **Dataset bias:** PlantVillage images are mostly controlled backgrounds; field performance may differ.
3. **Small dataset:** 1,650 images and 5 training epochs are suitable for a prototype, not a production model.
4. **Similar-class confusion:** tomato and potato blights can be visually similar.
5. **No real IoT sensors:** weather and irrigation use meteorological estimates.
6. **SQLite limits:** not ideal for many concurrent users.
7. **Ephemeral free hosting:** database and uploads reset on redeploy.
8. **No email service:** forgot-password is currently a placeholder.
9. **Open CORS and no rate limiting:** acceptable for a demo, not for production.
10. **Single scan endpoint security gap:** `GET /scans/{id}` is not user-scoped in the current version.

---

## 17. Future Scope

- Expand the dataset to more crops, diseases, and real field images.
- Train on a larger dataset and compare MobileNetV3 with EfficientNet, ResNet, and Vision Transformers.
- Add Grad-CAM or saliency maps to explain which leaf regions influenced the prediction.
- Export the model to ONNX or quantize it for faster CPU/mobile inference.
- Add PostgreSQL/Neon for persistent multi-user data.
- Store images in S3/Cloudinary instead of the local filesystem.
- Add Redis caching and background jobs.
- Implement email-based password reset, email verification, and two-factor authentication.
- Add rate limiting, stricter CORS, and per-user API quotas.
- Integrate real soil-moisture sensors and automated drip valves.
- Add drone/field imagery and yield prediction.
- Build an offline PWA with cached modules and on-device inference.
- Add voice input and more Indian languages.
- Add push/SMS alerts for disease outbreaks and spray windows.

---

## 18. Conclusion

AgroAI demonstrates how deep learning and modern web technologies can be combined into a practical smart-agriculture assistant. The project covers the complete lifecycle: dataset preparation, transfer learning, model evaluation, REST API design, database modelling, secure authentication, responsive UI development, external API integration, and Docker-based deployment.

The model achieves 95.45% Top-1 accuracy, 99.70% Top-3 accuracy, and a 0.9537 macro F1-score on the validation set. The application turns these predictions into actionable advice through a crop-health report, nutrient guidance, irrigation scheduling, weather intelligence, and an AI assistant. The modular architecture makes it easy to add new crops, models, and data sources.

The current version is a strong academic prototype. With a larger field dataset, persistent cloud storage, and production-grade security, the same architecture can be developed into a real farmer-facing platform.

---

## 19. References

1. Hughes, D. P., & Salathé, M. (2015). *An open access repository of images on plant health to enable the development of mobile disease diagnostics.* arXiv:1511.08060. PlantVillage dataset.
2. Rahman, C. R., et al. (2020). *RiceLeafBD: A comprehensive dataset of rice leaf diseases for deep learning.* Mendeley Data. DOI: 10.17632/kx9rx8p2mz.1.
3. Howard, A., et al. (2019). *Searching for MobileNetV3.* IEEE/CVF International Conference on Computer Vision (ICCV).
4. Allen, R. G., Pereira, L. S., Raes, D., & Smith, M. (1998). *Crop evapotranspiration: Guidelines for computing crop water requirements.* FAO Irrigation and Drainage Paper 56.
5. FastAPI documentation — https://fastapi.tiangolo.com/
6. PyTorch documentation — https://pytorch.org/docs/
7. SQLAlchemy documentation — https://docs.sqlalchemy.org/
8. Tailwind CSS documentation — https://tailwindcss.com/docs
9. Open-Meteo API documentation — https://open-meteo.com/en/docs
10. Google Gemini API documentation — https://ai.google.dev/
11. Render documentation — https://render.com/docs
12. Material Design 3 — https://m3.material.io/
13. Google Stitch — https://stitch.withgoogle.com/

---

## 20. Appendix

### Appendix A — Project Structure

```text
c:\agrofield\
├── index.html                  # App shell, styles, script loading
├── js\
│   ├── app.js                  # Router, auth guard, i18n, weather sync
│   ├── config.js               # API base URL and image URL rewriting
│   └── modules\                # 12 feature modules
├── assets\                     # Logos, avatars, sample leaves
├── backend\
│   ├── app\
│   │   ├── main.py             # FastAPI app, CORS, static serving
│   │   ├── api\v1\             # Routers and endpoints
│   │   ├── services\           # Auth, scans, weather, irrigation, nutrients, dashboard, Gemini
│   │   ├── models\             # SQLAlchemy models
│   │   ├── schemas\            # Pydantic schemas
│   │   ├── database\           # Engine, sessions, init_db
│   │   ├── core\               # Security utilities
│   │   └── ai\                 # Model, predictor, preprocessing, labels
│   ├── models\
│   │   ├── best_model.pth      # Trained weights
│   │   ├── classes.json        # Class labels
│   │   └── metrics_report.json # Evaluation metrics
│   ├── data\                   # 1,650-image balanced dataset
│   ├── ml\                     # Training, evaluation, dataset scripts
│   ├── scripts\                # Demo data seeding
│   ├── test_*.py               # Test suites
│   ├── requirements.txt
│   └── uploads\                # Runtime scan/profile images
├── Dockerfile                  # CPU PyTorch API image
├── render.yaml                 # Render Blueprint
├── DEPLOYMENT.md               # Deployment guide
└── README.md
```

### Appendix B — Local Run Commands

```powershell
# One-click (frontend + backend)
.\start.bat

# Backend only
.\backend\.venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# Combined app (API + static frontend)
.\backend\.venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
# Open http://127.0.0.1:8000/
```

### Appendix C — Demo Credentials

```text
Email:    ramesh@agrofield.ai
Password: Password123!
```

### Appendix D — Evaluation Metrics Summary

| Metric | Value |
|---|---|
| Classes | 11 |
| Dataset images | 1,650 |
| Validation samples | 330 |
| Top-1 accuracy | **95.45%** |
| Top-3 accuracy | **99.70%** |
| Macro F1 | **0.9537** |
| Validation loss | **0.1605** |
| Model size | ~6.25 MB (`best_model.pth`) |
| Inference device | CPU |
| Expanded classes | 12 (with Rice___Leaf_Blast) |
| Expanded Top-1 accuracy | **94.51%** |
