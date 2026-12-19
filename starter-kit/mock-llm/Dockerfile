FROM python:3.12-slim
WORKDIR /app
COPY server.py .
ENV HOST=0.0.0.0 PORT=8090
EXPOSE 8090
CMD ["python", "server.py"]
