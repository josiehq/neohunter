package core

import (
	"fmt"
	"log"
	"strings"
	"sync"
)

// SafetyConfig defines safety parameters
type SafetyConfig struct {
	AllowedScopes     []string `yaml:"allowed_scopes"`
	BlockedScopes     []string `yaml:"blocked_scopes"`
	MaxRequestsPerMin int      `yaml:"max_requests_per_min"`
	AllowDestructive  bool     `yaml:"allow_destructive"`
	RequireConfirm    bool     `yaml:"require_confirm"`
	AuditLogPath      string   `yaml:"audit_log_path"`
}

// SafetyGuardian enforces safety constraints
type SafetyGuardian struct {
	config         *SafetyConfig
	requestCounter map[string]int
	counterMu      sync.Mutex
	escalations    []Escalation
	escalationMu   sync.RWMutex
}

// Escalation represents a safety violation
type Escalation struct {
	Reason    string
	Target    string
	Action    string
	Timestamp int64
}

// NewSafetyGuardian creates a new safety guardian
func NewSafetyGuardian(config *SafetyConfig) (*SafetyGuardian, error) {
	if config == nil {
		config = &SafetyConfig{
			AllowedScopes:     []string{"localhost", "127.0.0.1", "*.example.com"},
			BlockedScopes:     []string{"*.gov", "*.mil", "*.edu"},
			MaxRequestsPerMin: 60,
			AllowDestructive:  false,
			RequireConfirm:    true,
		}
	}

	sg := &SafetyGuardian{
		config:         config,
		requestCounter: make(map[string]int),
		escalations:    make([]Escalation, 0),
	}

	log.Println("🛡️  SafetyGuardian initialized")
	return sg, nil
}

// ValidateScope checks if target is within allowed scope
func (sg *SafetyGuardian) ValidateScope(target string) error {
	target = strings.ToLower(target)

	// Check blocked scopes first
	for _, blocked := range sg.config.BlockedScopes {
		if matchesPattern(target, blocked) {
			sg.recordEscalation("Blocked scope violation", target, "scope_check")
			return fmt.Errorf("target matches blocked scope: %s", blocked)
		}
	}

	// Check allowed scopes
	for _, allowed := range sg.config.AllowedScopes {
		if matchesPattern(target, allowed) {
			return nil
		}
	}

	sg.recordEscalation("Target not in allowed scope", target, "scope_check")
	return fmt.Errorf("target not in allowed scope: %s", target)
}

// AllowExploitation checks if exploitation is permitted
func (sg *SafetyGuardian) AllowExploitation(target string) bool {
	if !sg.config.AllowDestructive {
		log.Printf("🛡️  Exploitation blocked: destructive mode disabled")
		sg.recordEscalation("Exploitation attempted with destructive mode disabled", target, "exploit_check")
		return false
	}

	// Always require confirmation for exploitation
	if sg.config.RequireConfirm {
		log.Printf("🛡️  Exploitation requires manual confirmation for: %s", target)
		return false
	}

	return true
}

// RecordRequest tracks request for rate limiting
func (sg *SafetyGuardian) RecordRequest(target string) error {
	sg.counterMu.Lock()
	defer sg.counterMu.Unlock()

	count := sg.requestCounter[target]
	count++

	if count > sg.config.MaxRequestsPerMin {
		sg.recordEscalation("Rate limit exceeded", target, "rate_limit")
		return fmt.Errorf("rate limit exceeded for target: %s", target)
	}

	sg.requestCounter[target] = count
	return nil
}

// ResetRequestCounter clears rate limit counters
func (sg *SafetyGuardian) ResetRequestCounter() {
	sg.counterMu.Lock()
	defer sg.counterMu.Unlock()
	sg.requestCounter = make(map[string]int)
}

// recordEscalation logs a safety escalation
func (sg *SafetyGuardian) recordEscalation(reason, target, action string) {
	sg.escalationMu.Lock()
	defer sg.escalationMu.Unlock()

	escalation := Escalation{
		Reason:    reason,
		Target:    target,
		Action:    action,
		Timestamp: time.Now().Unix(),
	}

	sg.escalations = append(sg.escalations, escalation)
	log.Printf("🚨 ESCALATION: %s (target: %s)", reason, target)
}

// GetEscalations returns all escalations
func (sg *SafetyGuardian) GetEscalations() []Escalation {
	sg.escalationMu.RLock()
	defer sg.escalationMu.RUnlock()
	return sg.escalations
}

// matchesPattern checks if target matches pattern (supports wildcards)
func matchesPattern(target, pattern string) bool {
	pattern = strings.ReplaceAll(pattern, "*", "")
	return strings.Contains(target, pattern)
}
