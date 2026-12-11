FROM python:3.10-alpine

ENV PIP_DEFAULT_TIMEOUT=300

WORKDIR /code

COPY ./requirements-docker.txt /code/requirements.txt

RUN pip install --no-cache-dir --retries 10 -r /code/requirements.txt

COPY ./main.py ./test_main.py /code/

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
