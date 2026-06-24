FROM python:3.11-slim

# Install security tools
RUN apt-get update && apt-get install -y \
    nmap \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /app/
WORKDIR /app
RUN pip install -r requirements.txt

# Copy application
COPY . /app/

# Create non-root user for safety
RUN useradd -m -u 1000 redteam && chown -R redteam:redteam /app
USER redteam

# Expose ports for MCP servers
EXPOSE 8001 8002 8003 8004

# Run the orchestrator
CMD ["python", "agent_orchestrator.py"]
