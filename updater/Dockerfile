FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app/updater

# Solo biblioteca estándar: no hay dependencias que instalar.
COPY updater/*.py ./
COPY perfiles/ /app/perfiles/

CMD ["python", "bucle.py"]
