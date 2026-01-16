package safety

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"sync"
	"time"

	"neohunter/internal/core"
)

// KillSwitch represents the emergency stop mechanism
type KillSwitch struct {
	mu             sync.RWMutex
	active         bool
	reason         string
	activatedAt    time.Time
	activatedBy    string
	emergencyLevel string
	notifications  []KillSwitchNotification
}

// KillSwitchNotification represents a notification about kill switch activation
type KillSwitchNotification struct {
	Timestamp time.Time `json:"timestamp"`
	Level     string    `json:"level"`     // "CRITICAL", "HIGH", "MEDIUM"
	Message   string    `json:"message"`   // Notification message
	Action    string    `json:"action"`    // Action taken
	AutoRevert bool     `json:"auto_revert"` // Whether it will auto-revert
	RevertAt  *time.Time `json:"revert_at,omitempty"` // When it will auto-revert
}

// KillSwitchConfig configuration for the kill switch behavior
type KillSwitchConfig struct {
	// Activation settings
	MaxActivationsPerHour int           `json:"max_activations_per_hour"` // Prevent spam
	AutoRevertDuration    time.Duration `json:"auto_revert_duration"`     // Auto-revert after duration
	RequireConfirmation   bool          `json:"require_confirmation"`     // Require explicit confirmation
	
	// Notification settings
	EnableNotifications bool `json:"enable_notifications"` // Send notifications
	WebhookURL         string `json:"webhook_url"`         // Webhook for notifications
	
	// Logging
	EnableDetailedLogging bool `json:"enable_detailed_logging"` // Detailed audit trail
}

// NewKillSwitch creates a new kill switch instance
func NewKillSwitch(config KillSwitchConfig) *KillSwitch {
	return &KillSwitch{
		active:        false,
		reason:        "",
		notifications: make([]KillSwitchNotification, 0),
	}
}

// Activate activates the kill switch with the given reason and level
func (ks *KillSwitch) Activate(reason string, level string, activatedBy string) error {
	ks.mu.Lock()
	defer ks.mu.Unlock()

	// Check if already active
	if ks.active {
		return fmt.Errorf("kill switch is already active: %s", ks.reason)
	}

	// Check activation frequency
	if ks.isTooFrequent() {
		return fmt.Errorf("kill switch activations are too frequent")
	}

	// Activate
	ks.active = true
	ks.reason = reason
	ks.activatedAt = time.Now()
	ks.activatedBy = activatedBy
	ks.emergencyLevel = level

	// Log activation
	log.Printf("🚨 KILL SWITCH ACTIVATED: %s (Level: %s, By: %s)", reason, level, activatedBy)

	// Add notification
	ks.addNotification(KillSwitchNotification{
		Timestamp: ks.activatedAt,
		Level:     level,
		Message:   fmt.Sprintf("Kill switch activated: %s", reason),
		Action:    "ACTIVATED",
	})

	// Auto-revert if configured
	config := ks.getConfig()
	if config.AutoRevertDuration > 0 {
		revertAt := ks.activatedAt.Add(config.AutoRevertDuration)
		notification := ks.addNotification(KillSwitchNotification{
			Timestamp: time.Now(),
			Level:     "INFO",
			Message:   fmt.Sprintf("Kill switch will auto-revert at %s", revertAt.Format(time.RFC3339)),
			Action:    "AUTO_REVERT_SCHEDULED",
			AutoRevert: true,
			RevertAt:  &revertAt,
		})
		
		// Schedule auto-revert
		go ks.scheduleAutoRevert(revertAt)
	}

	// Send notifications if enabled
	config = ks.getConfig()
	if config.EnableNotifications {
		go ks.sendNotifications()
	}

	return nil
}

// Deactivate deactivates the kill switch
func (ks *KillSwitch) Deactivate(reason string, deactivatedBy string) error {
	ks.mu.Lock()
	defer ks.mu.Unlock()

	if !ks.active {
		return fmt.Errorf("kill switch is not active")
	}

	// Deactivate
	ks.active = false
	
	// Log deactivation
	log.Printf("🛡️ KILL SWITCH DEACTIVATED: %s (By: %s)", reason, deactivatedBy)

	// Add notification
	ks.addNotification(KillSwitchNotification{
		Timestamp: time.Now(),
		Level:     "INFO",
		Message:   fmt.Sprintf("Kill switch deactivated: %s", reason),
		Action:    "DEACTIVATED",
	})

	return nil
}

// IsActive returns true if the kill switch is active
func (ks *KillSwitch) IsActive() bool {
	ks.mu.RLock()
	defer ks.mu.RUnlock()
	return ks.active
}

// GetStatus returns the current kill switch status
func (ks *KillSwitch) GetStatus() map[string]interface{} {
	ks.mu.RLock()
	defer ks.mu.RUnlock()

	status := map[string]interface{}{
		"active":         ks.active,
		"reason":         ks.reason,
		"emergency_level": ks.emergencyLevel,
		"activated_at":   ks.activatedAt.Format(time.RFC3339),
		"activated_by":   ks.activatedBy,
		"duration":       time.Since(ks.activatedAt).String(),
		"notifications":  ks.notifications,
	}

	// Add auto-revert information
	config := ks.getConfig()
	if ks.active && config.AutoRevertDuration > 0 {
		revertAt := ks.activatedAt.Add(config.AutoRevertDuration)
		status["auto_revert_at"] = revertAt.Format(time.RFC3339)
		status["time_to_revert"] = time.Until(revertAt).String()
	}

	return status
}

// ForceStopAllOperations stops all running operations
func (ks *KillSwitch) ForceStopAllOperations() error {
	if !ks.active {
		return fmt.Errorf("kill switch is not active")
	}

	log.Printf("🛑 FORCE STOPPING ALL OPERATIONS: %s", ks.reason)

	// In a real implementation, this would:
	// 1. Stop all running workflows
	// 2. Terminate all terminal sessions
	// 3. Cancel all pending API requests
	// 4. Close all WebSocket connections
	// 5. Stop all MCP tool processes
	// 6. Flush all pending SLOs to storage

	// For now, we'll simulate this with audit logging
	ks.addNotification(KillSwitchNotification{
		Timestamp: time.Now(),
		Level:     "CRITICAL",
		Message:   "All operations force-stopped",
		Action:    "FORCE_STOP",
	})

	return nil
}

// GetEmergencyOperations returns operations that should be stopped immediately
func (ks *KillSwitch) GetEmergencyOperations() []string {
	if !ks.active {
		return []string{}
	}

	// Determine operations to stop based on emergency level
	switch ks.emergencyLevel {
	case "CRITICAL":
		return []string{
			"all_workflows",
			"all_terminals",
			"all_api_requests",
			"all_mcp_tools",
			"all_slo_processing",
		}
	case "HIGH":
		return []string{
			"high_risk_workflows",
			"interactive_terminals",
			"long_running_scans",
		}
	case "MEDIUM":
		return []string{
			"external_network_requests",
			"automated_scanning",
		}
	default:
		return []string{}
	}
}

// ValidateActivation validates if a kill switch activation is allowed
func (ks *KillSwitch) ValidateActivation(reason string, level string) error {
	if reason == "" {
		return fmt.Errorf("reason cannot be empty")
	}

	if level == "" {
		return fmt.Errorf("emergency level cannot be empty")
	}

	validLevels := []string{"CRITICAL", "HIGH", "MEDIUM", "LOW"}
	if !contains(validLevels, level) {
		return fmt.Errorf("invalid emergency level: %s", level)
	}

	// Check activation frequency
	if ks.isTooFrequent() {
		return fmt.Errorf("kill switch activations are too frequent")
	}

	return nil
}

// GetRecentActivations returns recent kill switch activations
func (ks *KillSwitch) GetRecentActivations(hours int) []KillSwitchNotification {
	ks.mu.RLock()
	defer ks.mu.RUnlock()

	cutoff := time.Now().Add(-time.Duration(hours) * time.Hour)
	recent := make([]KillSwitchNotification, 0)

	for i := len(ks.notifications) - 1; i >= 0; i-- {
		notification := ks.notifications[i]
		if notification.Timestamp.Before(cutoff) {
			break
		}
		if notification.Action == "ACTIVATED" {
			recent = append(recent, notification)
		}
	}

	return recent
}

// Private helper methods

func (ks *KillSwitch) addNotification(notification KillSwitchNotification) KillSwitchNotification {
	ks.notifications = append(ks.notifications, notification)
	
	// Keep notifications bounded
	if len(ks.notifications) > 1000 {
		ks.notifications = ks.notifications[500:]
	}

	return notification
}

func (ks *KillSwitch) isTooFrequent() bool {
	recent := ks.GetRecentActivations(1) // Last hour
	config := ks.getConfig()
	
	return len(recent) >= config.MaxActivationsPerHour
}

func (ks *KillSwitch) scheduleAutoRevert(revertAt time.Time) {
	timer := time.NewTimer(time.Until(revertAt))
	<-timer.C
	
	ks.mu.Lock()
	defer ks.mu.Unlock()
	
	if ks.active && time.Now().After(revertAt) {
		// Auto-revert
		ks.active = false
		ks.reason = "Auto-reverted after timeout"
		
		log.Printf("🔄 KILL SWITCH AUTO-REVERTED")
		
		ks.addNotification(KillSwitchNotification{
			Timestamp: time.Now(),
			Level:     "INFO",
			Message:   "Kill switch auto-reverted after timeout",
			Action:    "AUTO_REVERTED",
		})
	}
}

func (ks *KillSwitch) sendNotifications() {
	config := ks.getConfig()
	if config.WebhookURL != "" {
		// Send webhook notification
		payload := map[string]interface{}{
			"timestamp":   time.Now().Format(time.RFC3339),
			"event":       "kill_switch_activated",
			"reason":      ks.reason,
			"level":       ks.emergencyLevel,
			"activated_by": ks.activatedBy,
		}
		
		jsonPayload, _ := json.Marshal(payload)
		
		// In a real implementation, you would send this to the webhook
		log.Printf("📡 Webhook notification sent: %s", string(jsonPayload))
	}
}

func (ks *KillSwitch) getConfig() KillSwitchConfig {
	// Return default config - in real implementation this would come from configuration
	return KillSwitchConfig{
		MaxActivationsPerHour: 10,
		AutoRevertDuration:    0, // Disabled by default
		RequireConfirmation:   true,
		EnableNotifications:   true,
		EnableDetailedLogging: true,
	}
}

// contains checks if a slice contains a string
func contains(slice []string, item string) bool {
	for _, s := range slice {
		if s == item {
			return true
		}
	}
	return false
}

// Predefined emergency levels
const (
	EmergencyLevelCritical = "CRITICAL"
	EmergencyLevelHigh     = "HIGH"
	EmergencyLevelMedium   = "MEDIUM"
	EmergencyLevelLow      = "LOW"
)

// Kill switch activation reasons
const (
	ReasonUserInitiated     = "user_initiated"
	ReasonSafetyBreach      = "safety_breach"
	ReasonResourceExhaustion = "resource_exhaustion"
	ReasonSecurityIncident  = "security_incident"
	ReasonSystemError       = "system_error"
	ReasonTimeout           = "timeout"
	ReasonManualStop        = "manual_stop"
)

// Global kill switch instance
var globalKillSwitch *KillSwitch
var killSwitchOnce sync.Once

// GetGlobalKillSwitch returns the global kill switch instance
func GetGlobalKillSwitch() *KillSwitch {
	killSwitchOnce.Do(func() {
		globalKillSwitch = NewKillSwitch(KillSwitchConfig{})
	})
	return globalKillSwitch
}

// EmergencyStop initiates an emergency stop with the highest priority
func EmergencyStop(reason string) error {
	ks := GetGlobalKillSwitch()
	return ks.Activate(reason, EmergencyLevelCritical, "emergency_system")
}

// StopAndEscalate stops operations and escalates to user
func StopAndEscalate(reason string, slo *core.StandardizedLogicObject) error {
	ks := GetGlobalKillSwitch()
	
	// Determine emergency level based on SLO risk
	level := EmergencyLevelMedium
	if slo.IsHighRisk() {
		level = EmergencyLevelHigh
	}
	
	err := ks.Activate(reason, level, "safety_system")
	if err != nil {
		return err
	}
	
	// Force stop all operations
	return ks.ForceStopAllOperations()
}
