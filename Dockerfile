FROM python:3.13-slim
WORKDIR /srv
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
RUN useradd --system --no-create-home --shell /usr/sbin/nologin driftwood
ENV PYTHONDONTWRITEBYTECODE=1 PORT=8000
USER driftwood
EXPOSE 8000
# One worker: the session key is random per process unless SECRET_KEY is set.
CMD ["sh", "-c", "exec gunicorn -b 0.0.0.0:$PORT -w 1 --threads 16 --worker-tmp-dir /dev/shm app:app"]
