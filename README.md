# 🏢 SafeJ (Safe Jai)

### AI-powered commercial property rental platform for businesses in Bishkek, Kyrgyzstan

**SafeJ** helps entrepreneurs find commercial spaces that match their business needs. Instead of choosing a property based only on price and size, users can evaluate whether a particular location has the potential to support their business.

The platform combines a property catalog, AI-powered recommendations, and location intelligence to help entrepreneurs make more informed rental decisions.

**Developed during HACK BISHKEK | December 14–18, 2026**

<p align="center">
  <a href="https://safej-frontend.onrender.com">
    <img src="https://img.shields.io/badge/Live_Demo-Visit_SafeJ-8CC63F?style=for-the-badge" alt="Live Demo"/>
  </a>
  <a href="https://rentspace-backend-3wvl.onrender.com/swagger-ui/index.html">
    <img src="https://img.shields.io/badge/API-Swagger-85A832?style=for-the-badge" alt="Swagger"/>
  </a>
  <a href="https://safej-ai.onrender.com/docs">
    <img src="https://img.shields.io/badge/AI-Documentation-4169E1?style=for-the-badge" alt="AI Docs"/>
  </a>
</p>

---

## 🌐 Live Services

| Service | Description | Link |
|---|---|---|
| Frontend | Main web application | [Open SafeJ](https://safej-frontend.onrender.com) |
| Backend | Java REST API | [Backend API](https://rentspace-backend-3wvl.onrender.com) |
| Swagger | Backend API documentation | [Swagger UI](https://rentspace-backend-3wvl.onrender.com/swagger-ui/index.html) |
| AI Service | Python recommendation service | [AI API](https://safej-ai.onrender.com) |
| AI Documentation | FastAPI documentation | [API Docs](https://safej-ai.onrender.com/docs) |
| UI/UX Design | Figma prototype | [View Design](https://www.figma.com/design/suEKuMzM8RFUqY1oBYOuoy/SafeJ) |

> **Note:** Services are hosted on Render's free tier and may spin down after inactivity. The first request can take up to a minute while the services wake up.

---

## ✨ Key Features

### 1. Commercial Property Catalog

A centralized catalog containing **2,775 real commercial property listings** collected from house.kg and lalafo.kg.

Users can filter properties by:
- District and location
- Rental price and budget
- Property area
- Business type
- Available facilities, including ventilation, parking, and separate entrances.

### 2. AI-Powered Property Matching

An intelligent assistant that understands natural-language requests.

For example:

> "Find a space for a coffee shop under 60,000 KGS with ventilation."

The AI service analyzes the requirements and returns suitable properties with:
- Match percentages
- Reasons why each property is suitable
- Potential disadvantages and warnings
- Location and property compatibility scores.

### 3. Location Potential Analysis

The platform evaluates the potential of a location for different business categories.

The model considers:
- Residential buildings
- Offices
- Schools
- Public transport stops
- Existing competitors
- Surrounding infrastructure.

It identifies areas where potential demand exists and competition is lower than expected.

Supported business categories:
- Cafés
- Restaurants
- Pharmacies
- Barbershops
- Grocery stores
- Clinics.

### 4. Property Listing Submission

Property owners can submit commercial spaces through a dedicated form.

### 5. Privacy and Security

- No collection of property owners' personal data.
- Phone numbers and email addresses are masked in listing texts.
- Security testing covered 26 scenarios.
- No unresolved critical vulnerabilities were identified in the security review.

---

## 🏗️ System Architecture

SafeJ uses a three-part architecture connecting the React frontend, Java backend, PostgreSQL database, and Python AI service.

```mermaid
flowchart TD
    A["User / Browser"] --> B["Frontend - React + Vite"]
    B -->|"REST API /api"| C["Backend - Java 21 + Spring Boot"]
    C --> D[("PostgreSQL")]
    C -->|"POST /match"| E["AI Service - Python + FastAPI"]
    E --> F["Machine Learning Models"]
    G["house.kg"] --> H["Data Pipeline"]
    I["lalafo.kg"] --> H
    J["OpenStreetMap"] --> H
    H --> F
```

### Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React 18, Vite 8, React Router 7 |
| Backend | Java 21, Spring Boot 4, Spring Data JPA |
| Database | PostgreSQL |
| AI / Machine Learning | Python, pandas, LightGBM, scikit-learn |
| Geospatial Analysis | H3 |
| AI API | FastAPI |
| API Documentation | Springdoc OpenAPI, Swagger |
| Deployment | Render |
| Security | gitleaks, pip-audit, npm audit |

---

## 🤖 How AI Matching Works

The recommendation system consists of three main stages.

### 1. Data Collection and Processing

Property listings are collected from:
- house.kg
- lalafo.kg

The data pipeline processes listings by:
- Removing duplicates.
- Detecting and correcting price-related inconsistencies.
- Filtering irrelevant property types.
- Processing approximate geographical coordinates.
- Extracting property facilities from listing descriptions.

Additional geographical information is collected from OpenStreetMap.

### 2. Location Potential Prediction

Bishkek is divided into hexagonal geographical cells using the H3 indexing system, with a resolution of approximately 300 meters.

A LightGBM model predicts the expected number of businesses of a particular category in each cell.

The difference between expected and actual business counts helps identify potential market opportunities.

The model was evaluated on districts excluded from its training data and outperformed a simple residential-density-based baseline across all six business categories.

### 3. Property Recommendation

The recommendation engine first applies strict filters:
- Property type
- Maximum budget
- Minimum area
- Required facilities

Suitable properties are then evaluated using several factors:

- Location potential
- Available facilities
- Budget compatibility
- Property size
- Price compared with the local market
- Property type compatibility

Each recommendation includes an explanation of its strengths and possible disadvantages.

For more technical information, see [`ai/README.md`](ai/README.md).

---

## 🎨 UI/UX Design

The visual concept and interface were designed in Figma before implementation.

**Research and Information Architecture**
- Analysis of entrepreneurs' and property owners' needs.
- Identification of key user scenarios.
- Information architecture and navigation planning.

**Visual Identity**
- Dark blue primary color.
- Lime-green accent color.
- Light backgrounds.
- Inter typography.
- Consistent buttons, input fields, cards, and verification badges.

**Designed Screens**
- Homepage
- Property catalog and filters
- Property details
- Location analytics
- AI assistant
- Registration and login
- Owner verification
- Property submission

**Future Design Concepts**

Interactive district maps and 3D property visualization with furniture placement have been designed as future concepts but are not yet implemented.

[🎨 Explore the SafeJ Figma Design](https://www.figma.com/design/suEKuMzM8RFUqY1oBYOuoy/SafeJ)

---

## 🔌 API Endpoints

### Backend API

Base URL: `https://rentspace-backend-3wvl.onrender.com`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/properties` | Retrieve all property listings |
| GET | `/api/properties/search?district=&maxPrice=&minArea=` | Search properties using filters |
| GET | `/api/properties/{id}` | Retrieve a property by ID |
| POST | `/api/properties` | Submit a new property |
| POST | `/api/ai/match` | Get AI-powered property recommendations |

**API Documentation:** [Swagger UI](https://rentspace-backend-3wvl.onrender.com/swagger-ui/index.html)

**AI Service Documentation:** [FastAPI Docs](https://safej-ai.onrender.com/docs)

AI API contract: `docs/api-contract-ai.md`

---

## 🚀 Running Locally

### Prerequisites

Make sure you have installed:

- Python 3.11+
- Java 21
- Node.js 20+
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd SafeJ
```

### 2. Start the AI Service

```bash
cd ai

pip install -r requirements.txt

uvicorn main:app --port 8000
```

The AI service will be available at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

Preprocessed datasets are already available in `ai/data/processed`. Rebuilding the data pipeline is not required.

### 3. Configure PostgreSQL

Create the database:

```bash
createdb -U postgres rentspace
```

### 4. Start the Backend

Open another terminal:

```bash
cd backend
```

Set the database password.

**Windows PowerShell:**

```powershell
$env:DB_PASSWORD="your_password"
```

**macOS / Linux:**

```bash
export DB_PASSWORD="your_password"
```

Run Spring Boot:

```bash
./mvnw spring-boot:run
```

On Windows, use:

```powershell
.\mvnw.cmd spring-boot:run
```

The backend will run at:

`http://localhost:8080`

Hibernate automatically creates the `properties` table on the first startup.

Import the processed property listings from the project root:

```bash
psql -U postgres -d rentspace -f docs/import_properties.sql
```

### 5. Start the Frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

The frontend will be available at:

`http://localhost:5173`

During local development, requests to `/api` are forwarded to the backend running on port 8080.

---

## ⚙️ Environment Variables

### Backend

| Variable | Default Value | Description |
|---|---|---|
| `DB_URL` | `jdbc:postgresql://localhost:5432/rentspace` | PostgreSQL connection URL |
| `DB_USERNAME` | `postgres` | Database username |
| `DB_PASSWORD` | Required | Database password |
| `AI_SERVICE_URL` | `http://localhost:8000` | AI service address |
| `PORT` | `8080` | Backend server port |

### Frontend

| Variable | Description |
|---|---|
| `VITE_API_URL` | Backend API base URL for deployment |

---

## 📁 Project Structure

```text
SafeJ/
│
├── frontend/                   # React web application
│
├── backend/                    # Java Spring Boot backend
│   └── src/
│       └── main/
│           ├── java/            # Backend source code
│           └── resources/       # Application configuration
│
├── ai/                         # AI and data processing
│   ├── data/
│   │   └── processed/           # Processed datasets
│   ├── main.py                  # FastAPI application
│   └── README.md                # AI documentation
│
├── docs/                       # Project documentation
│   ├── api-contract-ai.md       # AI API contract
│   ├── import_properties.sql    # Database import script
│   └── security-report.md       # Security assessment
│
└── Dockerfile                   # Backend deployment configuration
```

---

## ⚠️ Current Limitations

The current version has several limitations:

- Property facilities are identified only when explicitly mentioned in listing descriptions.
- Some property coordinates are approximate and derived from address references.
- Listing prices may contain inconsistencies. Fair-price estimates have an approximate error margin of ±25%.
- Registration and login screens are designed but authentication is not yet connected.
- Owner verification is planned but not yet implemented.

## 🔮 Future Development

Planned improvements include:

- User accounts and owner verification through property documents and phone confirmation.
- Secure password storage using BCrypt.
- Authentication and authorization using Spring Security.
- Request rate limiting and moderation of new property listings.
- Regular property data updates.
- Periodic machine learning model retraining.
- Interactive geographical maps.
- 3D visualization of commercial spaces.

---

## 👥 Team

| Team Member | Role |
|---|---|
| Albina Akmatkazieva | Team Lead & Backend Developer |
| Sezim Nurdinova | AI / Data & Frontend |
| Zhumagul Mamasidikova | AI / Data & Model Analysis |
| Asema Kachkanakova | Cybersecurity & Testing |
| Ainazik Syydygalieva | UI/UX Designer |

---

## 💡 Our Mission

We believe that choosing a commercial space should be more than finding an affordable property.

**SafeJ aims to help entrepreneurs make smarter location decisions by combining real estate data, geographical intelligence, and artificial intelligence.**

Built with ambition in Bishkek, Kyrgyzstan 🇰🇬

