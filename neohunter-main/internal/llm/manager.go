package llm

import (
    "context"
    "fmt"
    "sync"
)

// Manager orchestrates multiple LLM providers
type Manager struct {
    providers map[string]Provider
    mu        sync.RWMutex
    config    *Config
}

// Config defines LLM manager configuration
type Config struct {
    DefaultProvider string                            `yaml:"default_provider"`
    Providers       map[string]map[string]interface{} `yaml:"providers"`
    Strategy        string                            `yaml:"strategy"` // "single", "hybrid", "fallback"
    Routing         map[CognitiveMode]string          `yaml:"routing"`  // Mode -> Provider mapping
}

func NewManager(config *Config) (*Manager, error) {
    m := &Manager{
        providers: make(map[string]Provider),
        config:    config,
    }

    // Initialize providers
    for name, providerConfig := range config.Providers {
        provider, err := m.createProvider(name, providerConfig)
        if err != nil {
            return nil, fmt.Errorf("failed to create provider %s: %w", name, err)
        }
        m.providers[name] = provider
    }

    return m, nil
}

func (m *Manager) createProvider(name string, config map[string]interface{}) (Provider, error) {
    switch name {
    case "anthropic":
        apiKey, ok := config["api_key"].(string)
        if !ok {
            return nil, fmt.Errorf("anthropic: missing api_key")
        }
        return NewAnthropicProvider(apiKey), nil

    case "ollama":
        baseURL, _ := config["base_url"].(string)
        return NewOllamaProvider(baseURL), nil

    default:
        return nil, fmt.Errorf("unknown provider: %s", name)
    }
}

func (m *Manager) Complete(ctx context.Context, req *CompletionRequest) (*CompletionResponse, error) {
    provider := m.selectProvider(req.CognitiveMode)
    return provider.Complete(ctx, req)
}

// Stream sends a streaming completion request
func (m *Manager) Stream(ctx context.Context, req *CompletionRequest) (<-chan StreamChunk, error) {
    provider := m.selectProvider(req.CognitiveMode)
    return provider.Stream(ctx, req)
}

// selectProvider chooses the best provider for a cognitive mode
func (m *Manager) selectProvider(mode CognitiveMode) Provider {
    m.mu.RLock()
    defer m.mu.RUnlock()

    // Strategy 1: Mode-specific routing
    if m.config.Strategy == "hybrid" && m.config.Routing != nil {
        if providerName, ok := m.config.Routing[mode]; ok {
            if provider, exists := m.providers[providerName]; exists {
                return provider
            }
        }
    }

    // Strategy 2: Fallback to default provider
    if provider, exists := m.providers[m.config.DefaultProvider]; exists {
        return provider
    }

    // Strategy 3: Return first available provider
    for _, provider := range m.providers {
        return provider
    }

    panic("no LLM providers available")
}

// GetProvider returns a specific provider by name
func (m *Manager) GetProvider(name string) (Provider, bool) {
    m.mu.RLock()
    defer m.mu.RUnlock()
    provider, exists := m.providers[name]
    return provider, exists
}

// HealthCheck verifies all providers are accessible
func (m *Manager) HealthCheck(ctx context.Context) map[string]error {
    m.mu.RLock()
    defer m.mu.RUnlock()

    results := make(map[string]error)
    for name, provider := range m.providers {
        results[name] = provider.Health(ctx)
    }
    return results
}

// ListProviders returns names of all configured providers
func (m *Manager) ListProviders() []string {
    m.mu.RLock()
    defer m.mu.RUnlock()

    names := make([]string, 0, len(m.providers))
    for name := range m.providers {
        names = append(names, name)
    }
    return names
}
