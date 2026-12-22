FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
RUN addgroup --system fundflow && adduser --system --ingroup fundflow fundflow
COPY pyproject.toml README.md ./
COPY fundflow ./fundflow
RUN pip install --no-cache-dir . 'flaml[automl]>=2.3,<3' 'shap>=0.46,<1' 'lime>=0.2.0.1'
COPY web ./web
COPY data/reference ./data/reference
COPY data/processed ./data/processed
COPY models/experiments ./models/experiments
COPY models/automl ./models/automl
COPY reports/quality_gate.json ./reports/quality_gate.json
RUN chown -R fundflow:fundflow /app
USER fundflow
EXPOSE 8000
CMD ["uvicorn","fundflow.api.main:app","--host","0.0.0.0","--port","8000"]
