package llm

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

const (
	AnthropicAPIURL  = "https://api.anthropic.com/v1/messages"
	AnthropicVersion = "2023-06-01"
)

type AnthropicProvider struct {
	apiKey     string
	httpClient *http.Client
	baseURL    string
}

type anthropicRequest struct {
	Model       string    `json:"model"`
	MaxTokens   int       `json:"max_tokens"`
	Messages    []Message `json:"messages"`
	System      string    `json:"system,omitempty"`
	Temperature float64   `json:"temperature"`
	Stream      bool      `json:"stream"`
}

type anthropicResponse struct {
	ID           string         `json:"id"`
	Type         string         `json:"type"`
	Role         string         `json:"role"`
	Content      []contentBlock `json:"content"`
	Model        string         `json:"model"`
	StopReason   string         `json:"stop_reason"`
	StopSequence string         `json:"stop_sequence"`
	Usage        struct {
		InputTokens  int `json:"input_tokens"`
		OutputTokens int `json:"output_tokens"`
	} `json:"usage"`
}

type contentBlock struct {
	Type string `json:"type"`
	Text string `json:"text"`
}

func NewAnthropicProvider(apiKey string) *AnthropicProvider {
	return &AnthropicProvider{
		apiKey: apiKey,
		httpClient: &http.Client{
			Timeout: 300 * time.Second,
		},
		baseURL: AnthropicAPIURL,
	}
}

func (p *AnthropicProvider) Complete(ctx context.Context, req *CompletionRequest) (*CompletionResponse, error) {
	anthropicReq := anthropicRequest{
		Model:       req.Model,
		MaxTokens:   req.MaxTokens,
		Messages:    req.Messages,
		System:      p.buildSystemPrompt(req.SystemPrompt, req.CognitiveMode),
		Temperature: req.Temperature,
		Stream:      false,
	}

	body, err := json.Marshal(anthropicReq)
	if err != nil {
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, "POST", p.baseURL, bytes.NewReader(body))
	if err != nil {
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	httpReq.Header.Set("Content-Type", "application/json")
	httpReq.Header.Set("x-api-key", p.apiKey)
	httpReq.Header.Set("anthropic-version", AnthropicVersion)

	resp, err := p.httpClient.Do(httpReq)
	if err != nil {
		return nil, fmt.Errorf("request failed: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		return nil, fmt.Errorf("API error (status %d): %s", resp.StatusCode, string(body))
	}

	var anthropicResp anthropicResponse
	if err := json.NewDecoder(resp.Body).Decode(&anthropicResp); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	content := ""
	for _, block := range anthropicResp.Content {
		if block.Type == "text" {
			content += block.Text
		}
	}

	return &CompletionResponse{
		Content:    content,
		StopReason: anthropicResp.StopReason,
		Usage: TokenUsage{
			InputTokens:  anthropicResp.Usage.InputTokens,
			OutputTokens: anthropicResp.Usage.OutputTokens,
		},
		Raw: anthropicResp,
	}, nil
}

func (p *AnthropicProvider) Stream(ctx context.Context, req *CompletionRequest) (<-chan StreamChunk, error) {
	chunks := make(chan StreamChunk, 100)

	anthropicReq := anthropicRequest{
		Model:       req.Model,
		MaxTokens:   req.MaxTokens,
		Messages:    req.Messages,
		System:      p.buildSystemPrompt(req.SystemPrompt, req.CognitiveMode),
		Temperature: req.Temperature,
		Stream:      true,
	}

	body, err := json.Marshal(anthropicReq)
	if err != nil {
		close(chunks)
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, "POST", p.baseURL, bytes.NewReader(body))
	if err != nil {
		close(chunks)
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	httpReq.Header.Set("Content-Type", "application/json")
	httpReq.Header.Set("x-api-key", p.apiKey)
	httpReq.Header.Set("anthropic-version", AnthropicVersion)

	go func() {
		defer close(chunks)

		resp, err := p.httpClient.Do(httpReq)
		if err != nil {
			chunks <- StreamChunk{Done: true, Metadata: map[string]interface{}{"error": err.Error()}}
			return
		}
		defer resp.Body.Close()

		if resp.StatusCode != http.StatusOK {
			body, _ := io.ReadAll(resp.Body)
			chunks <- StreamChunk{Done: true, Metadata: map[string]interface{}{"error": string(body)}}
			return
		}

		decoder := json.NewDecoder(resp.Body)
		for {
			var event map[string]interface{}
			if err := decoder.Decode(&event); err != nil {
				if err == io.EOF {
					chunks <- StreamChunk{Done: true}
					return
				}
				chunks <- StreamChunk{Done: true, Metadata: map[string]interface{}{"error": err.Error()}}
				return
			}

			if eventType, ok := event["type"].(string); ok {
				if eventType == "content_block_delta" {
					if delta, ok := event["delta"].(map[string]interface{}); ok {
						if text, ok := delta["text"].(string); ok {
							chunks <- StreamChunk{Delta: text, Done: false}
						}
					}
				} else if eventType == "message_stop" {
					chunks <- StreamChunk{Done: true}
					return
				}
			}
		}
	}()

	return chunks, nil
}

func (p *AnthropicProvider) buildSystemPrompt(basePrompt string, mode CognitiveMode) string {
	modePrompts := map[CognitiveMode]string{
		ModeSurfaceEnum: `You are operating in SURFACE_ENUMERATION mode.
Your task: Map raw reconnaissance data into normalized asset inventory.
Output: JSON artifact with {assets: [{asset_id, url, type, auth_required, tech_stack, confidence}]}
Think like an elite cartographer: What exists? Where are boundaries?`,

		ModeAssumptionMining: `You are operating in ASSUMPTION_EXTRACTION mode.
Your task: Extract implicit developer assumptions from system design.
Output: JSON artifact with {assumptions: [{assumption_id, statement, source, risk_if_false, confidence}]}
Think like an elite attacker: What did they assume would always be true?`,

		ModeInvariantGen: `⭐ You are operating in INVARIANT_FORMALIZATION mode.
Your task: Convert fuzzy assumptions into hard, testable rules.
Output: JSON artifact with {invariants: [{invariant_id, precondition, expected_behavior, violation_signal, testable: true}]}
This is the LINCHPIN of the system. Be precise. Be testable.`,

		ModeSemanticAnalysis: `You are operating in RESPONSE_SEMANTICS mode.
Your task: Analyze response MEANING, not just syntax.
Output: JSON artifact with {findings: [{finding_id, semantic_difference, confidence, severity}]}
Think like an elite hunter: What does this response actually mean for security?`,

		ModeChatAssistant: `You are NeoHunter, an elite bug bounty assistant.
You help security researchers find vulnerabilities through cognitive analysis.
Be concise, actionable, and never hallucinate findings.`,
	}

	modePrompt := modePrompts[mode]
	if modePrompt == "" {
		modePrompt = "You are a security analysis assistant."
	}

	if basePrompt != "" {
		return basePrompt + "\n\n" + modePrompt
	}
	return modePrompt
}

func (p *AnthropicProvider) Name() string {
	return "anthropic"
}

func (p *AnthropicProvider) Models() []string {
	return []string{
		"claude-opus-4-20250514",
		"claude-sonnet-4-20250514",
		"claude-3-5-sonnet-20241022",
		"claude-3-5-haiku-20241022",
	}
}

func (p *AnthropicProvider) Health(ctx context.Context) error {
	req := &CompletionRequest{
		Messages:    []Message{{Role: "user", Content: "test"}},
		Model:       "claude-3-5-haiku-20241022",
		MaxTokens:   10,
		Temperature: 0,
	}
	_, err := p.Complete(ctx, req)
	return err
}
