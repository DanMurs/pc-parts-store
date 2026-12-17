FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home --uid 10001 appuser

COPY projects/src/ ./projects/src/
COPY modules/ ./modules/
COPY tests/manual/test-data/ ./tests/manual/test-data/

USER appuser

CMD ["python", "projects/src/nonexistent_entrypoint.py"]
