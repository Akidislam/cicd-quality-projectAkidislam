# NOTE: A pinned version tag is used deliberately (not "latest").
# This satisfies the OPA policy in policy/docker_tag.rego (Part 5)
# and also makes builds reproducible.
FROM python:3.12.3-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Run as a non-root user (security best practice)
RUN useradd --create-home appuser
USER appuser

ENV PORT=5000
EXPOSE 5000

# Secrets (API_KEY, DB_PASSWORD) are NOT baked into the image.
# They must be supplied at runtime via `docker run -e API_KEY=... -e DB_PASSWORD=...`
# or via the CI/CD secret store.

CMD ["python", "app/app.py"]
