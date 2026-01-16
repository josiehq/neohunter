package main

import (
	"context"
	"flag"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	"neohunter/internal/agents"
	"neohunter/internal/api"
	"neohunter/internal/core"
	"neohunter/internal/llm"
	"neohunter/internal/mcp"
)

func main() {
	// Parse flags
	port := flag.Int("port", 8080, "API server port")
	enableJobHunter := flag.Bool("jobhunter", false, "Enable JobHunter agent")
	flag.Parse()

	log.Println("🎯 NeoHunter - Elite Bug Bounty Agent")
	log.Println("=====================================")

	// Initialize LLM configuration
	llmConfig := &llm.Config{
		DefaultProvider: "anthropic",
		Strategy:        "hybrid",
		Providers: map[string]map[string]interface{}{
			"anthropic": {
				"api_key": os.Getenv("ANTHROPIC_API_KEY"),
			},
			"ollama": {
				"base_url": "http://localhost:11434",
			},
		},
		Routing: map[llm.CognitiveMode]string{
			llm.ModeSurfaceEnum:      "anthropic",
			llm.ModeAssumptionMining: "anthropic",
			llm.ModeInvariantGen:     "anthropic",
			llm.ModeSemanticAnalysis: "anthropic",
			llm.ModeChatAssistant:    "anthropic",
		},
	}

	// Initialize MCP clients
	mcpClients := map[string]mcp.MCPClient{
		"browser": mcp.NewBrowserClient("http://localhost:3000"),
		"ghidra":  mcp.NewGhidraClient("http://localhost:9000"),
	}

	// Initialize safety configuration
	safetyConfig := &core.SafetyConfig{
		AllowedScopes:     []string{"localhost", "127.0.0.1", "*.example.com"},
		BlockedScopes:     []string{"*.gov", "*.mil"},
		MaxRequestsPerMin: 60,
		AllowDestructive:  false,
		RequireConfirm:    true,
	}

	// Initialize JobHunter platforms
	jobHunterPlatforms := []agents.JobPlatform{
		{
			Name:     "HackerOne",
			URL:      "https://hackerone.com",
			LoginURL: "https://hackerone.com/users/sign_in",
			Enabled:  *enableJobHunter,
		},
		{
			Name:     "Bugcrowd",
			URL:      "https://bugcrowd.com",
			LoginURL: "https://bugcrowd.com/user/sign_in",
			Enabled:  *enableJobHunter,
		},
	}

	// Initialize JobHunter profile
	jobHunterProfile := agents.HunterProfile{
		Username:      os.Getenv("HUNTER_USERNAME"),
		Email:         os.Getenv("HUNTER_EMAIL"),
		Password:      os.Getenv("HUNTER_PASSWORD"),
		Skills:        []string{"web", "api", "mobile"},
		Experience:    "intermediate",
		PreferredTags: []string{"web", "api"},
	}

	// Create orchestrator configuration
	orchestratorConfig := &core.OrchestratorConfig{
		LLMConfig:          llmConfig,
		MCPClients:         mcpClients,
		SafetyConfig:       safetyConfig,
		EnableJobHunter:    *enableJobHunter,
		JobHunterPlatforms: jobHunterPlatforms,
		JobHunterProfile:   jobHunterProfile,
	}

	// Initialize orchestrator
	orchestrator, err := core.NewOrchestrator(orchestratorConfig)
	if err != nil {
		log.Fatalf("❌ Failed to initialize orchestrator: %v", err)
	}

	// Start orchestrator
	if err := orchestrator.Start(); err != nil {
		log.Fatalf("❌ Failed to start orchestrator: %v", err)
	}

	// Initialize API server
	apiServer := api.NewServer(orchestrator, *port)

	// Start API server in goroutine
	go func() {
		if err := apiServer.Start(); err != nil {
			log.Printf("❌ API server error: %v", err)
		}
	}()

	// Wait for interrupt signal
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)

	<-sigChan
	log.Println("\n🛑 Shutdown signal received")

	// Graceful shutdown
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	if err := apiServer.Stop(ctx); err != nil {
		log.Printf("⚠️  API server shutdown error: %v", err)
	}

	if err := orchestrator.Stop(); err != nil {
		log.Printf("⚠️  Orchestrator shutdown error: %v", err)
	}

	log.Println("✅ NeoHunter shutdown complete")
}
