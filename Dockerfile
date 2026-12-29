FROM python:3.13.9-slim
WORKDIR /app
ENV	PYTHONPATH=/app/src:/app
COPY requirements-docker.txt ./
RUN python -m pip install --no-cache-dir -r requirements-docker.txt

COPY src/ ./src/
COPY dashboard/ ./dashboard/
COPY sql/ ./sql/
COPY .streamlit/ ./.streamlit/
COPY logo.png ./
COPY docs/REPORT/demo_orders.csv ./docs/REPORT/

USER 10001:10001
ENV HOME=/tmp
EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "dashboard/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", "--browser.gatherUsageStats=false"]
