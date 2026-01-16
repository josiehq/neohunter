package mcp

import (
	"context"
	"fmt"
)

// ToolCapability represents an MCP tool capability
type ToolCapability string

const (
	CapabilityBinaryAnalysis ToolCapability = "binary_analysis"
	CapabilityBrowserControl ToolCapability = "browser_control"
	CapabilityHTTPTesting    ToolCapability = "http_testing"
	CapabilityNetworkScan    ToolCapability = "network_scan"
	CapabilityCodeAnalysis   ToolCapability = "code_analysis"
)

// ToolRequest represents a request to an MCP tool
type ToolRequest struct {
	Tool       string                 `json:"tool"`
	Parameters map[string]interface{} `json:"parameters"`
	Timeout    int                    `json:"timeout"`
}

// ToolResponse represents a response from an MCP tool
type ToolResponse struct {
	Success  bool                   `json:"success"`
	Data     map[string]interface{} `json:"data"`
	Error    string                 `json:"error,omitempty"`
	Metadata map[string]interface{} `json:"metadata,omitempty"`
}

// MCPClient defines the interface for MCP tool interaction
type MCPClient interface {
	// Execute runs a tool with given parameters
	Execute(ctx context.Context, req *ToolRequest) (*ToolResponse, error)

	// ListTools returns available tools
	ListTools(ctx context.Context) ([]string, error)

	// GetCapabilities returns what this client can do
	GetCapabilities() []ToolCapability

	// Name returns the client identifier
	Name() string

	// Health checks if the MCP server is reachable
	Health(ctx context.Context) error
}

// ClientManager orchestrates multiple MCP clients
type ClientManager struct {
	clients map[string]MCPClient
}

// NewClientManager creates a new MCP client manager
func NewClientManager() *ClientManager {
	return &ClientManager{
		clients: make(map[string]MCPClient),
	}
}

// Register adds an MCP client
func (m *ClientManager) Register(name string, client MCPClient) {
	m.clients[name] = client
}

// GetClient retrieves a client by name
func (m *ClientManager) GetClient(name string) (MCPClient, error) {
	client, exists := m.clients[name]
	if !exists {
		return nil, fmt.Errorf("MCP client not found: %s", name)
	}
	return client, nil
}

// ExecuteTool routes a tool request to the appropriate client
func (m *ClientManager) ExecuteTool(ctx context.Context, clientName string, req *ToolRequest) (*ToolResponse, error) {
	client, err := m.GetClient(clientName)
	if err != nil {
		return nil, err
	}
	return client.Execute(ctx, req)
}

// HealthCheckAll checks all registered clients
func (m *ClientManager) HealthCheckAll(ctx context.Context) map[string]error {
	results := make(map[string]error)
	for name, client := range m.clients {
		results[name] = client.Health(ctx)
	}
	return results
}
