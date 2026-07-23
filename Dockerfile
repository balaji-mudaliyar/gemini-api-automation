FROM python:latest

RUN mkdir /app
WORKDIR /app
ADD . /app/

RUN pip install --upgrade --trusted-host pypi.org --trusted-host files.pythonhosted.org pip
RUN pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org /app/

ENTRYPOINT ["/app/scripts/test.sh"]
