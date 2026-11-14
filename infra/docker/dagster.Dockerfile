FROM python:3.12-slim

LABEL maintainer="GCC Control Tower Team"
LABEL description="Dagster orchestration service for GCC Control Tower data pipelines"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DAGSTER_HOME=/dagster_home

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Dagster and pipeline dependencies
RUN pip install --upgrade pip

# Core Dagster packages
RUN pip install --no-cache-dir \
    dagster==1.7.* \
    dagster-webserver==1.7.* \
    dagster-postgres==0.23.* \
    dagster-aws==0.23.* \
    dagster-dbt==0.23.* \
    dagster-slack==0.23.*

# Data pipeline dependencies
RUN pip install --no-cache-dir \
    dbt-core==1.8.* \
    dbt-postgres==1.8.* \
    pandas==2.2.* \
    sqlalchemy==2.0.* \
    psycopg2-binary==2.9.* \
    httpx==0.27.* \
    pydantic==2.7.* \
    python-dotenv==1.0.*

# Copy data pipeline source
COPY data/ /app/data/

# Create Dagster home directory
RUN mkdir -p $DAGSTER_HOME

# Non-root user
RUN addgroup --system dagstergroup && adduser --system --ingroup dagstergroup dagsteruser
RUN chown -R dagsteruser:dagstergroup /app $DAGSTER_HOME
USER dagsteruser

EXPOSE 3000

WORKDIR /app/data/dagster
CMD ["dagster", "dev", "-h", "0.0.0.0", "-p", "3000", "-m", "gcc_pipeline"]
