FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY simulator.py .
COPY tests/ ./tests/
RUN python -m unittest discover -s tests -v
USER 10001:10001
EXPOSE 1338 2122
CMD ["python", "simulator.py", "--visualizer", "--demo", "--host", "0.0.0.0", "--http-port", "1338", "--ws-port", "2122"]
