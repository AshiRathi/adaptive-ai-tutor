FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir . -r requirements-api.txt -r requirements-dashboard.txt && useradd -m tutor && mkdir /data && chown tutor /data
USER tutor
ENV TUTOR_DB=/data/tutor.db
CMD ["uvicorn","tutor.server:app","--host","0.0.0.0","--port","8000"]
