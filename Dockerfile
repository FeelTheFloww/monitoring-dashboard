FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r /app/requirements.txt

COPY app.py data.py polling.py server_client.py servers_registry.py /app/
COPY assets /app/assets

EXPOSE 8050

ENTRYPOINT ["python", "app.py"]
