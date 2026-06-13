# 📊 ERP System - Enterprise Resource Planning

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-green?logo=flask)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

A comprehensive, full-stack Enterprise Resource Planning (ERP) system built with Flask. Features include HR management, inventory control, sales & purchase order processing, financial accounting, and real-time analytics dashboard.

**Developed at IIT Delhi — Department of Computer Science & Engineering**

## Table of Contents
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Installation & Setup](#installation--setup)
- [Default Credentials](#default-credentials)
- [API Documentation](#api-documentation)
- [Deployment Instructions](#deployment-instructions)
- [Project Structure](#project-structure)

## Features
- 👥 **HR Management**: Employee records, department hierarchy, attendance tracking, leave management
- 📦 **Inventory Control**: Product catalog, category management, warehouse operations, stock movements with auto-adjustment
- 💰 **Sales Management**: Customer CRM, sales order processing, invoice generation, payment tracking
- 🛒 **Purchase Management**: Supplier management, purchase order workflow, goods receipt with stock auto-update
- 📊 **Financial Accounting**: Chart of accounts, double-entry transactions, expense tracking & approvals
- 📈 **Dashboard & Analytics**: Real-time KPIs, department-wise analytics, expense breakdowns
- 🔐 **Role-Based Access Control**: Admin, Manager, Employee, Viewer roles
- 🔍 **Global Search**: Search across all modules
- 📝 **Audit Trail**: Complete activity logging
- 🌐 **RESTful API**: Full CRUD API with JWT authentication
- 📱 **Responsive Design**: Mobile-friendly dark-themed UI
- 🐳 **Docker Ready**: One-command deployment

## Architecture

```mermaid
graph TB
    subgraph "Frontend"
        A[Browser] --> B[Jinja2 Templates]
        A --> C[JavaScript SPA Logic]
    end
    subgraph "Backend"
        B --> D[Flask Routes / Views]
        C --> E[REST API /api/v1]
        D --> F[SQLAlchemy ORM]
        E --> F
    end
    subgraph "Database"
        F --> G[(SQLite / PostgreSQL)]
    end
    subgraph "Auth"
        D --> H[Flask-Login Sessions]
        E --> I[JWT Tokens]
    end
```

## Tech Stack
| Layer | Technology |
|-------|------------|
| Language | Python 3.12 |
| Framework | Flask 3.x |
| ORM | SQLAlchemy 2.x |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Auth | Flask-Login + Flask-JWT-Extended |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Deployment | Docker, Gunicorn |
| Hosting | Heroku / Render / Railway / VPS |

## Installation & Setup
```bash
# 1. Clone the repository
git clone https://github.com/iitd-cse/erp-system.git
cd erp-system

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# 5. Seed the database
flask seed --clear

# 6. Run the application
flask run --host=0.0.0.0 --port=5000

# Open browser: http://localhost:5000
```

## Default Credentials
| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Manager | manager | manager123 |
| Employee | employee | employee123 |
| Viewer | viewer | viewer123 |

## API Documentation
Base URL: `/api/v1`
Authentication: Bearer Token via POST `/api/v1/auth/token`

Endpoints:
- `GET /api/v1/dashboard/stats`: Dashboard KPIs
- `GET /api/v1/employees`: List employees
- `GET /api/v1/products`: List products
- `POST /api/v1/sales-orders`: Create sales order

## Deployment Instructions
Use the included `docker-compose.yml` for quick deployment:
```bash
docker-compose up -d --build
```
Alternatively, deploy on Heroku or Render using the included `Procfile` and `requirements.txt`.

## Project Structure
```
erp-system/
├── app.py              # Application factory
├── config.py           # Configuration classes
├── models.py           # Database models
├── wsgi.py             # WSGI entry point
├── requirements.txt    # Python dependencies
├── seed_data.py        # Database seed script
├── routes/             # Blueprints for routing
├── static/             # CSS, JS, and image assets
├── templates/          # Jinja2 HTML templates
└── instance/           # SQLite database directory
```

## License
MIT License.

## Acknowledgments
- IIT Delhi, Department of Computer Science & Engineering
- Flask and Python community
