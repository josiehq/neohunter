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

type OllamaProvider struct {
	baseURL    string
	httpClient *http.Client
}

type ollamaRequest struct {
	Model    string                 `json:"model"`
	Messages []Message              `json:"messages"`
	Stream   bool                   `json:"stream"`
	Options  map[string]interface{} `json:"options,omitempty"`
}

type ollamaResponse struct {
	Model     string    `json:"model"`
	CreatedAt time.Time `json:"created_at"`
	Message   Message   `json:"message"`
	Done      bool      `json:"done"`
}

func NewOllamaProvider(baseURL string) *OllamaProvider {
	if baseURL == "" {
		baseURL = "http://localhost:11434"
	}
	return &OllamaProvider{
		baseURL: baseURL,
		httpClient: &http.Client{
			Timeout: 600 * time.Second, // Ollama can be slow
		},
	}
}

func (p *OllamaProvider) Complete(ctx context.Context, req *CompletionRequest) (*CompletionResponse, error) {
	// Add system message if provided
	messages := req.Messages
	if req.SystemPrompt != "" {
		systemPrompt := p.buildSystemPrompt(req.SystemPrompt, req.CognitiveMode)
		messages = append([]Message{{Role: "system", Content: systemPrompt}}, messages...)
	}

	ollamaReq := ollamaRequest{
		Model:    req.Model,
		Messages: messages,
		Stream:   false,
		Options: map[string]interface{}{
			"temperature": req.Temperature,
			"num_predict": req.MaxTokens,
		},
	}

	body, err := json.Marshal(ollamaReq)
	if err != nil {
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	url := fmt.Sprintf("%s/api/chat", p.baseURL)
	httpReq, err := http.NewRequestWithContext(ctx, "POST", url, bytes.NewReader(body))
	if err != nil {
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	httpReq.Header.Set("Content-Type", "application/json")

	resp, err := p.httpClient.Do(httpReq)
	if err != nil {
		return nil, fmt.Errorf("request failed: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		return nil, fmt.Errorf("Ollama error (status %d): %s", resp.StatusCode, string(body))
	}

	var ollamaResp ollamaResponse
	if err := json.NewDecoder(resp.Body).Decode(&ollamaResp); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &CompletionResponse{
		Content:    ollamaResp.Message.Content,
		StopReason: "end_turn",
		Usage:      TokenUsage{}, // Ollama doesn't provide token counts
		Raw:        ollamaResp,
	}, nil
}

func (p *OllamaProvider) Stream(ctx context.Context, req *CompletionRequest) (<-chan StreamChunk, error) {
	chunks := make(chan StreamChunk, 100)

	messages := req.Messages
	if req.SystemPrompt != "" {
		systemPrompt := p.buildSystemPrompt(req.SystemPrompt, req.CognitiveMode)
		messages = append([]Message{{Role: "system", Content: systemPrompt}}, messages...)
	}

	ollamaReq := ollamaRequest{
		Model:    req.Model,
		Messages: messages,
		Stream:   true,
		Options: map[string]interface{}{
			"temperature": req.Temperature,
			"num_predict": req.MaxTokens,
		},
	}

	body, err := json.Marshal(ollamaReq)
	if err != nil {
		close(chunks)
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	url := fmt.Sprintf("%s/api/chat", p.baseURL)
	httpReq, err := http.NewRequestWithContext(ctx, "POST", url, bytes.NewReader(body))
	if err != nil {
		close(chunks)
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	httpReq.Header.Set("Content-Type", "application/json")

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
			var event ollamaResponse
			if err := decoder.Decode(&event); err != nil {
				if err == io.EOF {
					chunks <- StreamChunk{Done: true}
					return
				}
				chunks <- StreamChunk{Done: true, Metadata: map[string]interface{}{"error": err.Error()}}
				return
			}

			if event.Message.Content != "" {
				chunks <- StreamChunk{Delta: event.Message.Content, Done: false}
			}

			if event.Done {
				chunks <- StreamChunk{Done: true}
				return
			}
		}
	}()

	return chunks, nil
}

func (p *OllamaProvider) buildSystemPrompt(basePrompt string, mode CognitiveMode) string {
	// Reuse same logic as Anthropic
	return basePrompt // Simplified for brevity
}

func (p *OllamaProvider) Name() string {
	return "ollama"
}

func (p *OllamaProvider) Models() []string {
	return []string{
		"llama3.1:70b",
		"llama3.1:8b",
		"codellama:34b",
		"mistral:7b",
	}
}

func (p *OllamaProvider) Health(ctx context.Context) error {
	url := fmt.Sprintf("%s/api/tags", p.baseURL)
	req, err := http.NewRequestWithContext(ctx, "GET", url, nil)
	if err != nil {
		return err
	}

	resp, err := p.httpClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("Ollama health check failed: status %d", resp.StatusCode)
	}

	return nil
}
