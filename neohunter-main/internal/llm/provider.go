package llm

import (
	"context"
	"io"
)

// CognitiveMode represents a specific reasoning pattern
type CognitiveMode string

const (
	ModeSurfaceEnum      CognitiveMode = "SURFACE_ENUMERATION"
	ModeAssumptionMining CognitiveMode = "ASSUMPTION_EXTRACTION"
	ModeInvariantGen     CognitiveMode = "INVARIANT_FORMALIZATION"
	ModeSemanticAnalysis CognitiveMode = "RESPONSE_SEMANTICS"
	ModeExploitPrimitive CognitiveMode = "EXPLOIT_PRIMITIVE_EXTRACTION"
	ModeChatAssistant    CognitiveMode = "CONVERSATIONAL_ASSISTANT"
)

// Message represents a single LLM message
type Message struct {
	Role    string   `json:"role"`
	Content string   `json:"content"`
	Images  []string `json:"images,omitempty"`
	Cache   bool     `json:"cache,omitempty"`
}

// CompletionRequest encapsulates an LLM request
type CompletionRequest struct {
	Messages      []Message              `json:"messages"`
	Model         string                 `json:"model"`
	MaxTokens     int                    `json:"max_tokens"`
	Temperature   float64                `json:"temperature"`
	SystemPrompt  string                 `json:"system_prompt"`
	CognitiveMode CognitiveMode          `json:"cognitive_mode"`
	Metadata      map[string]interface{} `json:"metadata"`
}

// CompletionResponse encapsulates an LLM response
type CompletionResponse struct {
	Content    string                 `json:"content"`
	StopReason string                 `json:"stop_reason"`
	Usage      TokenUsage             `json:"usage"`
	Metadata   map[string]interface{} `json:"metadata"`
	Raw        interface{}            `json:"raw"`
}

// TokenUsage tracks token consumption
type TokenUsage struct {
	InputTokens  int `json:"input_tokens"`
	OutputTokens int `json:"output_tokens"`
	CacheRead    int `json:"cache_read_tokens"`
	CacheWrite   int `json:"cache_write_tokens"`
}

// StreamChunk represents a streaming response chunk
type StreamChunk struct {
	Delta    string                 `json:"delta"`
	Done     bool                   `json:"done"`
	Metadata map[string]interface{} `json:"metadata,omitempty"`
}

// Provider defines the LLM provider interface
type Provider interface {
	// Complete sends a completion request
	Complete(ctx context.Context, req *CompletionRequest) (*CompletionResponse, error)

	// Stream sends a streaming completion request
	Stream(ctx context.Context, req *CompletionRequest) (<-chan StreamChunk, error)

	// Name returns the provider name
	Name() string

	// Models returns available models
	Models() []string

	// Health checks provider availability
	Health(ctx context.Context) error
}

// ProviderFactory creates provider instances
type ProviderFactory interface {
	Create(config map[string]interface{}) (Provider, error)
}
