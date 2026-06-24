#!/bin/bash
# Startup script for Red Team App

echo "🛡️ Starting AI Red Team Application"
echo "===================================="
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

echo "✅ Docker found"
echo ""

# Build and start services
echo "🔨 Building Docker images..."
docker-compose down 2>/dev/null
docker-compose build

if [ $? -ne 0 ]; then
    echo "❌ Build failed"
    exit 1
fi

echo ""
echo "🚀 Starting services..."
docker-compose up -d

if [ $? -ne 0 ]; then
    echo "❌ Services failed to start"
    exit 1
fi

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 3

# Check service health
echo ""
echo "✅ Services started!"
echo ""
echo "📊 Available services:"
echo "  - Nmap MCP: http://localhost:8001/docs"
echo "  - SQLMap MCP: http://localhost:8002/docs"
echo "  - Orchestrator: Running in background"
echo ""
echo "📋 View logs: docker-compose logs -f"
echo "🔍 View audit logs: tail -f logs/audit.log"
echo ""
echo "🧪 Run a test engagement:"
echo "  docker-compose exec orchestrator python agent_orchestrator.py"
echo ""
