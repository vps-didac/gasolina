FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Solo biblioteca estándar: no hay dependencias que instalar.
COPY actualizar.py bucle.py ./

CMD ["python", "bucle.py"]
