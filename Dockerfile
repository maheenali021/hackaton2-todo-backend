FROM python:3.11-slim

WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY huggingface_requirements.txt .
RUN pip install --no-cache-dir -r huggingface_requirements.txt

# Copy the rest of the application
COPY . .

# Expose the port (Hugging Face will set PORT environment variable)
EXPOSE 7860

# Run the application
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-7860}"]