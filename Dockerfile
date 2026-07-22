FROM python:3.10
# Install everything as root
ENV HOME=/home/dummyuser

RUN apt-get update && \
    DEBIAN_FRONTEND="noninteractive" apt-get install --yes \
    ffmpeg


# Create a dedicated user for running the application
RUN adduser --disabled-password  --gecos '' dummyuser

COPY requirements.txt /tmp/pip-tmp/
RUN pip3 --disable-pip-version-check --no-cache-dir install -r /tmp/pip-tmp/requirements.txt \
   && rm -rf /tmp/pip-tmp
RUN pip install --upgrade pip
RUN pip install pymysql
RUN pip install -U openai-whisper

USER dummyuser

# Set the base directory that will be used from now on
WORKDIR ${HOME}

COPY ./app ./app/

# CMD ["python3","-m","uvicorn","app.main:app"]
CMD ["python3", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]


