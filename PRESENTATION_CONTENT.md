# AgroAI — Presentation Kit

Ye file aapke liye hai: **kya bolna hai, kaise demo karna hai, aur teacher ke sawaalon ke jawab**.

## Files

| File | Kya hai |
|---|---|
| `PROJECT_REPORT.md` | Detailed project report (20 sections) |
| `AgroAI_Presentation.pptx` | Ready 24-slide presentation (16:9) |
| `PRESENTATION_CONTENT.md` | Ye file — script, demo plan, viva Q&A |
| `make_presentation.py` | PPT regenerate karne ka script |

> PPT me jo `______________________` aur `[your-service]` placeholders hain, unhe apni details se replace kar lena.

---

## 1. 30-second pitch (yaad kar lo)

> “AgroAI ek web application hai jisme farmer leaf ki photo upload karta hai. MobileNetV3-Small CNN 11 classes me se crop disease detect karta hai aur confidence, severity, pathogen, spread risk aur immediate action plan deta hai. Iske saath crop identification, NPK fertilizer guidance, FAO-56 irrigation, live weather aur Gemini AI assistant bhi hai. Backend FastAPI + SQLite par bana hai, aur poora app ek single Docker service ke roop me Render par deploy hota hai. Validation accuracy 90.61% aur top-3 accuracy 98.79% hai.”

---

## 2. Slide-by-slide — kya bolna hai

### Slide 1 — Title
- “Sir/Ma’am, mera project **AgroAI — AI-Powered Smart Agriculture Assistant** hai.”
- “Ye ek web application hai jo crop disease detection, nutrition, irrigation aur weather ko ek hi platform par laata hai.”

### Slide 2 — Problem Statement
- “Aaj farmer ko teen problems hain: disease late pata chalti hai, expert diagnosis costly aur slow hai, aur advice generic hoti hai.”
- “Weather, disease, fertilizer aur irrigation ke tools alag-alag hain — koi single decision-support system nahi hai.”

### Slide 3 — Objectives
- “Main goal hai ek accurate but practical system banana.”
- “Sirf disease ka naam nahi, balki confidence, severity, risk aur action plan dena.”
- “Saath me crop ID, NPK guidance, irrigation, weather, assistant aur secure accounts.”

### Slide 4 — Solution Overview
- “Solution me 9 modules hain.”
- “Core module hai **Disease Scanner + Health Report**. Baaki modules farmer ko complete decision support dete hain.”
- “Sab kuch ek hi web app me hai, isliye farmer ko 5 alag apps nahi chahiye.”

### Slide 5 — System Architecture
- “Browser se request FastAPI par jaati hai.”
- “FastAPI authentication, validation, static frontend aur uploads sab handle karta hai.”
- “Aage teen cheezein hain: SQLite database, PyTorch model, aur external APIs — Open-Meteo aur Gemini.”
- “Important point: frontend aur backend **same origin** se serve hote hain, isliye CORS aur separate deployment ka jhanjhat nahi hai.”

### Slide 6 — Technology Stack
- “Frontend plain HTML, Tailwind CSS aur vanilla JavaScript hai — koi build step nahi.”
- “Backend FastAPI hai kyunki Pydantic validation, auto Swagger docs aur async support milta hai.”
- “Model PyTorch CPU par chalta hai, database SQLite hai, aur deployment Docker + Render se hota hai.”

### Slide 7 — Dataset
- “Dataset balanced hai: 1,650 images, 11 classes, har class me 150 images.”
- “80/20 split hai — 1,320 training aur 330 validation images.”
- “PlantVillage se 10 classes aur RiceLeafBD se 1 rice class li hai.”
- “Balance zaroori hai taaki model minority class ko ignore na kare.”

### Slide 8 — Model Architecture
- “MobileNetV3-Small pretrained backbone use kiya hai.”
- “Backbone freeze kiya, sirf custom classification head train kiya.”
- “Head hai: 576 → 1024 → Hardswish → Dropout → 11 classes.”
- “Model sirf ~6.25 MB ka hai, CPU par easily chalta hai.”

### Slide 9 — Training Configuration
- “Optimizer AdamW, learning rate 1e-3, loss CrossEntropy, scheduler CosineAnnealingLR.”
- “Batch size 16, 5 epochs, seed 42 — CPU par train kiya.”
- “Training augmentation me crop, flips, rotation aur colour jitter use kiya.”
- “Best checkpoint validation accuracy ke basis par save hota hai.”

### Slide 10 — Results
- “Top-1 accuracy **90.61%**, top-3 **98.79%**, macro F1 **90.54%**.”
- “Top-3 isliye useful hai kyunki tomato-potato ke similar diseases me farmer ko shortlist mil jaati hai.”
- “Sabse hard class Tomato Target Spot thi, F1 0.77.”
- “Ye held-out validation split hai, independent field test nahi — ye honesty zaroori hai.”

### Slide 11 — Training History
- “Har epoch me validation accuracy badhi: 75.45% se 90.61%.”
- “Epoch 5 best tha, validation loss 0.249.”
- “Train aur validation curves close hain, isliye overfitting control me hai.”

### Slide 12 — How a Crop Scan Works
- “Farmer image upload karta hai.”
- “Server format aur 25 MB limit validate karta hai.”
- “Image resize, center crop, tensor aur normalization ke baad model me jaati hai.”
- “Agar confidence 55% se kam hai to system guess nahi karta — rescan bolta hai.”
- “Warna label ko pathology metadata se map karke SQLite me save karta hai.”

### Slide 13 — Demo 1: Dashboard & Scanner
- “Dashboard par total scans, healthy vs attention-needed, health score aur average confidence dikhta hai.”
- “Recent activity aur live weather bhi same page par hai.”
- “Scanner me drag-and-drop se leaf image upload hoti hai.”

### Slide 14 — Demo 2: Report & Crop ID
- “Report me disease, confidence, severity, stage, pathogen, spread risk aur action plan hai.”
- “Top-3 candidates bhi dikhaye jaate hain.”
- “Crop ID same model ke probabilities ko species-wise sum karke botanical profile deta hai.”
- “50% se kam species confidence par unidentified specimen message aata hai.”

### Slide 15 — Demo 3: Nutrients & Irrigation
- “Nutrients module ICAR-style RDF use karta hai aur area ke hisaab se NPK quantity deta hai.”
- “Deficiency symptoms se N, P, K, Ca, Mg diagnose karta hai; organic aur synthetic dono options deta hai.”
- “Irrigation module FAO-56 use karta hai: ETc = Kc × ET0.”
- “Effective rainfall 80% maan kar, drip/sprinkler/flood efficiency ke saath litres aur runtime nikalta hai.”

### Slide 16 — Demo 4: Weather & AI Assistant
- “Weather Open-Meteo se aata hai: current, 7-day forecast, soil temperature aur ET0.”
- “Spray advisory wind, rain, humidity aur temperature par based hai.”
- “Assistant Gemini se chalta hai, lekin API key sirf backend me rehti hai.”
- “Key na ho ya API fail ho to curated offline knowledge base se answer milta hai.”

### Slide 17 — Demo 5: History, Insights & Settings
- “History user-specific hai — ek farmer doosre ka data nahi dekh sakta.”
- “Search aur filter available hain.”
- “Insights real SQLite data se crop rotation, pathogen exposure aur confidence aggregate karta hai.”
- “Settings me profile, farm details, language aur profile photo manage hoti hai.”

### Slide 18 — Database Design
- “Teen tables hain: `users`, `user_sessions`, `scans`.”
- “User ke multiple scans aur multiple sessions ho sakte hain.”
- “Scans aur dashboard queries hamesha `user_id` se filter hoti hain.”
- “`init_db()` tables banata hai, demo user seed karta hai aur orphan scans assign karta hai.”

### Slide 19 — Security & Authentication
- “Password PBKDF2-HMAC-SHA256 se hash hota hai — 100,000 iterations aur random salt.”
- “Comparison constant-time hai, isliye timing attack nahi hota.”
- “Session token `secrets.token_urlsafe(32)` se banta hai aur database me expiry ke saath store hota hai.”
- “Protected routes bina token ke 401 dete hain.”
- “Limitations bhi batao: open CORS, no rate limiting, no email reset — demo scope.”

### Slide 20 — Testing & Validation
- “7 automated test scripts hain.”
- “Inme 9 modules, auth + user isolation, full multipart flow, frontend smoke, profile photo, UI audit aur weather consistency cover hoti hai.”
- “Local combined service par health, login, dashboard aur scan sab test kiya.”

### Slide 21 — Deployment
- “Ek hi Render Docker service par frontend aur backend dono chalte hain.”
- “FastAPI `/` par UI, `/api/v1` par API, `/uploads` par images aur `/docs` par Swagger deta hai.”
- “Docker image me Python 3.11, CPU PyTorch aur libgomp1 hai.”
- “Free plan ki limits batao: 512 MB RAM, 0.1 CPU, sleep, ephemeral disk.”

### Slide 22 — Limitations & Future Scope
- “Limitations honestly batao: sirf 4 crops, 11 classes, lab-style dataset, 5 epochs, no IoT sensors.”
- “Free hosting par SQLite aur uploads restart se reset ho jaate hain.”
- “Future me field images, EfficientNet/ViT comparison, Grad-CAM, ONNX, PostgreSQL/S3, email reset, 2FA aur IoT sensors.”

### Slide 23 — Conclusion
- “Project ka end-to-end pipeline complete hai: data → model → API → UI → auth → deployment.”
- “Accuracy achhi hai, lekin asli value actionable report aur integrated modules me hai.”
- “Ye ek strong academic prototype hai jise production platform me extend kiya ja sakta hai.”

### Slide 24 — Thank You
- “Thank you. Main demo aur questions ke liye ready hoon.”

---

## 3. Live demo script (3–4 minutes)

> Demo se pehle URL ek baar khol lena, taaki free instance sleep se jaag jaye. First request 30–60 sec le sakti hai.

1. **Open** `https://[your-service].onrender.com/`
2. **Login**
   - Email: `ramesh@agrofield.ai`
   - Password: `Password123!`
3. **Dashboard** — total scans, health score, recent activity, live weather dikhao.
4. **Scanner** — `assets/tomato-leaf-sample.png` upload karo, crop “Tomato” select karo.
5. **Report** — confidence, severity, pathogen, spread risk aur action plan highlight karo.
6. **Crop ID** — same image se species aur botanical profile dikhao.
7. **Nutrients** — crop, area aur deficiency select karke NPK output dikhao.
8. **Irrigation** — crop, stage, soil aur method select karke litres/runtime dikhao.
9. **Weather** — current + 7-day forecast aur spray advisory dikhao.
10. **Assistant** — poocho: “Tomato late blight ka treatment kya hai?” Answer/fallback dikhao.
11. **History** — naya scan list me aa gaya, search/filter dikhao.
12. **Settings** — Hindi/English toggle aur profile photo section dikhao.

**Backup plan:** Agar internet ya Render slow ho, to pehle se screenshots le kar rakho. PPT me demo slides text-based hain, isliye screenshots add karna easy hai.

---

## 4. Viva Q&A — teacher ke common sawaal

### Q1. MobileNetV3-Small hi kyun?
Kyunki ye lightweight hai, depthwise separable convolutions use karta hai, pretrained ImageNet weights available hain, aur CPU par fast chalta hai. Model size ~6.25 MB hai, jo free hosting ke liye practical hai.

### Q2. Backbone freeze kyun kiya?
Dataset sirf 1,650 images ka hai. Poora network train karne par overfitting hota. ImageNet features already edges, textures aur shapes seekh chuke hain, isliye sirf classification head train kiya. Training fast bhi rahi.

### Q3. 80/20 split kaise kiya?
Har class se 150 images me se 120 training aur 30 validation me gayi. Isse class balance train aur validation dono me maintain rahta hai. Seed 42 use kiya taaki split reproducible ho.

### Q4. Accuracy kitni hai?
Top-1 accuracy **90.61%**, top-3 **98.79%**, macro F1 **90.54%**, validation loss **0.249**. Ye 330 held-out validation images par hai.

### Q5. Macro F1 kyun, simple accuracy kyun nahi?
Macro F1 har class ko equal weight deta hai. Agar model kisi ek disease ko ignore kare to macro F1 turant gir jaata hai. Isliye ye balanced performance ka better measure hai.

### Q6. Agar model confident na ho to kya hota hai?
Top probability 0.55 se kam hone par system disease label force nahi karta. “Uncertain Diagnosis / Rescan Recommended” return karta hai. Isse galat diagnosis se bachte hain.

### Q7. Crop Identification kaise kaam karta hai?
Same model ke 11 class probabilities ko species-wise sum karte hain — tomato, potato, corn, rice. Top species probability 0.50 se kam ho to specimen unidentified mark hota hai. Warna botanical catalog se scientific name, family, season, soil, water requirement, cultivars aur companion plants dete hain.

### Q8. Irrigation calculation ka formula kya hai?
`ETc = Kc × ET0`. Effective rainfall ko 80% maante hain. Net depth = max(0, ETc − effective rain). Gross litres = (net depth × area) / system efficiency. Drip 90%, sprinkler 75%, flood 60% efficiency.

### Q9. Weather real hai ya fake?
Open-Meteo API se real meteorological data aata hai — current conditions, 7-day forecast, soil temperature aur ET0. Lekin ye physical IoT sensor nahi hai. UI me clearly likha hai “Estimated via meteorological data” vs “User-reported”. Fake sensor data nahi banaya.

### Q10. Nutrient recommendation kahan se aaya?
ICAR-style Recommended Dose of Fertilizers (RDF) values use ki hain — tomato, potato, maize/corn, rice aur wheat ke liye. Area ke hisaab se kg/ha convert hota hai. Deficiency rules foliar symptoms par based hain. Har recommendation me disclaimer aur organic alternative hai.

### Q11. Database me kya hai?
Teen tables: `users`, `user_sessions`, `scans`. SQLAlchemy ORM use kiya hai. User ke multiple scans aur sessions hain. Scans aur dashboard queries user_id se filter hoti hain, isliye data isolation milta hai.

### Q12. Password security kaise ki?
PBKDF2-HMAC-SHA256, 100,000 iterations, random 16-byte salt. Compare `secrets.compare_digest` se constant-time hota hai. Session token `secrets.token_urlsafe(32)` se generate hota hai aur database me expiry ke saath store hota hai.

### Q13. SQLite kyun, PostgreSQL kyun nahi?
Academic single-instance project ke liye SQLite zero-configuration aur sufficient hai. Production multi-user system ke liye PostgreSQL better hoga — ye future scope me mention kiya hai.

### Q14. FastAPI kyun?
Pydantic se request validation automatic milti hai, async support hai, auto Swagger docs `/docs` par milte hain, aur same service se static frontend bhi serve ho jaata hai. Isse deployment simple ho gaya.

### Q15. Frontend aur backend alag kyun nahi?
Single service se CORS, do URLs aur do deployments ka issue khatam ho jata hai. FastAPI `/` par UI, `/api/v1` par API aur `/uploads` par images deta hai. Render par ek hi Docker service chalani padti hai.

### Q16. Gemini API key safe hai?
Haan. Key sirf backend environment variable me hai. Frontend kabhi key nahi dekhta. Request backend se Gemini API ko jaati hai. Key na ho to curated offline knowledge base fallback answer deta hai.

### Q17. Project ki limitations kya hain?
Sirf 4 crops aur 11 classes; PlantVillage images lab-style hain; dataset small hai aur sirf 5 epochs train kiya; koi physical IoT sensor nahi; SQLite aur uploads free Render par restart se reset ho jaate hain; email reset, rate limiting aur 2FA abhi nahi hain.

### Q18. Future scope kya hai?
More crops aur real field images, EfficientNet/ResNet/ViT comparison, Grad-CAM explanations, ONNX/quantization, PostgreSQL + S3/Cloudinary, email reset/2FA/rate limiting, IoT soil sensors, PWA/offline mode aur more Indian languages.

### Q19. Transfer learning kya hai?
ImageNet par trained model ke features reuse karna. Humne MobileNetV3-Small ka backbone freeze kiya aur sirf naya 11-class head train kiya. Isse kam data aur CPU par bhi achhi accuracy mili.

### Q20. 224×224 input kyun?
Ye ImageNet pretrained models ka standard input size hai. Isse pretrained weights ke expectations match karte hain. Inference me pehle 256 px resize, phir center crop 224 karte hain.

### Q21. Top-3 accuracy ka matlab?
Model top 3 predictions deta hai. Agar correct class un teen me hai to top-3 accuracy count hoti hai. Similar diseases me farmer ko shortlist milti hai, isliye ye practical metric hai.

### Q22. Unsupported image par kya hota hai?
Extension `.jpg`, `.jpeg`, `.png`, `.webp`, `.heic` allowed hai; 25 MB se bada file reject hota hai. Model low-confidence ho to rescan bolta hai. Crop ID me species confidence 0.50 se kam ho to unidentified message aata hai.

### Q23. Email reset kaam kyun nahi karta?
Abhi koi SMTP/Resend service configure nahi hai. Button sirf placeholder alert dikhata hai. Real reset ke liye email provider aur token flow chahiye — future scope me hai.

### Q24. Render free tier par kya hota hai?
512 MB RAM, 0.1 CPU, 15 min inactivity ke baad sleep, aur ephemeral filesystem. SQLite database aur uploaded images restart/redeploy par reset ho jaate hain. PyTorch model load par OOM ho to 1c-2g plan chahiye.

### Q25. Aapne khud kya implement kiya?
Main project ka end-to-end implementation kar sakta hoon: dataset preparation aur training pipeline, FastAPI endpoints, auth aur session security, SQLite models, frontend modules, weather/irrigation/nutrient services, Docker image aur Render deployment. Open-source libraries aur public APIs ka use kiya hai — unhe report ke references me credit kiya hai.

> Agar teacher “ye sab aapne banaya?” poochhe to libraries/APIs ka credit do aur apna implementation focus batao. Honest explanation zyada strong lagta hai.

---

## 5. A-to-Z — project me kya-kya use hua

### Frontend
- HTML5, Tailwind CSS (CDN), Material 3 design tokens
- Vanilla JavaScript ES6, hash-based router, fetch API
- `localStorage` for auth token, user profile, language
- Responsive layout, Hindi/English i18n toggle
- Separate JS modules for dashboard, scanner, report, crop ID, nutrients, irrigation, weather, assistant, history, insights, settings, auth

### Backend
- Python 3.11, FastAPI, Uvicorn
- Pydantic v2 schemas, python-multipart for uploads
- python-dotenv for local environment variables
- SQLAlchemy 2.x ORM, SQLite database
- Static file serving (`/`, `/js`, `/assets`, `/uploads`)
- CORS middleware, health check endpoint

### AI / ML
- PyTorch (CPU), torchvision
- MobileNetV3-Small pretrained on ImageNet
- Transfer learning, frozen backbone, custom classification head
- CrossEntropyLoss, AdamW, CosineAnnealingLR
- Data augmentation: random crop, flips, rotation, colour jitter
- Softmax, top-3 predictions, 55% confidence threshold
- Pillow + NumPy for image loading and preprocessing
- 11-class model checkpoint (`best_model.pth`), ~6.25 MB

### Dataset & Agronomy
- PlantVillage (10 classes, CC0 1.0)
- RiceLeafBD (1 rice class, CC BY 4.0)
- 1,650 images, 11 classes, 150 per class
- 80/20 train-validation split, seed 42
- FAO-56 crop coefficients (Kc), ET0, effective rainfall
- ICAR-style Recommended Dose of Fertilizers (N, P₂O₅, K₂O)
- N/P/K/Ca/Mg deficiency symptom rules
- Drip/sprinkler/flood irrigation efficiencies

### External APIs
- Open-Meteo — current weather, 7-day forecast, soil temperature, ET0
- Google Gemini — optional AI assistant
- Offline knowledge base — fallback for assistant

### Security
- PBKDF2-HMAC-SHA256, 100,000 iterations, random 16-byte salt
- `secrets.compare_digest` constant-time comparison
- `secrets.token_urlsafe(32)` session tokens
- Bearer token authentication, 30-day session expiry
- User-scoped scans, dashboard and profile photo
- `.env` git-ignored; Render environment variables in production

### DevOps & Tools
- Git, GitHub
- Docker, `python:3.11-slim`, `libgomp1`
- CPU-only PyTorch/torchvision wheels
- Render Blueprint (`render.yaml`), Docker runtime
- Health check `/api/v1/health`, auto-deploy on `main`
- PowerShell local scripts (`start.bat`, `serve.ps1`)
- 7 Python test suites for API, auth, UI, weather and full flow

---

## 6. 10-minute presentation plan

Agar time kam hai:

| Time | Slides |
|---|---|
| 0:00–0:30 | 1 — Title |
| 0:30–2:00 | 2, 3, 4 — Problem, objectives, solution |
| 2:00–3:00 | 5, 6 — Architecture, tech stack |
| 3:00–5:00 | 7, 8, 9 — Dataset, model, training |
| 5:00–6:00 | 10, 11 — Results |
| 6:00–7:00 | 12 — Scan flow |
| 7:00–8:30 | 13–17 — Demo walkthrough (quick) |
| 8:30–9:15 | 21 — Deployment |
| 9:15–10:00 | 22, 23, 24 — Limitations, conclusion, Q&A |

**Short version (15 slides):** 1, 2, 3, 4, 5, 6, 8, 10, 12, 13, 14, 15, 21, 23, 24.

---

## 7. Presentation tips

1. **Slides mat padho.** Har slide par 1–2 line bolo, phir example do.
2. **Demo anchor rakho.** Leaf scan se shuru karo, phir baaki modules dikhao.
3. **Numbers yaad rakho:** 1,650 images, 11 classes, 90.61% top-1, 98.79% top-3, 90.54% F1.
4. **Limitations khud batao.** Isse teacher ko lagta hai ki aapko project samajh hai.
5. **“Decision support, not replacement”** — ye line zaroor bolo. Ye project doctor/agronomist ko replace nahi karta.
6. **Backup screenshots** rakho. Render free instance sleep kar sakta hai.
7. **Placeholders replace karo:** naam, course, guide, session aur Render URL.
8. **Agar PPT me changes chahiye:** `make_presentation.py` edit karke dobara run kar sakte ho:
   ```powershell
   backend\.venv\Scripts\python.exe make_presentation.py
   ```
   Ya seedha PowerPoint me open karke edit kar lo.
