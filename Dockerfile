FROM python:3.10-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    gdal-bin \
    && rm -rf /var/lib/apt/lists/*

ENV CPLUS_INCLUDE_PATH=/usr/include/gdal
ENV C_INCLUDE_PATH=/usr/include/gdal

# Install the Python bindings via pip (optional, if you need to use GDAL in Python)
# RUN pip install GDAL

# Create the app directory
RUN mkdir /app
 
# Set the working directory inside the container
WORKDIR /app
 
# Set environment variables 
# Prevents Python from writing pyc files to disk
ENV PYTHONDONTWRITEBYTECODE=1
#Prevents Python from buffering stdout and stderr
ENV PYTHONUNBUFFERED=1 
# so docker doesn't create .venv
ENV UV_PROJECT_ENVIRONMENT=system

# install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
 
# Copy the Django project to the container
COPY . /app/

# Disable development dependencies
ENV UV_NO_DEV=1

RUN uv sync --locked
# collect static files
RUN uv run manage.py collectstatic --noinput
 
# Expose the Django port
EXPOSE 8000

# Run Django’s development server
# CMD ["uv", "run", "manage.py", "runserver", "0.0.0.0:8000"]

RUN uv run manage.py migrate --noinput

# production settings
CMD ["uv", "run", "gunicorn", "bookjourney.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]