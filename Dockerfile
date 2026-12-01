FROM my-local-ai-system-base:1.0

WORKDIR /workspace

COPY requirements.txt .

RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

COPY ./app ./app
COPY ./alembic.ini /workspace/alembic.ini
COPY ./alembic /workspace/alembic

EXPOSE 8000

CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
