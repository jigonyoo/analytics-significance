FROM python:3.11-slim

WORKDIR /app

# No third-party dependencies -- stdlib only -- so there is nothing to
# `pip install`. requirements.txt is copied anyway so the build fails loudly
# if that ever stops being true.
COPY requirements.txt .

COPY . .

CMD ["python3", "run_demo.py"]
