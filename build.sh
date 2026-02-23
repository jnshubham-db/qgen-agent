#!/bin/bash
# Build script for LiveCoding Agent
# Builds all packages and configures the deployment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the script's directory (root of the project)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="$SCRIPT_DIR/livecoding-agent"
EVAL_DIR="$SCRIPT_DIR/livecoding-agent-evaluation"
APP_DIR="$SCRIPT_DIR/livecoding-agent-app"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  LiveCoding Agent Build Script${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: Build livecoding-agent
echo -e "${BLUE}Step 1/5: Building livecoding-agent...${NC}"
cd "$AGENT_DIR"
uv build
echo -e "${GREEN}✓ livecoding-agent built successfully${NC}"
echo ""

# Step 2: Build evaluation-agent
echo -e "${BLUE}Step 2/5: Building evaluation-agent...${NC}"
cd "$EVAL_DIR"
uv build
echo -e "${GREEN}✓ evaluation-agent built successfully${NC}"
echo ""

# Step 3: Build frontend (bun run build)
echo -e "${BLUE}Step 3/5: Building frontend (bun run build)...${NC}"
cd "$APP_DIR"
bun run build
echo -e "${GREEN}✓ Frontend built successfully${NC}"
echo ""

# Step 4: Build livecoding-agent-app
echo -e "${BLUE}Step 4/5: Building livecoding-agent-app...${NC}"
cd "$APP_DIR"
uv build
echo -e "${GREEN}✓ livecoding-agent-app built successfully${NC}"
echo ""

# Step 5: Run livecoding configure
echo -e "${BLUE}Step 5/5: Running livecoding configure...${NC}"
cd "$SCRIPT_DIR"
uv run --package livecoding-agent livecoding configure
echo -e "${GREEN}✓ Configuration complete${NC}"
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Build completed successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Built artifacts:"
echo "  - $AGENT_DIR/dist/"
echo "  - $EVAL_DIR/dist/"
echo "  - $APP_DIR/dist/"
