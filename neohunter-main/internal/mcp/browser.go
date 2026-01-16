package mcp

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

// BrowserClient implements browser automation via MCP
type BrowserClient struct {
	serverURL  string
	httpClient *http.Client
}

// NewBrowserClient creates a new browser MCP client
func NewBrowserClient(serverURL string) *BrowserClient {
	if serverURL == "" {
		serverURL = "http://localhost:3000" // Default browser-use MCP port
	}
	return &BrowserClient{
		serverURL: serverURL,
		httpClient: &http.Client{
			Timeout: 120 * time.Second,
		},
	}
}

// Execute runs a browser automation command
func (c *BrowserClient) Execute(ctx context.Context, req *ToolRequest) (*ToolResponse, error) {
	endpoint := fmt.Sprintf("%s/execute", c.serverURL)

	body, err := json.Marshal(req)
	if err != nil {
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	httpReq, err := http.NewRequestWithContext(ctx, "POST", endpoint, bytes.NewReader(body))
	if err != nil {
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	httpReq.Header.Set("Content-Type", "application/json")

	resp, err := c.httpClient.Do(httpReq)
	if err != nil {
		return nil, fmt.Errorf("request failed: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		return nil, fmt.Errorf("MCP error (status %d): %s", resp.StatusCode, string(body))
	}

	var toolResp ToolResponse
	if err := json.NewDecoder(resp.Body).Decode(&toolResp); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &toolResp, nil
}

// NavigateTo navigates browser to a URL
func (c *BrowserClient) NavigateTo(ctx context.Context, url string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "navigate",
		Parameters: map[string]interface{}{
			"url": url,
		},
		Timeout: 30,
	})
}

// Click clicks an element
func (c *BrowserClient) Click(ctx context.Context, selector string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "click",
		Parameters: map[string]interface{}{
			"selector": selector,
		},
		Timeout: 10,
	})
}

// FillForm fills a form field
func (c *BrowserClient) FillForm(ctx context.Context, selector string, value string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "fill",
		Parameters: map[string]interface{}{
			"selector": selector,
			"value":    value,
		},
		Timeout: 10,
	})
}

// Screenshot takes a screenshot
func (c *BrowserClient) Screenshot(ctx context.Context) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool:    "screenshot",
		Timeout: 10,
	})
}

// ExtractText extracts text from page
func (c *BrowserClient) ExtractText(ctx context.Context, selector string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "extract_text",
		Parameters: map[string]interface{}{
			"selector": selector,
		},
		Timeout: 10,
	})
}

// ListTools returns available browser tools
func (c *BrowserClient) ListTools(ctx context.Context) ([]string, error) {
	return []string{
		"navigate",
		"click",
		"fill",
		"screenshot",
		"extract_text",
		"wait_for_element",
		"execute_javascript",
	}, nil
}

// GetCapabilities returns browser control capability
func (c *BrowserClient) GetCapabilities() []ToolCapability {
	return []ToolCapability{CapabilityBrowserControl}
}

// Name returns client identifier
func (c *BrowserClient) Name() string {
	return "browser"
}

// Health checks browser MCP server availability
func (c *BrowserClient) Health(ctx context.Context) error {
	endpoint := fmt.Sprintf("%s/health", c.serverURL)
	req, err := http.NewRequestWithContext(ctx, "GET", endpoint, nil)
	if err != nil {
		return err
	}

	resp, err := c.httpClient.Do(req)
	if err != nil {
		return fmt.Errorf("browser MCP unreachable: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("browser MCP unhealthy: status %d", resp.StatusCode)
	}

	return nil
}
