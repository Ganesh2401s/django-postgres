# Django-Postgres Student Management Application

A Django web application for managing student records with PostgreSQL database integration.

## Features

- Student management with CRUD operations
- REST API endpoint for student data
- Admin interface for data management
- Responsive UI with Tailwind CSS
- PostgreSQL database backend

## Prerequisites

- Python 3.8+
- PostgreSQL database
- Virtual environment (recommended)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd my_project
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv my_venv
   my_venv\Scripts\activate  # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the project root with your PostgreSQL credentials:
   ```
   PGDATABASE=your_database_name
   PGUSER=your_username
   PGPASSWORD=your_password
   PGHOST=your_host
   PGPORT=5432
   ```

5. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. Create a superuser (optional, for admin access):
   ```bash
   python manage.py createsuperuser
   ```

## Usage

1. Start the development server:
   ```bash
   python manage.py runserver
   ```

2. Open your browser and navigate to `http://127.0.0.1:8000`

3. Access the admin interface at `http://127.0.0.1:8000/admin` (requires superuser)

## API Endpoints

- `GET /api/student` - Retrieve all students as JSON

## Project Structure

```
my_project/
├── my_project/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   └── web_app/         # Main application
│       ├── models.py    # Student model
│       ├── views.py     # View functions
│       ├── templates/   # HTML templates
│       └── admin.py
├── manage.py
└── requirements.txt
```

## Dependencies

- Django 6.0.4
- psycopg 3.3.3 (PostgreSQL adapter)
- python-dotenv 1.2.2 (Environment variables)
- asgiref 3.11.1
- sqlparse 0.5.5
- tzdata 2026.1

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.</content>
<parameter name="filePath">c:\Users\rohan\Desktop\Ganesh\DjangoPostgres\my_venv\my_project\README.md