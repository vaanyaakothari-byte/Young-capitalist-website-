import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yc_platform.settings')

application = get_wsgi_application()

# Serverless Auto-Migration Hook
if os.environ.get('DATABASE_URL'):
    try:
        from django.core.management import call_command
        print("Running database migrations automatically...")
        call_command('migrate', interactive=False)
        print("Database migrations completed successfully.")
    except Exception as e:
        print(f"Auto-migration failed: {e}")

# Vercel needs 'app' to bind to the WSGI application
app = application
