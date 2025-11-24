FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (needed for some Python packages) + curl for uv installer
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
        git \
        build-essential \
        g++ \
        gcc \
        python3-dev && \
    rm -rf /var/lib/apt/lists/*

# --- Install uv ----------------------------------------------------
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV PATH="/root/.local/bin:${PATH}"

# --- Dependency install (using uv) ---------------------------------
COPY requirements.txt .

# 1. Set the virtual environment path
ENV VIRTUAL_ENV=/app/.venv
# 2. Add the venv to PATH so 'streamlit' works directly if needed
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
# 3. Create the venv and install dependencies
RUN uv venv && \
    if [ -f "requirements.txt" ]; then uv pip install -r requirements.txt; fi

# Now copy the rest of your app
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Run via uv so it uses the project environment
CMD ["uv", "run", "streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.baseUrlPath=/polymarkets"]
