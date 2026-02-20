#!/bin/bash
# Build script for LiveCoding Agent
# Builds both packages and configures the deployment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the script's directory (root of the project)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="$SCRIPT_DIR/livecoding-agent"
APP_DIR="$SCRIPT_DIR/livecoding-agent-app"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  LiveCoding Agent Build Script${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: Build livecoding-agent
echo -e "${BLUE}Step 1/4: Building livecoding-agent...${NC}"
cd "$AGENT_DIR"
uv build
echo -e "${GREEN}✓ livecoding-agent built successfully${NC}"
echo ""

# Step 2: Build frontend (bun run build)
echo -e "${BLUE}Step 2/4: Building frontend (bun run build)...${NC}"
cd "$APP_DIR"
bun run build
echo -e "${GREEN}✓ Frontend built successfully${NC}"
echo ""

# Step 3: Build livecoding-agent-app
echo -e "${BLUE}Step 3/4: Building livecoding-agent-app...${NC}"
cd "$APP_DIR"
uv build
echo -e "${GREEN}✓ livecoding-agent-app built successfully${NC}"
echo ""

# Step 4: Run livecoding configure
echo -e "${BLUE}Step 4/4: Running livecoding configure...${NC}"
cd "$SCRIPT_DIR"
livecoding configure
echo -e "${GREEN}✓ Configuration complete${NC}"
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Build completed successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Built artifacts:"
echo "  - $AGENT_DIR/dist/"
echo "  - $APP_DIR/dist/"
