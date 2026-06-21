FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PROTOCOL_LIBRARY_HOST=0.0.0.0
ENV PROTOCOL_LIBRARY_PORT=8090

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY data ./data
COPY schema.sql init_db.py import_protocols_csv.py export_protocols_csv.py ./

EXPOSE 8090

CMD ["sh", "-c", "uvicorn app.main:app --host ${PROTOCOL_LIBRARY_HOST} --port ${PROTOCOL_LIBRARY_PORT}"]
