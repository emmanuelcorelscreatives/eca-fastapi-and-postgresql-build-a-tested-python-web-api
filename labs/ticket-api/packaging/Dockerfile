# Stage-7 package-only exemplar. Context is labs/ticket-api, NOT this folder.
FROM python:3.12-slim-bookworm AS build
WORKDIR /build
COPY requirements.txt ./
RUN python -m venv /opt/venv && /opt/venv/bin/python -m pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PATH="/opt/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
RUN groupadd --system ticket && useradd --system --gid ticket --no-create-home ticket
COPY --from=build /opt/venv /opt/venv
COPY app/*.py ./app/
COPY alembic/env.py ./alembic/env.py
COPY alembic/versions/0001_initial.py ./alembic/versions/0001_initial.py
COPY alembic.ini ./
USER ticket:ticket
# Safe default: an import probe, not an API, migration, worker or token issuer.
CMD ["python", "-c", "from app.main import create_app; from app.local import app; print('Ticket API package imports OK')"]
