# Theatre Online

REST API application for managing theatre performances and online ticket reservations.

## Technologies

- Python
- Django
- Django REST Framework
- SQLite3
- Docker
- Docker Compose

## Project setup (local)

### 1. Clone the repository

```bash
git clone https://github.com/NazarShevtsov/theatre-online.git
cd theatre-online
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Create superuser

```bash
python manage.py createsuperuser
```

### 6. Run development server

```bash
python manage.py runserver
```

Application will be available at:

`http://127.0.0.1:8000/`

## Docker setup

### 1. Build Docker image

```bash
docker compose build
```

### 2. Start the application

```bash
docker compose up
```

Docker Compose automatically applies database migrations and starts the Django development server.

Application will be available at:

`http://127.0.0.1:8000/`

### Useful Docker commands

Stop containers:

```bash
docker compose down
```

Run Django management commands:

```bash
docker compose exec app python manage.py createsuperuser
```

## Database

The application uses SQLite3 as its database.

The database file is stored in the project root directory:

```text
db.sqlite3
```