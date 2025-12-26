FROM python:3.11-slim

WORKDIR /sandbox

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sandbox.yaml .
COPY main.py .
COPY src/ ./src/

RUN useradd -m -s /bin/bash sandboxuser && \
    chown -R sandboxuser:sandboxuser /sandbox

USER sandboxuser

ENTRYPOINT ["python", "-u", "main.py"]