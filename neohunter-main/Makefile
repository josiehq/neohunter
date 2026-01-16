.PHONY: help build run test clean install dev

# Variables
BINARY_NAME=neohunter
BUILD_DIR=bin
GO_FILES=$(shell find . -name '*.go' -type f)

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	@echo "Installing dependencies..."
	@./scripts/setup.sh

build: ## Build NeoHunter
	@echo "Building..."
	@go build -o $(BUILD_DIR)/$(BINARY_NAME) cmd/neohunter/main.go
	@echo "Build complete: $(BUILD_DIR)/$(BINARY_NAME)"

run: build ## Build and run
	@./scripts/run.sh

dev: ## Run in development mode
	@./scripts/run_dev.sh

test: ## Run tests
	@echo "Running tests..."
	@go test ./... -v -cover

clean: ## Clean build artifacts
	@echo "Cleaning..."
	@rm -rf $(BUILD_DIR)
	@rm -rf tmp/*
	@rm -rf logs/*
	@echo "Clean complete"

lint: ## Run linters
	@echo "Running linters..."
	@golangci-lint run ./...

format: ## Format code
	@echo "Formatting code..."
	@gofmt -s -w .
	@go mod tidy

mcp-install: ## Install MCP tools
	@./scripts/install_mcp_tools.sh

docker-build: ## Build Docker image
	@docker build -t neohunter:latest .

docker-run: ## Run in Docker
	@docker run -p 8080:8080 -p 8501:8501 neohunter:latest

.DEFAULT_GOAL := help
