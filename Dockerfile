FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN pip install uv && \
    uv sync --no-dev

COPY . .

RUN .venv/bin/python manage.py migrate

EXPOSE 8000

CMD [".venv/bin/python", "manage.py", "runserver", "0.0.0.0:8000"]
