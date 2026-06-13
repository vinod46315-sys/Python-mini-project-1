# Python Mini Project 1: ERP System

A comprehensive, full-stack **Enterprise Resource Planning (ERP) system** built with Python and Flask. This mini project demonstrates advanced web development concepts including user authentication, database design, role-based access control, and RESTful API development.

## 📋 Project Overview

This project implements a complete ERP solution featuring multiple integrated modules for managing various aspects of an enterprise:

- **HR Management** - Employee records, departments, attendance, and leave management
- **Inventory Control** - Product catalog, warehouse operations, and stock tracking
- **Sales Management** - Customer CRM, sales orders, invoicing, and payments
- **Purchase Management** - Supplier management and purchase order workflows
- **Financial Accounting** - Chart of accounts, double-entry bookkeeping, and expense tracking
- **Dashboard & Analytics** - Real-time KPIs and departmental analytics
- **Role-Based Access Control** - Multiple user roles with granular permissions
- **RESTful API** - Complete CRUD operations with JWT authentication

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend Framework** | Flask 3.1.1 |
| **Language** | Python 3.12 |
| **ORM** | SQLAlchemy 2.x |
| **Database** | SQLite (development) / PostgreSQL (production) |
| **Authentication** | Flask-Login + Flask-JWT-Extended |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **API Security** | CORS, JWT Tokens |
| **Deployment** | Docker, Gunicorn |

## 📁 Project Structure

```
Python-mini-project-1/
└── erp-system/
    ├── app.py                 # Flask application factory
    ├── config.py              # Configuration for dev/prod environments
    ├── models.py              # SQLAlchemy database models
    ├── wsgi.py                # WSGI entry point for production
    ├── seed_data.py           # Database initialization with sample data
    ├── requirements.txt       # Python dependencies
    ├── Dockerfile             # Docker containerization
    ├── docker-compose.yml     # Multi-container orchestration
    ├── Procfile               # Heroku/Platform-as-a-Service deployment
    ├── routes/                # Blueprint modules
    │   ├── auth.py            # Authentication routes
    │   ├── views.py           # Frontend view routes
    │   └── api.py             # REST API endpoints
    ├── static/                # CSS, JavaScript, and assets
    ├── templates/             # Jinja2 HTML templates
    ├── instance/              # Instance-specific data (SQLite DB)
    └── venv/                  # Python virtual environment

```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment support

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/vinod46315-sys/Python-mini-project-1.git
   cd Python-mini-project-1/erp-system
   ```

2. **Create and activate virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   # Seed with sample data
   flask seed --clear
   
   # Or create an admin user manually
   flask create-admin <username> <email> <password>
   ```

5. **Run the application**
   ```bash
   flask run --host=0.0.0.0 --port=5000
   ```

   The application will be available at: `http://localhost:5000`

## 🔐 Default Credentials

For testing purposes, the seeded database includes default accounts:

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Manager | manager | manager123 |
| Employee | employee | employee123 |
| Viewer | viewer | viewer123 |

**⚠️ Change these credentials in production!**

## 📡 API Documentation

### Base URL
```
http://localhost:5000/api/v1
```

### Authentication
Obtain a JWT token:
```bash
POST /api/v1/auth/token
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

### Key Endpoints
- `GET /api/v1/dashboard/stats` - Retrieve dashboard KPIs
- `GET /api/v1/employees` - List all employees
- `GET /api/v1/products` - List all products
- `POST /api/v1/sales-orders` - Create a new sales order
- `GET /api/v1/purchase-orders` - List purchase orders
- `GET /api/v1/accounts` - Retrieve chart of accounts

For detailed API documentation, refer to the API specification in the project.

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)
```bash
cd erp-system
docker-compose up -d --build
```

The application will be available at: `http://localhost:5000`

### Manual Docker Build
```bash
docker build -t erp-system .
docker run -p 5000:5000 erp-system
```

## ☁️ Cloud Deployment

### Heroku
```bash
heroku login
heroku create your-app-name
git push heroku main
```

### Render or Railway
- Connect your GitHub repository
- Select the `erp-system` directory as root
- Configure environment variables
- Deploy!

## 📊 Key Features

### 1. **Multi-Module Integration**
   - Seamlessly integrated HR, Inventory, Sales, Purchase, and Accounting modules
   - Unified database schema with proper relationships

### 2. **Role-Based Access Control (RBAC)**
   - Admin: Full system access
   - Manager: Departmental oversight
   - Employee: Limited operational access
   - Viewer: Read-only access

### 3. **Security**
   - Password hashing with Werkzeug
   - JWT token-based API authentication
   - CORS protection
   - SQL injection prevention via ORM

### 4. **Responsive UI**
   - Dark-themed, modern interface
   - Mobile-friendly design
   - Real-time dashboard updates

### 5. **Data Integrity**
   - Double-entry accounting system
   - Automatic stock adjustments
   - Audit trail for all transactions

## 🔧 Configuration

Environment variables can be set in a `.env` file:

```env
FLASK_ENV=development
FLASK_APP=app.py
DATABASE_URL=sqlite:///instance/erp.db
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key
```

## 📝 Database Models

The system uses SQLAlchemy ORM with the following main entities:

- **User** - System users with roles
- **Employee** - HR employee records
- **Department** - Organizational departments
- **Product** - Inventory items
- **Customer** - Sales customers
- **Supplier** - Purchase suppliers
- **SalesOrder** - Sales transactions
- **PurchaseOrder** - Purchase transactions
- **Account** - Financial accounts
- **Transaction** - Accounting entries

Refer to `erp-system/models.py` for detailed schema definitions.

## 🧪 Testing

To run tests (if included):
```bash
pytest
```

## 📚 Language Composition

- **Python**: 45% - Backend logic and models
- **HTML**: 30.6% - Frontend templates
- **JavaScript**: 7.7% - Interactive UI
- **CSS**: 7.1% - Styling
- **PowerShell/Shell**: 7.9% - Deployment scripts

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file in the `erp-system/` directory for details.

## 🙏 Acknowledgments

- Built as a mini project demonstrating professional Python web development practices
- Inspired by real-world ERP systems
- Uses industry-standard frameworks and best practices

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/macOS
lsof -i :5000
kill -9 <PID>
```

### Database Errors
```bash
# Reset the database
flask seed --clear
```

### Import Errors
Ensure you've activated the virtual environment and installed all requirements:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## 📞 Support

For issues, questions, or suggestions, please open an issue on GitHub or contact the project maintainer.

---

**Happy coding! 🚀**
