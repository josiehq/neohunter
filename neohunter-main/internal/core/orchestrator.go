package core

import (
	"context"
	"fmt"
	"log"
	"sync"
	"time"

	"neohunter/internal/agents"
	"neohunter/internal/llm"
	"neohunter/internal/mcp"
	"neohunter/internal/storage"
)

// CognitiveMode represents different analysis modes
type CognitiveMode string

const (
	ModeRecon    CognitiveMode = "reconnaissance"
	ModeAnalysis CognitiveMode = "analysis"
	ModeMutation CognitiveMode = "mutation"
	ModeExploit  CognitiveMode = "exploitation"
)

// Orchestrator coordinates all system components
type Orchestrator struct {
	// Core components
	llmManager    *llm.Manager
	mcpManager    *mcp.ClientManager
	safetyGuard   *SafetyGuardian
	sessionMgr    *SessionManager
	artifactStore *storage.ArtifactStore

	// Agents
	jobHunter    *agents.JobHunterAgent
	activeAgents map[string]Agent
	agentsMu     sync.RWMutex

	// Goroutine management
	ctx    context.Context
	cancel context.CancelFunc
	wg     sync.WaitGroup

	// State
	running   bool
	runningMu sync.RWMutex
}

// Agent defines the interface for all agents
type Agent interface {
	Name() string
	Run(ctx context.Context, input interface{}) (interface{}, error)
	Status() string
}

// OrchestratorConfig holds orchestrator configuration
type OrchestratorConfig struct {
	LLMConfig          *llm.Config
	MCPClients         map[string]mcp.MCPClient
	SafetyConfig       *SafetyConfig
	EnableJobHunter    bool
	JobHunterPlatforms []agents.JobPlatform
	JobHunterProfile   agents.HunterProfile
}

// NewOrchestrator creates a new orchestrator instance
func NewOrchestrator(config *OrchestratorConfig) (*Orchestrator, error) {
	ctx, cancel := context.WithCancel(context.Background())

	// Initialize LLM manager
	llmManager, err := llm.NewManager(config.LLMConfig)
	if err != nil {
		cancel()
		return nil, fmt.Errorf("failed to initialize LLM manager: %w", err)
	}

	// Initialize MCP manager
	mcpManager := mcp.NewClientManager()
	for name, client := range config.MCPClients {
		mcpManager.Register(name, client)
	}

	// Initialize safety guardian
	safetyGuard, err := NewSafetyGuardian(config.SafetyConfig)
	if err != nil {
		cancel()
		return nil, fmt.Errorf("failed to initialize safety guardian: %w", err)
	}

	// Initialize session manager
	sessionMgr := NewSessionManager()

	// Initialize artifact store
	artifactStore := storage.NewArtifactStore("./artifacts")

	o := &Orchestrator{
		llmManager:    llmManager,
		mcpManager:    mcpManager,
		safetyGuard:   safetyGuard,
		sessionMgr:    sessionMgr,
		artifactStore: artifactStore,
		activeAgents:  make(map[string]Agent),
		ctx:           ctx,
		cancel:        cancel,
		running:       false,
	}

	// Initialize JobHunter if enabled
	if config.EnableJobHunter {
		browserClient, err := mcpManager.GetClient("browser")
		if err != nil {
			log.Printf("⚠️  JobHunter disabled: browser MCP not available")
		} else {
			o.jobHunter = agents.NewJobHunterAgent(
				browserClient,
				config.JobHunterPlatforms,
				config.JobHunterProfile,
			)
			log.Println("🎯 JobHunter initialized and ready")
		}
	}

	return o, nil
}

// Start begins orchestrator operations
func (o *Orchestrator) Start() error {
	o.runningMu.Lock()
	if o.running {
		o.runningMu.Unlock()
		return fmt.Errorf("orchestrator already running")
	}
	o.running = true
	o.runningMu.Unlock()

	log.Println("🚀 NeoHunter Orchestrator starting...")

	// Health check all components
	if err := o.healthCheck(); err != nil {
		return fmt.Errorf("health check failed: %w", err)
	}

	// Start JobHunter subprocess (if enabled)
	if o.jobHunter != nil {
		o.jobHunter.Start()
	}

	// Start monitoring goroutine
	o.wg.Add(1)
	go o.monitorLoop()

	log.Println("✅ Orchestrator started successfully")
	return nil
}

// Stop gracefully shuts down the orchestrator
func (o *Orchestrator) Stop() error {
	o.runningMu.Lock()
	if !o.running {
		o.runningMu.Unlock()
		return nil
	}
	o.running = false
	o.runningMu.Unlock()

	log.Println("🛑 Orchestrator stopping...")

	// Stop JobHunter
	if o.jobHunter != nil {
		o.jobHunter.Stop()
	}

	// Cancel context and wait for goroutines
	o.cancel()
	o.wg.Wait()

	// Save final state
	if err := o.artifactStore.Flush(); err != nil {
		log.Printf("⚠️  Failed to flush artifacts: %v", err)
	}

	log.Println("✅ Orchestrator stopped")
	return nil
}

// healthCheck verifies all components are operational
func (o *Orchestrator) healthCheck() error {
	log.Println("🏥 Running health checks...")

	// Check LLM providers
	llmHealth := o.llmManager.HealthCheck(o.ctx)
	for provider, err := range llmHealth {
		if err != nil {
			log.Printf("⚠️  LLM provider %s: %v", provider, err)
		} else {
			log.Printf("✅ LLM provider %s: healthy", provider)
		}
	}

	// Check MCP clients
	mcpHealth := o.mcpManager.HealthCheckAll(o.ctx)
	for client, err := range mcpHealth {
		if err != nil {
			log.Printf("⚠️  MCP client %s: %v", client, err)
		} else {
			log.Printf("✅ MCP client %s: healthy", client)
		}
	}

	return nil
}

// monitorLoop runs periodic health checks and maintenance
func (o *Orchestrator) monitorLoop() {
	defer o.wg.Done()

	ticker := time.NewTicker(5 * time.Minute)
	defer ticker.Stop()

	for {
		select {
		case <-o.ctx.Done():
			return
		case <-ticker.C:
			o.performMaintenance()
		}
	}
}

// performMaintenance runs periodic maintenance tasks
func (o *Orchestrator) performMaintenance() {
	// Flush artifacts to disk
	if err := o.artifactStore.Flush(); err != nil {
		log.Printf("⚠️  Maintenance: artifact flush failed: %v", err)
	}

	// Log JobHunter stats
	if o.jobHunter != nil {
		stats := o.jobHunter.GetStats()
		log.Printf("📊 JobHunter stats: %v", stats)
	}

	// Check component health
	o.healthCheck()
}

// RunCognitiveWorkflow executes a complete cognitive analysis workflow
func (o *Orchestrator) RunCognitiveWorkflow(ctx context.Context, target string, mode CognitiveMode) (*WorkflowResult, error) {
	if !o.IsRunning() {
		return nil, fmt.Errorf("orchestrator not running")
	}

	// Safety check: validate target scope
	if err := o.safetyGuard.ValidateScope(target); err != nil {
		return nil, fmt.Errorf("scope validation failed: %w", err)
	}

	log.Printf("🧠 Starting cognitive workflow: %s (mode: %s)", target, mode)

	// Create session
	session := o.sessionMgr.NewSession(target)

	// Execute workflow based on mode
	var result *WorkflowResult
	var err error

	switch mode {
	case ModeRecon:
		result, err = o.runReconWorkflow(ctx, session, target)
	case ModeAnalysis:
		result, err = o.runAnalysisWorkflow(ctx, session, target)
	case ModeMutation:
		result, err = o.runMutationWorkflow(ctx, session, target)
	case ModeExploit:
		result, err = o.runExploitWorkflow(ctx, session, target)
	default:
		return nil, fmt.Errorf("unknown cognitive mode: %s", mode)
	}

	if err != nil {
		session.Status = "failed"
		session.Error = err.Error()
		return nil, err
	}

	session.Status = "completed"
	log.Printf("✅ Workflow completed: %s", session.ID)

	return result, nil
}

// WorkflowResult encapsulates workflow output
type WorkflowResult struct {
	SessionID   string                 `json:"session_id"`
	Mode        CognitiveMode          `json:"mode"`
	Target      string                 `json:"target"`
	Artifacts   []storage.Artifact     `json:"artifacts"`
	Findings    []Finding              `json:"findings"`
	Metadata    map[string]interface{} `json:"metadata"`
	CompletedAt time.Time              `json:"completed_at"`
}

// Finding represents a security finding
type Finding struct {
	ID          string                 `json:"id"`
	Severity    string                 `json:"severity"`
	Title       string                 `json:"title"`
	Description string                 `json:"description"`
	Evidence    map[string]interface{} `json:"evidence"`
	Confidence  float64                `json:"confidence"`
	CreatedAt   time.Time              `json:"created_at"`
}

// runReconWorkflow executes reconnaissance workflow
func (o *Orchestrator) runReconWorkflow(ctx context.Context, session *Session, target string) (*WorkflowResult, error) {
	log.Println("🔍 Phase 1: Surface Enumeration")

	// Step 1: Use LLM to generate recon strategy
	reconPrompt := fmt.Sprintf("Target: %s\nGenerate reconnaissance strategy focusing on asset discovery.", target)

	llmReq := &llm.CompletionRequest{
		Messages: []llm.Message{
			{Role: "user", Content: reconPrompt},
		},
		Model:         "claude-3-5-sonnet-20241022",
		MaxTokens:     2000,
		Temperature:   0.3,
		CognitiveMode: llm.ModeSurfaceEnum,
	}

	resp, err := o.llmManager.Complete(ctx, llmReq)
	if err != nil {
		return nil, fmt.Errorf("LLM recon planning failed: %w", err)
	}

	log.Printf("📋 Recon strategy generated (%d tokens)", resp.Usage.OutputTokens)

	// Step 2: Execute recon using MCP tools (would call actual tools here)
	// For now, create mock artifact
	artifact := storage.Artifact{
		SessionID: session.ID,
		Type:      "recon_results",
		Data: map[string]interface{}{
			"target":   target,
			"strategy": resp.Content,
			"assets":   []string{target, fmt.Sprintf("api.%s", target)},
		},
		CreatedAt: time.Now(),
	}

	o.artifactStore.Store(artifact)

	return &WorkflowResult{
		SessionID:   session.ID,
		Mode:        ModeRecon,
		Target:      target,
		Artifacts:   []storage.Artifact{artifact},
		Findings:    []Finding{},
		Metadata:    map[string]interface{}{"tokens_used": resp.Usage.OutputTokens},
		CompletedAt: time.Now(),
	}, nil
}

// runAnalysisWorkflow executes analysis workflow
func (o *Orchestrator) runAnalysisWorkflow(ctx context.Context, session *Session, target string) (*WorkflowResult, error) {
	log.Println("🔬 Phase 2: Cognitive Analysis")

	// Implement analysis logic here
	return &WorkflowResult{
		SessionID:   session.ID,
		Mode:        ModeAnalysis,
		Target:      target,
		CompletedAt: time.Now(),
	}, nil
}

// runMutationWorkflow executes mutation testing workflow
func (o *Orchestrator) runMutationWorkflow(ctx context.Context, session *Session, target string) (*WorkflowResult, error) {
	log.Println("🧬 Phase 3: Mutation Testing")

	// Implement mutation logic here
	return &WorkflowResult{
		SessionID:   session.ID,
		Mode:        ModeMutation,
		Target:      target,
		CompletedAt: time.Now(),
	}, nil
}

// runExploitWorkflow executes exploitation workflow
func (o *Orchestrator) runExploitWorkflow(ctx context.Context, session *Session, target string) (*WorkflowResult, error) {
	log.Println("💥 Phase 4: Exploit Development")

	// Safety check: ensure we're authorized
	if !o.safetyGuard.AllowExploitation(target) {
		return nil, fmt.Errorf("exploitation not authorized for target: %s", target)
	}

	// Implement exploitation logic here
	return &WorkflowResult{
		SessionID:   session.ID,
		Mode:        ModeExploit,
		Target:      target,
		CompletedAt: time.Now(),
	}, nil
}

// Chat sends a message to the conversational assistant
func (o *Orchestrator) Chat(ctx context.Context, message string, sessionID string) (string, error) {
	// Get session context
	session := o.sessionMgr.GetSession(sessionID)
	if session == nil {
		return "", fmt.Errorf("session not found: %s", sessionID)
	}

	// Build context from session artifacts
	contextPrompt := o.buildChatContext(session)

	llmReq := &llm.CompletionRequest{
		Messages: []llm.Message{
			{Role: "user", Content: contextPrompt + "\n\nUser: " + message},
		},
		Model:         "claude-3-5-sonnet-20241022",
		MaxTokens:     1500,
		Temperature:   0.7,
		CognitiveMode: llm.ModeChatAssistant,
	}

	resp, err := o.llmManager.Complete(ctx, llmReq)
	if err != nil {
		return "", fmt.Errorf("chat failed: %w", err)
	}

	return resp.Content, nil
}

// buildChatContext creates context from session artifacts
func (o *Orchestrator) buildChatContext(session *Session) string {
	// Retrieve artifacts for this session
	artifacts := o.artifactStore.GetBySession(session.ID)

	context := fmt.Sprintf("Session: %s\nTarget: %s\nStatus: %s\n\n",
		session.ID, session.Target, session.Status)

	context += fmt.Sprintf("Artifacts available: %d\n", len(artifacts))

	// Summarize key artifacts
	for i, artifact := range artifacts {
		if i >= 5 {
			break // Limit context size
		}
		context += fmt.Sprintf("- %s: %s\n", artifact.Type, artifact.ID)
	}

	return context
}

// GetJobHunterStats returns JobHunter statistics
func (o *Orchestrator) GetJobHunterStats() map[string]interface{} {
	if o.jobHunter == nil {
		return map[string]interface{}{
			"enabled": false,
			"message": "JobHunter not enabled",
		}
	}

	stats := o.jobHunter.GetStats()
	stats["enabled"] = true
	return stats
}

// GetJobHunterApplications returns application history
func (o *Orchestrator) GetJobHunterApplications() []agents.ApplicationRecord {
	if o.jobHunter == nil {
		return []agents.ApplicationRecord{}
	}
	return o.jobHunter.GetApplicationLog()
}

// IsRunning returns orchestrator running state
func (o *Orchestrator) IsRunning() bool {
	o.runningMu.RLock()
	defer o.runningMu.RUnlock()
	return o.running
}

// GetSystemStats returns overall system statistics
func (o *Orchestrator) GetSystemStats() map[string]interface{} {
	stats := map[string]interface{}{
		"running":         o.IsRunning(),
		"active_sessions": o.sessionMgr.Count(),
		"llm_providers":   o.llmManager.ListProviders(),
		"artifact_count":  o.artifactStore.Count(),
		"jobhunter_stats": o.GetJobHunterStats(),
	}

	return stats
}
