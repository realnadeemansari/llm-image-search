#!/bin/bash

###############################################################################
# Visual Search System - Production Deployment Script
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
IMAGES_DIR="images"
EMBEDDINGS_DIR="embeddings"
MIN_IMAGES=100
DOCKER_COMPOSE_FILE="docker-compose.yml"

###############################################################################
# Helper Functions
###############################################################################

print_header() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║       Visual Search System - Deployment Script              ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_step() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_info() {
    echo -e "${BLUE}[i]${NC} $1"
}

check_command() {
    if ! command -v $1 &> /dev/null; then
        print_error "$1 is not installed. Please install it first."
        exit 1
    fi
    print_step "$1 is installed"
}

###############################################################################
# Pre-flight Checks
###############################################################################

preflight_checks() {
    print_info "Running pre-flight checks..."
    
    # Check required commands
    check_command python3
    check_command docker
    check_command docker-compose
    
    # Check Python version
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    if (( $(echo "$PYTHON_VERSION < 3.10" | bc -l) )); then
        print_error "Python 3.10 or higher required (found $PYTHON_VERSION)"
        exit 1
    fi
    print_step "Python version OK ($PYTHON_VERSION)"
    
    # Check available disk space (at least 10GB)
    AVAILABLE_SPACE=$(df -BG . | tail -1 | awk '{print $4}' | sed 's/G//')
    if [ "$AVAILABLE_SPACE" -lt 10 ]; then
        print_warning "Low disk space: ${AVAILABLE_SPACE}GB (10GB+ recommended)"
    else
        print_step "Disk space OK (${AVAILABLE_SPACE}GB available)"
    fi
    
    # Check memory (at least 8GB)
    TOTAL_MEM=$(free -g | grep Mem | awk '{print $2}')
    if [ "$TOTAL_MEM" -lt 8 ]; then
        print_warning "Low memory: ${TOTAL_MEM}GB (8GB+ recommended)"
    else
        print_step "Memory OK (${TOTAL_MEM}GB available)"
    fi
}

###############################################################################
# Dataset Setup
###############################################################################

setup_dataset() {
    print_info "Setting up dataset..."
    
    # Check if photos_url.csv exists
    if [ ! -f "photos_url.csv" ]; then
        print_error "photos_url.csv not found!"
        print_info "Please ensure photos_url.csv is in the current directory"
        exit 1
    fi
    print_step "photos_url.csv found"
    
    # Check if images already downloaded
    if [ -d "$IMAGES_DIR" ]; then
        IMAGE_COUNT=$(ls -1 $IMAGES_DIR/*.jpg 2>/dev/null | wc -l)
        if [ "$IMAGE_COUNT" -ge "$MIN_IMAGES" ]; then
            print_step "$IMAGE_COUNT images already downloaded"
            read -p "Re-download images? (y/N): " REDOWNLOAD
            if [[ ! $REDOWNLOAD =~ ^[Yy]$ ]]; then
                return 0
            fi
        fi
    fi
    
    # Download images
    print_info "Downloading images..."
    print_warning "This may take 30-60 minutes for full dataset"
    
    read -p "Download full dataset (25K images) or sample (1K images)? [full/sample]: " DATASET_SIZE
    
    if [[ $DATASET_SIZE == "sample" ]]; then
        python3 -c "
import sys
sys.path.append('.')
from download_images import download_images
download_images(num_images=1000)
"
    else
        python3 download_images.py
    fi
    
    IMAGE_COUNT=$(ls -1 $IMAGES_DIR/*.jpg 2>/dev/null | wc -l)
    if [ "$IMAGE_COUNT" -ge "$MIN_IMAGES" ]; then
        print_step "Downloaded $IMAGE_COUNT images successfully"
    else
        print_error "Failed to download sufficient images"
        exit 1
    fi
}

###############################################################################
# Environment Setup
###############################################################################

setup_environment() {
    print_info "Setting up Python environment..."
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_step "Virtual environment created"
    else
        print_step "Virtual environment exists"
    fi
    
    # Activate and install dependencies
    source venv/bin/activate
    pip install --upgrade pip > /dev/null
    pip install -r requirements.txt
    
    print_step "Dependencies installed"
}

###############################################################################
# Generate Embeddings
###############################################################################

generate_embeddings() {
    print_info "Generating embeddings..."
    
    # Check if embeddings already exist
    if [ -f "$EMBEDDINGS_DIR/faiss_index.bin" ] && \
       [ -f "$EMBEDDINGS_DIR/image_embeddings.pkl" ] && \
       [ -f "$EMBEDDINGS_DIR/metadata.pkl" ]; then
        print_step "Embeddings already exist"
        read -p "Regenerate embeddings? (y/N): " REGENERATE
        if [[ ! $REGENERATE =~ ^[Yy]$ ]]; then
            return 0
        fi
    fi
    
    print_warning "This may take 30-60 minutes depending on dataset size and hardware"
    print_info "GPU acceleration will be used if available"
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Run preprocessing
    python3 preprocessing_and_embedding.py
    
    # Verify embeddings created
    if [ -f "$EMBEDDINGS_DIR/faiss_index.bin" ]; then
        print_step "Embeddings generated successfully"
    else
        print_error "Failed to generate embeddings"
        exit 1
    fi
}

###############################################################################
# Run Tests
###############################################################################

run_tests() {
    print_info "Running tests..."
    
    # Check if pytest installed
    if ! python3 -c "import pytest" 2>/dev/null; then
        print_warning "pytest not installed, skipping tests"
        return 0
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Run tests
    pytest tests/ -v --tb=short || print_warning "Some tests failed"
    
    print_step "Tests completed"
}

###############################################################################
# Docker Deployment
###############################################################################

deploy_docker() {
    print_info "Deploying with Docker..."
    
    # Stop existing containers
    if [ "$(docker-compose ps -q)" ]; then
        print_info "Stopping existing containers..."
        docker-compose down
    fi
    
    # Build images
    print_info "Building Docker images..."
    docker-compose build
    
    # Start services
    print_info "Starting services..."
    docker-compose up -d
    
    # Wait for services to be ready
    print_info "Waiting for services to be ready..."
    sleep 10
    
    # Check health
    BACKEND_HEALTH=$(curl -s http://localhost:8000/health | grep -o "healthy" || echo "unhealthy")
    if [ "$BACKEND_HEALTH" == "healthy" ]; then
        print_step "Backend is healthy"
    else
        print_error "Backend health check failed"
        docker-compose logs backend
        exit 1
    fi
    
    print_step "Docker deployment successful"
}

###############################################################################
# Local Development Server
###############################################################################

run_local() {
    print_info "Starting local development server..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Start backend
    print_info "Starting backend on http://localhost:8000"
    uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!
    
    # Wait for backend to start
    sleep 5
    
    # Test backend
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        print_step "Backend started successfully"
        print_info "API Documentation: http://localhost:8000/docs"
        print_info "Press Ctrl+C to stop"
        
        # Keep running
        wait $BACKEND_PID
    else
        print_error "Backend failed to start"
        kill $BACKEND_PID 2>/dev/null
        exit 1
    fi
}

###############################################################################
# Main Deployment Flow
###############################################################################

main() {
    print_header
    
    # Parse arguments
    MODE=${1:-"docker"}
    
    case $MODE in
        "docker")
            print_info "Deployment Mode: Docker"
            preflight_checks
            setup_dataset
            setup_environment
            generate_embeddings
            run_tests
            deploy_docker
            
            echo ""
            print_step "Deployment Complete!"
            echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
            echo -e "${GREEN}✨ Visual Search System is now running!${NC}"
            echo ""
            echo -e "  Backend API:    ${BLUE}http://localhost:8000${NC}"
            echo -e "  API Docs:       ${BLUE}http://localhost:8000/docs${NC}"
            echo -e "  Frontend:       ${BLUE}http://localhost:3000${NC}"
            echo ""
            echo -e "  View logs:      ${YELLOW}docker-compose logs -f${NC}"
            echo -e "  Stop services:  ${YELLOW}docker-compose down${NC}"
            echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
            ;;
            
        "local")
            print_info "Deployment Mode: Local Development"
            preflight_checks
            setup_dataset
            setup_environment
            generate_embeddings
            run_local
            ;;
            
        "setup-only")
            print_info "Setup Mode: Prepare data only"
            preflight_checks
            setup_dataset
            setup_environment
            generate_embeddings
            print_step "Setup complete! Run './deploy.sh docker' or './deploy.sh local' to start"
            ;;
            
        *)
            print_error "Invalid mode: $MODE"
            echo "Usage: $0 [docker|local|setup-only]"
            echo ""
            echo "Modes:"
            echo "  docker       - Full Docker deployment (recommended)"
            echo "  local        - Local development server"
            echo "  setup-only   - Setup dataset and embeddings only"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
