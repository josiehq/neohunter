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

// GhidraClient implements binary analysis via Ghidra MCP
type GhidraClient struct {
	serverURL  string
	httpClient *http.Client
}

// NewGhidraClient creates a new Ghidra MCP client
func NewGhidraClient(serverURL string) *GhidraClient {
	if serverURL == "" {
		serverURL = "http://localhost:9000"
	}
	return &GhidraClient{
		serverURL: serverURL,
		httpClient: &http.Client{
			Timeout: 300 * time.Second, // Binary analysis is slow
		},
	}
}

// Execute runs a Ghidra analysis command
func (c *GhidraClient) Execute(ctx context.Context, req *ToolRequest) (*ToolResponse, error) {
	endpoint := fmt.Sprintf("%s/analyze", c.serverURL)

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
		return nil, fmt.Errorf("Ghidra MCP error (status %d): %s", resp.StatusCode, string(body))
	}

	var toolResp ToolResponse
	if err := json.NewDecoder(resp.Body).Decode(&toolResp); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &toolResp, nil
}

// AnalyzeBinary analyzes a binary file
func (c *GhidraClient) AnalyzeBinary(ctx context.Context, binaryPath string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "analyze_binary",
		Parameters: map[string]interface{}{
			"binary_path": binaryPath,
			"depth":       "full",
		},
		Timeout: 300,
	})
}

// FindFunctions lists functions in binary
func (c *GhidraClient) FindFunctions(ctx context.Context, binaryPath string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "list_functions",
		Parameters: map[string]interface{}{
			"binary_path": binaryPath,
		},
		Timeout: 60,
	})
}

// DecompileFunction decompiles a specific function
func (c *GhidraClient) DecompileFunction(ctx context.Context, binaryPath string, functionName string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "decompile",
		Parameters: map[string]interface{}{
			"binary_path":   binaryPath,
			"function_name": functionName,
		},
		Timeout: 120,
	})
}

// FindStrings extracts strings from binary
func (c *GhidraClient) FindStrings(ctx context.Context, binaryPath string) (*ToolResponse, error) {
	return c.Execute(ctx, &ToolRequest{
		Tool: "find_strings",
		Parameters: map[string]interface{}{
			"binary_path": binaryPath,
			"min_length":  4,
		},
		Timeout: 30,
	})
}

// ListTools returns available Ghidra tools
func (c *GhidraClient) ListTools(ctx context.Context) ([]string, error) {
	return []string{
		"analyze_binary",
		"list_functions",
		"decompile",
		"find_strings",
		"find_xrefs",
		"analyze_imports",
	}, nil
}

// GetCapabilities returns binary analysis capability
func (c *GhidraClient) GetCapabilities() []ToolCapability {
	return []ToolCapability{CapabilityBinaryAnalysis, CapabilityCodeAnalysis}
}

// Name returns client identifier
func (c *GhidraClient) Name() string {
	return "ghidra"
}

// Health checks Ghidra MCP server availability
func (c *GhidraClient) Health(ctx context.Context) error {
	endpoint := fmt.Sprintf("%s/health", c.serverURL)
	req, err := http.NewRequestWithContext(ctx, "GET", endpoint, nil)
	if err != nil {
		return err
	}

	resp, err := c.httpClient.Do(req)
	if err != nil {
		return fmt.Errorf("Ghidra MCP unreachable: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("Ghidra MCP unhealthy: status %d", resp.StatusCode)
	}

	return nil
}
