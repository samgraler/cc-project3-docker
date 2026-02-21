# Lightweight base image
FROM python:3.12-alpine

# Create an unprivileged user
RUN adduser -D appuser

# Create required directory structure
RUN mkdir -p /app /home/data/output && chown -R appuser:appuser /app /home/data

WORKDIR /app

# Copy the script and input data into the image
COPY --chown=appuser:appuser scripts/process_text_files.py /app/process_text_files.py
COPY --chown=appuser:appuser data/IF.txt /home/data/IF.txt
COPY --chown=appuser:appuser data/AlwaysRememberUsThisWay.txt /home/data/AlwaysRememberUsThisWay.txt

USER appuser

# Run the script automatically; it writes /home/data/output/result.txt and prints it
ENTRYPOINT ["python", "/app/process_text_files.py"]
