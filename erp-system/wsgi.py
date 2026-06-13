"""WSGI entry point for ERP System.

Used by production WSGI servers like Gunicorn.
Usage: gunicorn wsgi:app
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run()
