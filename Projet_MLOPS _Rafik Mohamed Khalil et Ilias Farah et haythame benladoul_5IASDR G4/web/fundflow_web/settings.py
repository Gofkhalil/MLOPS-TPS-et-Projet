from pathlib import Path
import os
BASE_DIR=Path(__file__).resolve().parents[1]
SECRET_KEY=os.getenv("DJANGO_SECRET_KEY","local-dev-change-me")
DEBUG=os.getenv("DJANGO_DEBUG","1")=="1"
ALLOWED_HOSTS=os.getenv("DJANGO_ALLOWED_HOSTS","127.0.0.1,localhost").split(",")
ROOT_URLCONF="fundflow_web.urls"
INSTALLED_APPS=["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","dashboard"]
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION="fundflow_web.wsgi.application"
if os.getenv("DATABASE_URL"):
    DATABASES={"default":{"ENGINE":"django.db.backends.postgresql","NAME":os.getenv("POSTGRES_DB","fundflow"),"USER":os.getenv("POSTGRES_USER","fundflow"),"PASSWORD":os.getenv("POSTGRES_PASSWORD",""),"HOST":os.getenv("POSTGRES_HOST","postgres"),"PORT":os.getenv("POSTGRES_PORT","5432")}}
else:
    DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"web.sqlite3"}}
STATIC_URL="static/";STATICFILES_DIRS=[BASE_DIR/"static"];STATIC_ROOT=BASE_DIR/"staticfiles"
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
API_BASE_URL=os.getenv("FUNDFLOW_API_URL","http://127.0.0.1:8000")
LAB_API_BASE_URL=os.getenv("FUNDFLOW_LAB_API_URL",API_BASE_URL)
FUNDFLOW_API_KEY=os.getenv("FUNDFLOW_API_KEY","")
MLFLOW_URL=os.getenv("MLFLOW_URL","http://127.0.0.1:5001")
PREFECT_URL=os.getenv("PREFECT_URL","http://127.0.0.1:4200")
LOGIN_REDIRECT_URL="/dashboard/"
LOGOUT_REDIRECT_URL="/"
