FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY rollbacklab ./rollbacklab
RUN pip install --no-cache-dir -e ".[dev]"
COPY . .
CMD ["rollbacklab", "--help"]
