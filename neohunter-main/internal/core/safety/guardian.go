package safety

import (
	"context"
	"fmt"
	"log"
	"regexp"
	"sort"
	"strings"
	"time"

	"neohunter/internal/core"
)

// SafetyConfig represents configuration for the safety guardian
type SafetyConfig struct {
	// Scope validation
	AllowedDomains    []string `json:"allowed_domains"`    // Whitelist of allowed domains
	BlockedDomains    []string `json:"blocked_domains"`    // Blacklist of domains
	AllowedIPRanges   []string `json:"allowed_ip_ranges"`  // Whitelist of IP ranges
	BlockedIPRanges   []string `json:"blocked_ip_ranges"`  // Blacklist of IP ranges
	
	// Risk assessment thresholds
	MaxRequestsPerHour    int     `json:"max_requests_per_hour"`    // Rate limiting
	HighRiskThreshold     float64 `json:"high_risk_threshold"`      // Risk score for escalation
	CriticalRiskThreshold float64 `json:"critical_risk_threshold"`  // Risk score for immediate stop
	
	// Safety features
	RequireApproval    bool `json:"require_approval"`    // Require user approval for high-risk actions
	EnableKillSwitch   bool `json:"enable_kill_switch"` // Enable emergency stop
	EnableAuditLog     bool `json:"enable_audit_log"`   // Enable comprehensive audit logging
	
	// Timeout settings
	ApprovalTimeout time.Duration `json:"approval_timeout"` // How long to wait for approval
}

// SafetyGuardian manages safety validation and risk assessment
type SafetyGuardian struct {
	config SafetyConfig
	// Rate limiting
	requestCounts    map[string]int // IP/domain -> request count
	requestTimestamps []time.Time   // Recent request timestamps
	// Audit log
	auditLog []AuditEntry
	// Kill switch state
	killSwitchActive bool
	killSwitchReason string
	killSwitchTime   time.Time
}

// AuditEntry represents a safety audit log entry
type AuditEntry struct {
	Timestamp    time.Time         `json:"timestamp"`    // When the action occurred
	Action       string            `json:"action"`       // What action was taken
	Target       string            `json:"target"`       // Target of the action
	RiskLevel    core.SafetyRiskLevel `json:"risk_level"` // Assessed risk level
	Decision     string            `json:"decision"`     // Decision made (allowed/blocked/escalated)
	Reason       string            `json:"reason"`       // Reason for the decision
	SessionID    string            `json:"session_id"`   // Session identifier
	Persona      core.Persona      `json:"persona"`      // Active persona
	CognitiveMode core.CognitiveMode `json:"cognitive_mode"` // Current cognitive mode
}

// NewSafetyGuardian creates a new safety guardian with the given configuration
func NewSafetyGuardian(config SafetyConfig) *SafetyGuardian {
	return &SafetyGuardian{
		config:         config,
		requestCounts:  make(map[string]int),
		auditLog:       make([]AuditEntry, 0),
		killSwitchActive: false,
	}
}

// ValidateScope validates that a target is within authorized scope
func (g *SafetyGuardian) ValidateScope(target string) error {
	if target == "" {
		return g.createError("empty target", "Target cannot be empty", core.SafetyLow)
	}

	target = strings.TrimSpace(target)
	
	// Check kill switch first
	if g.killSwitchActive {
		return g.createError("kill_switch_active", 
			fmt.Sprintf("Kill switch is active: %s", g.killSwitchReason), 
			core.SafetyCritical)
	}

	// Parse and validate target
	if isIPAddress(target) {
		return g.validateIPScope(target)
	} else {
		return g.validateDomainScope(target)
	}
}

// validateDomainScope validates domain-based targets
func (g *SafetyGuardian) validateDomainScope(domain string) error {
	// Check blocked domains first (deny list takes precedence)
	for _, blocked := range g.config.BlockedDomains {
		if matchesDomain(domain, blocked) {
			return g.createError("domain_blocked", 
				fmt.Sprintf("Domain %s matches blocked pattern %s", domain, blocked), 
				core.SafetyHigh)
		}
	}

	// Check if domain is in allowed list
	if len(g.config.AllowedDomains) > 0 {
		allowed := false
		for _, allowed := range g.config.AllowedDomains {
			if matchesDomain(domain, allowed) {
				allowed = true
				break
			}
		}
		if !allowed {
			return g.createError("domain_not_allowed", 
				fmt.Sprintf("Domain %s is not in allowed scope", domain), 
				core.SafetyMedium)
		}
	}

	return nil
}

// validateIPScope validates IP address targets
func (g *SafetyGuardian) validateIPScope(ip string) error {
	// Check blocked IP ranges first
	for _, blocked := range g.config.BlockedIPRanges {
		if matchesIPRange(ip, blocked) {
			return g.createError("ip_blocked", 
				fmt.Sprintf("IP %s matches blocked range %s", ip, blocked), 
				core.SafetyHigh)
		}
	}

	// Check if IP is in allowed ranges
	if len(g.config.AllowedIPRanges) > 0 {
		allowed := false
		for _, allowed := range g.config.AllowedIPRanges {
			if matchesIPRange(ip, allowed) {
				allowed = true
				break
			}
		}
		if !allowed {
			return g.createError("ip_not_allowed", 
				fmt.Sprintf("IP %s is not in allowed scope", ip), 
				core.SafetyMedium)
		}
	}

	return nil
}

// AssessRisk assesses the risk level of a kinetic intent
func (g *SafetyGuardian) AssessRisk(intent core.KineticIntent) core.SafetyRiskLevel {
	score := 0.0
	
	// Tool-based risk assessment
	highRiskTools := map[string]float64{
		"sqlmap": 0.8,
		"nikto": 0.7,
		"nmap": 0.6,
		"dirb": 0.5,
		"gobuster": 0.5,
		"metasploit": 0.9,
		"burpsuite": 0.7,
		"zap": 0.6,
		"exploit": 0.9,
		"payload": 0.8,
	}
	
	for _, tool := range intent.Tools {
		if risk, exists := highRiskTools[strings.ToLower(tool)]; exists {
			score += risk
		}
	}

	// Action-based risk assessment
	highRiskActions := map[string]float64{
		"exploit": 0.9,
		"inject": 0.8,
		"bypass": 0.8,
		"upload": 0.7,
		"execute": 0.8,
		"modify": 0.6,
		"delete": 0.7,
		"escalate": 0.8,
	}
	
	if risk, exists := highRiskActions[strings.ToLower(intent.Action)]; exists {
		score += risk
	}

	// Target-based risk assessment
	if isHighRiskTarget(intent.Target) {
		score += 0.3
	}

	// Scale down if justification is strong
	if intent.Justification != "" {
		score *= 0.8
	}

	// Convert score to risk level
	if score >= g.config.CriticalRiskThreshold {
		return core.SafetyCritical
	} else if score >= g.config.HighRiskThreshold {
		return core.SafetyHigh
	} else if score >= 0.3 {
		return core.SafetyMedium
	} else {
		return core.SafetyLow
	}
}

// ShouldEscalate determines if an SLO should be escalated for user approval
func (g *SafetyGuardian) ShouldEscalate(slo *core.StandardizedLogicObject) bool {
	// Always escalate critical risks
	if slo.Intent.RiskLevel == core.SafetyCritical {
		return true
	}

	// Check if user approval is required for high risks
	if slo.Intent.RiskLevel == core.SafetyHigh && g.config.RequireApproval {
		return true
	}

	// Check rate limiting
	if g.isRateLimited(slo.Intent.Target) {
		return true
	}

	return false
}

// ActivateKillSwitch activates the emergency stop mechanism
func (g *SafetyGuardian) ActivateKillSwitch(reason string) {
	g.killSwitchActive = true
	g.killSwitchReason = reason
	g.killSwitchTime = time.Now()
	
	log.Printf("🚨 KILL SWITCH ACTIVATED: %s", reason)
	
	if g.config.EnableAuditLog {
		g.addAuditEntry(AuditEntry{
			Timestamp: g.killSwitchTime,
			Action:    "KILL_SWITCH_ACTIVATED",
			Target:    "system",
			RiskLevel: core.SafetyCritical,
			Decision:  "ACTIVATED",
			Reason:    reason,
			SessionID: "system",
		})
	}
}

// DeactivateKillSwitch deactivates the emergency stop
func (g *SafetyGuardian) DeactivateKillSwitch() {
	g.killSwitchActive = false
	g.killSwitchReason = ""
	g.killSwitchTime = time.Time{}
	
	log.Printf("🛡️ KILL SWITCH DEACTIVATED")
	
	if g.config.EnableAuditLog {
		g.addAuditEntry(AuditEntry{
			Timestamp: time.Now(),
			Action:    "KILL_SWITCH_DEACTIVATED",
			Target:    "system",
			RiskLevel: core.SafetyLow,
			Decision:  "DEACTIVATED",
			Reason:    "Manual deactivation",
			SessionID: "system",
		})
	}
}

// IsKillSwitchActive returns true if the kill switch is active
func (g *SafetyGuardian) IsKillSwitchActive() bool {
	return g.killSwitchActive
}

// GetKillSwitchStatus returns the current kill switch status
func (g *SafetyGuardian) GetKillSwitchStatus() map[string]interface{} {
	return map[string]interface{}{
		"active":    g.killSwitchActive,
		"reason":    g.killSwitchReason,
		"activated": g.killSwitchTime.Format(time.RFC3339),
		"duration":  time.Since(g.killSwitchTime).String(),
	}
}

// CheckRateLimit checks if the target has exceeded rate limits
func (g *SafetyGuardian) CheckRateLimit(target string) (bool, error) {
	if g.isRateLimited(target) {
		return true, g.createError("rate_limited", 
			fmt.Sprintf("Rate limit exceeded for target %s", target), 
			core.SafetyMedium)
	}
	return false, nil
}

// GetAuditLog returns the safety audit log
func (g *SafetyGuardian) GetAuditLog() []AuditEntry {
	return g.auditLog
}

// GetSafetyStats returns safety-related statistics
func (g *SafetyGuardian) GetSafetyStats() map[string]interface{} {
	now := time.Now()
	lastHour := now.Add(-time.Hour)
	
	// Count recent actions
	recentActions := 0
	for _, entry := range g.auditLog {
		if entry.Timestamp.After(lastHour) {
			recentActions++
		}
	}
	
	// Count by risk level
	riskCounts := make(map[string]int)
	for _, entry := range g.auditLog {
		riskCounts[string(entry.RiskLevel)]++
	}
	
	return map[string]interface{}{
		"kill_switch_active":  g.killSwitchActive,
		"kill_switch_reason":  g.killSwitchReason,
		"total_audit_entries": len(g.auditLog),
		"recent_actions":      recentActions,
		"risk_level_counts":   riskCounts,
		"rate_limited_targets": len(g.requestCounts),
		"config":              g.config,
	}
}

// Private helper methods

func (g *SafetyGuardian) createError(code, reason string, riskLevel core.SafetyRiskLevel) error {
	// Add to audit log if enabled
	if g.config.EnableAuditLog {
		g.addAuditEntry(AuditEntry{
			Timestamp: time.Now(),
			Action:    "VALIDATION_FAILED",
			Target:    "validation",
			RiskLevel: riskLevel,
			Decision:  "BLOCKED",
			Reason:    fmt.Sprintf("%s: %s", code, reason),
			SessionID: "validation",
		})
	}
	
	return &SafetyError{
		Code:   code,
		Reason: reason,
		Risk:   riskLevel,
	}
}

func (g *SafetyGuardian) addAuditEntry(entry AuditEntry) {
	g.auditLog = append(g.auditLog, entry)
	
	// Keep audit log bounded (last 10,000 entries)
	if len(g.auditLog) > 10000 {
		g.auditLog = g.auditLog[5000:]
	}
}

func (g *SafetyGuardian) isRateLimited(target string) bool {
	now := time.Now()
	oneHourAgo := now.Add(-time.Hour)
	
	// Count requests in the last hour
	recentRequests := 0
	for i := len(g.requestTimestamps) - 1; i >= 0; i-- {
		if g.requestTimestamps[i].Before(oneHourAgo) {
			break
		}
		recentRequests++
	}
	
	return recentRequests >= g.config.MaxRequestsPerHour
}

// matchesDomain checks if a domain matches a pattern
func matchesDomain(domain, pattern string) bool {
	domain = strings.ToLower(strings.TrimSpace(domain))
	pattern = strings.ToLower(strings.TrimSpace(pattern))
	
	// Exact match
	if domain == pattern {
		return true
	}
	
	// Subdomain match (e.g., *.example.com matches sub.example.com)
	if strings.HasPrefix(pattern, "*.") {
		baseDomain := pattern[2:]
		return strings.HasSuffix(domain, "."+baseDomain) || domain == baseDomain
	}
	
	// Regex match for complex patterns
	if strings.Contains(pattern, "*") || strings.Contains(pattern, "?") {
		regex := regexp.QuoteMeta(pattern)
		regex = strings.ReplaceAll(regex, "\\*", ".*")
		regex = strings.ReplaceAll(regex, "\\?", ".")
		
		matched, _ := regexp.MatchString("^"+regex+"$", domain)
		return matched
	}
	
	return false
}

// matchesIPRange checks if an IP is in a range (simplified implementation)
func matchesIPRange(ip, rangeStr string) bool {
	// This is a simplified implementation
	// In production, you'd want to use proper IP range parsing
	if ip == rangeStr {
		return true
	}
	
	// Handle CIDR notation (basic support)
	if strings.Contains(rangeStr, "/") {
		// Basic CIDR matching - simplified
		return strings.HasPrefix(ip, rangeStr[:strings.LastIndex(rangeStr, "/")]+".")
	}
	
	return false
}

// isIPAddress checks if a string is an IP address
func isIPAddress(s string) bool {
	parts := strings.Split(s, ".")
	if len(parts) != 4 {
		return false
	}
	
	for _, part := range parts {
		if len(part) == 0 {
			return false
		}
		for _, c := range part {
			if c < '0' || c > '9' {
				return false
			}
		}
	}
	
	return true
}

// isHighRiskTarget determines if a target is inherently high-risk
func isHighRiskTarget(target string) bool {
	highRiskIndicators := []string{
		"admin",
		"api",
		"login",
		"auth",
		"dashboard",
		"console",
		"management",
		"config",
		"secret",
		"private",
		"internal",
	}
	
	target = strings.ToLower(target)
	for _, indicator := range highRiskIndicators {
		if strings.Contains(target, indicator) {
			return true
		}
	}
	
	return false
}

// SafetyError represents a safety validation error
type SafetyError struct {
	Code   string                 `json:"code"`
	Reason string                 `json:"reason"`
	Risk   core.SafetyRiskLevel   `json:"risk"`
}

func (e *SafetyError) Error() string {
	return fmt.Sprintf("Safety validation failed (%s): %s", e.Code, e.Reason)
}

// GetSafetyErrorCode returns the error code
func (e *SafetyError) GetSafetyErrorCode() string {
	return e.Code
}

// GetRiskLevel returns the risk level of this error
func (e *SafetyError) GetRiskLevel() core.SafetyRiskLevel {
	return e.Risk
}

// DefaultSafetyConfig returns a safe default configuration
func DefaultSafetyConfig() SafetyConfig {
	return SafetyConfig{
		AllowedDomains: []string{
			"*.example.com",
			"test.example.com",
			"demo.local",
		},
		BlockedDomains: []string{
			"*.gov",
			"*.edu",
			"*.mil",
			"localhost",
			"127.0.0.1",
		},
		AllowedIPRanges: []string{
			"192.168.1.0/24",
			"10.0.0.0/8",
		},
		BlockedIPRanges: []string{
			"8.8.8.8",
			"1.1.1.1",
		},
		MaxRequestsPerHour:    1000,
		HighRiskThreshold:     0.6,
		CriticalRiskThreshold: 0.8,
		RequireApproval:       true,
		EnableKillSwitch:      true,
		EnableAuditLog:        true,
		ApprovalTimeout:       30 * time.Second,
	}
}
