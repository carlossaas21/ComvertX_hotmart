FROM python:3.12-slim
WORKDIR /app
COPY app.py test_receiver.py ./
RUN python test_receiver.py
CMD ["python","app.py"]
