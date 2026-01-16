package core

import (
	"encoding/json"
	"time"
	"github.com/google/uuid"
)

// NodeType represents the type of cognitive node
type NodeType string

const (
	NodeTypeObservation  NodeType = "OBSERVATION"
	NodeTypeHypothesis   NodeType = "HYPOTHESIS"
	NodeTypeDecision     NodeType = "DECISION"
	NodeTypeAction       NodeType = "ACTION"
	NodeTypeResult       NodeType = "RESULT"
	NodeTypeConclusion   NodeType = "CONCLUSION"
)

// CognitiveMode represents different thinking modes
type CognitiveMode string

const (
	ModeReconnaissance    CognitiveMode = "RECONNAISSANCE"
	ModeAnalysis          CognitiveMode = "ANALYSIS"
	ModeExploitation      CognitiveMode = "EXPLOITATION"
	ModeAssumptionMining  CognitiveMode = "ASSUMPTION_EXTRACTION"
	ModeInvariantGen      CognitiveMode = "INVARIANT_FORMALIZATION"
	ModeSemanticAnalysis  CognitiveMode = "RESPONSE_SEMANTICS"
)

// Persona represents different AI personas
type Persona string

const (
	PersonaRoark Persona = "ROARK" // Blueprint thinker
	PersonaJosie Persona = "JOSIE" // Cyber-kinetic attacker
)

// SafetyRiskLevel represents risk assessment levels
type SafetyRiskLevel string

const (
	SafetyLow    SafetyRiskLevel = "LOW"
	SafetyMedium SafetyRiskLevel = "MEDIUM"
	SafetyHigh   SafetyRiskLevel = "HIGH"
	SafetyCritical SafetyRiskLevel = "CRITICAL"
)

// KineticIntent represents the intent behind an action
type KineticIntent struct {
	Target       string            `json:"target"`       // Target URL/domain/IP
	Action       string            `json:"action"`       // Action to perform
	Tools        []string          `json:"tools"`        // Tools to use
	Scope        []string          `json:"scope"`        // Authorized scope
	RiskLevel    SafetyRiskLevel   `json:"risk_level"`   // Assessed risk
	Justification string           `json:"justification"` // Why this action
	Timestamp    time.Time         `json:"timestamp"`    // When intent was created
}

// SLOMeta contains metadata about the SLO
type SLOMeta struct {
	TurnID       int               `json:"turn_id"`       // Sequential turn number
	SessionID    string            `json:"session_id"`    // Session identifier
	Timestamp    time.Time         `json:"timestamp"`     // When created
	Persona      Persona           `json:"persona"`       // Active persona
	CognitiveMode CognitiveMode    `json:"cognitive_mode"` // Current thinking mode
	ParentID     *int              `json:"parent_id"`     // Parent SLO turn ID
	ChildrenIDs  []int             `json:"children_ids"`  // Child SLO turn IDs
	Tags         []string          `json:"tags"`          // Arbitrary tags
}

// LogicNode represents a single node in the reasoning graph
type LogicNode struct {
	Type        NodeType  `json:"type"`         // Node type (OBSERVATION, HYPOTHESIS, etc.)
	Label       string    `json:"label"`        // Short label
	Description string    `json:"description"`  // Detailed description
	Content     string    `json:"content"`      // Full content/data
	Confidence  float64   `json:"confidence"`   // Confidence level 0.0-1.0
	Evidence    []string  `json:"evidence"`     // Supporting evidence
	CreatedAt   time.Time `json:"created_at"`   // When created
}

// LogicTrace contains the reasoning trace
type LogicTrace struct {
	ParentTurnID *int     `json:"parent_turn_id"` // Parent turn ID
	EdgeType     string   `json:"edge_type"`      // Type of logical connection
	Reasoning    string   `json:"reasoning"`      // Explanation of connection
	Validation   bool     `json:"validation"`     // Whether trace is validated
	Timestamp    time.Time `json:"timestamp"`     // When traced
}

// StandardizedLogicObject represents a complete cognitive unit
type StandardizedLogicObject struct {
	Meta   SLOMeta        `json:"meta"`   // Metadata
	Node   LogicNode      `json:"node"`   // Logic content
	Trace  LogicTrace     `json:"trace"`  // Reasoning trace
	Intent KineticIntent  `json:"intent"` // Action intent
}

// NewStandardizedLogicObject creates a new SLO
func NewStandardizedLogicObject(meta SLOMeta, node LogicNode, trace LogicTrace, intent KineticIntent) *StandardizedLogicObject {
	return &StandardizedLogicObject{
		Meta:   meta,
		Node:   node,
		Trace:  trace,
		Intent: intent,
	}
}

// ValidateSLO validates a StandardizedLogicObject
func ValidateSLO(slo *StandardizedLogicObject) error {
	if slo == nil {
		return ErrInvalidSLO("SLO is nil")
	}

	if slo.Node.Label == "" {
		return ErrInvalidSLO("Node label is required")
	}

	if slo.Node.Type == "" {
		return ErrInvalidSLO("Node type is required")
	}

	if len(slo.Meta.Tags) > 20 {
		return ErrInvalidSLO("Too many tags (max 20)")
	}

	if slo.Node.Confidence < 0.0 || slo.Node.Confidence > 1.0 {
		return ErrInvalidSLO("Confidence must be between 0.0 and 1.0")
	}

	return nil
}

// SLOToJSON converts a SLO to JSON bytes
func SLOToJSON(slo *StandardizedLogicObject) ([]byte, error) {
	if slo == nil {
		return nil, ErrInvalidSLO("SLO is nil")
	}

	return json.MarshalIndent(slo, "", "  ")
}

// JSONToSLO converts JSON bytes to a SLO
func JSONToSLO(data []byte) (*StandardizedLogicObject, error) {
	var slo StandardizedLogicObject
	if err := json.Unmarshal(data, &slo); err != nil {
		return nil, ErrInvalidSLO("Invalid JSON: " + err.Error())
	}

	if err := ValidateSLO(&slo); err != nil {
		return nil, err
	}

	return &slo, nil
}

// CloneSLO creates a deep copy of a SLO
func CloneSLO(original *StandardizedLogicObject) *StandardizedLogicObject {
	if original == nil {
		return nil
	}

	// Deep copy the meta
	meta := original.Meta
	if original.Meta.ParentID != nil {
		parentID := *original.Meta.ParentID
		meta.ParentID = &parentID
	}
	
	// Deep copy children IDs
	childrenIDs := make([]int, len(original.Meta.ChildrenIDs))
	copy(childrenIDs, original.Meta.ChildrenIDs)
	meta.ChildrenIDs = childrenIDs

	// Deep copy tags
	tags := make([]string, len(original.Meta.Tags))
	copy(tags, original.Meta.Tags)
	meta.Tags = tags

	// Deep copy evidence
	evidence := make([]string, len(original.Node.Evidence))
	copy(evidence, original.Node.Evidence)

	// Deep copy tools from intent
	tools := make([]string, len(original.Intent.Tools))
	copy(tools, original.Intent.Tools)

	// Deep copy scope from intent
	scope := make([]string, len(original.Intent.Scope))
	copy(scope, original.Intent.Scope)

	return &StandardizedLogicObject{
		Meta: SLOMeta{
			TurnID:        meta.TurnID,
			SessionID:     meta.SessionID,
			Timestamp:     meta.Timestamp,
			Persona:       meta.Persona,
			CognitiveMode: meta.CognitiveMode,
			ParentID:      meta.ParentID,
			ChildrenIDs:   childrenIDs,
			Tags:          tags,
		},
		Node: LogicNode{
			Type:        original.Node.Type,
			Label:       original.Node.Label,
			Description: original.Node.Description,
			Content:     original.Node.Content,
			Confidence:  original.Node.Confidence,
			Evidence:    evidence,
			CreatedAt:   original.Node.CreatedAt,
		},
		Trace: LogicTrace{
			ParentTurnID: original.Trace.ParentTurnID,
			EdgeType:     original.Trace.EdgeType,
			Reasoning:    original.Trace.Reasoning,
			Validation:   original.Trace.Validation,
			Timestamp:    original.Trace.Timestamp,
		},
		Intent: KineticIntent{
			Target:       original.Intent.Target,
			Action:       original.Intent.Action,
			Tools:        tools,
			Scope:        scope,
			RiskLevel:    original.Intent.RiskLevel,
			Justification: original.Intent.Justification,
			Timestamp:    original.Intent.Timestamp,
		},
	}
}

// GetSLOID returns a unique identifier for the SLO
func (slo *StandardizedLogicObject) GetSLOID() string {
	return uuid.New().String()
}

// GetAge returns the age of the SLO
func (slo *StandardizedLogicObject) GetAge() time.Duration {
	return time.Since(slo.Meta.Timestamp)
}

// IsHighRisk returns true if the SLO represents a high-risk action
func (slo *StandardizedLogicObject) IsHighRisk() bool {
	return slo.Intent.RiskLevel == SafetyHigh || slo.Intent.RiskLevel == SafetyCritical
}

// HasChildren returns true if the SLO has child SLOs
func (slo *StandardizedLogicObject) HasChildren() bool {
	return len(slo.Meta.ChildrenIDs) > 0
}

// AddChild adds a child SLO ID to this SLO
func (slo *StandardizedLogicObject) AddChild(childID int) {
	// Check if child ID already exists
	for _, id := range slo.Meta.ChildrenIDs {
		if id == childID {
			return
		}
	}
	slo.Meta.ChildrenIDs = append(slo.Meta.ChildrenIDs, childID)
}

// SetParent sets the parent SLO ID for this SLO
func (slo *StandardizedLogicObject) SetParent(parentID int) {
	slo.Meta.ParentID = &parentID
}

// ErrInvalidSLO creates a standardized error for invalid SLOs
func ErrInvalidSLO(message string) error {
	return &InvalidSLOError{Message: message}
}

// InvalidSLOError represents an invalid SLO error
type InvalidSLOError struct {
	Message string
}

func (e *InvalidSLOError) Error() string {
	return "Invalid SLO: " + e.Message
}

// SLOCollection represents a collection of SLOs
type SLOCollection struct {
	SessionID string                     `json:"session_id"` // Session identifier
	SLOMap    map[int]*StandardizedLogicObject `json:"slo_map"`  // Map of turn ID to SLO
	Edges     []SLOEdge                  `json:"edges"`      // Connections between SLOs
	CreatedAt time.Time                  `json:"created_at"` // When collection was created
}

// SLOEdge represents a connection between two SLOs
type SLOEdge struct {
	From      int    `json:"from"`       // Source SLO turn ID
	To        int    `json:"to"`         // Target SLO turn ID
	EdgeType  string `json:"edge_type"`  // Type of connection
	Label     string `json:"label"`      // Edge label
	Weight    float64 `json:"weight"`    // Connection strength
}

// NewSLOCollection creates a new SLO collection
func NewSLOCollection(sessionID string) *SLOCollection {
	return &SLOCollection{
		SessionID: sessionID,
		SLOMap:    make(map[int]*StandardizedLogicObject),
		Edges:     make([]SLOEdge, 0),
		CreatedAt: time.Now(),
	}
}

// AddSLO adds a SLO to the collection
func (col *SLOCollection) AddSLO(slo *StandardizedLogicObject) error {
	if err := ValidateSLO(slo); err != nil {
		return err
	}

	col.SLOMap[slo.Meta.TurnID] = slo

	// Add edge to parent if exists
	if slo.Meta.ParentID != nil {
		edge := SLOEdge{
			From:     *slo.Meta.ParentID,
			To:       slo.Meta.TurnID,
			EdgeType: "DERIVES_FROM",
			Label:    "derived from",
			Weight:   1.0,
		}
		col.Edges = append(col.Edges, edge)
	}

	return nil
}

// GetSLO retrieves a SLO by turn ID
func (col *SLOCollection) GetSLO(turnID int) (*StandardizedLogicObject, bool) {
	slo, exists := col.SLOMap[turnID]
	return slo, exists
}

// GetAllSLOs returns all SLOs in the collection
func (col *SLOCollection) GetAllSLOs() []*StandardizedLogicObject {
	slos := make([]*StandardizedLogicObject, 0, len(col.SLOMap))
	for _, slo := range col.SLOMap {
		slos = append(slos, slo)
	}
	return slos
}

// GetRootSLOs returns SLOs without parents
func (col *SLOCollection) GetRootSLOs() []*StandardizedLogicObject {
	var roots []*StandardizedLogicObject
	for _, slo := range col.SLOMap {
		if slo.Meta.ParentID == nil {
			roots = append(roots, slo)
		}
	}
	return roots
}

// GetLeafSLOs returns SLOs without children
func (col *SLOCollection) GetLeafSLOs() []*StandardizedLogicObject {
	var leaves []*StandardizedLogicObject
	for _, slo := range col.SLOMap {
		if len(slo.Meta.ChildrenIDs) == 0 {
			leaves = append(leaves, slo)
		}
	}
	return leaves
}

// GetSLOCount returns the number of SLOs in the collection
func (col *SLOCollection) GetSLOCount() int {
	return len(col.SLOMap)
}

// GetSessionStats returns statistics about the SLO collection
func (col *SLOCollection) GetSessionStats() map[string]interface{} {
	stats := map[string]interface{}{
		"total_slos":     col.GetSLOCount(),
		"root_slos":      len(col.GetRootSLOs()),
		"leaf_slos":      len(col.GetLeafSLOs()),
		"edges":          len(col.Edges),
		"session_age":    time.Since(col.CreatedAt).String(),
		"created_at":     col.CreatedAt.Format(time.RFC3339),
	}

	// Count SLOs by type
	typeCounts := make(map[string]int)
	for _, slo := range col.SLOMap {
		typeCounts[string(slo.Node.Type)]++
	}
	stats["slo_types"] = typeCounts

	// Count SLOs by persona
	personaCounts := make(map[string]int)
	for _, slo := range col.SLOMap {
		personaCounts[string(slo.Meta.Persona)]++
	}
	stats["persona_usage"] = personaCounts

	// Count SLOs by cognitive mode
	modeCounts := make(map[string]int)
	for _, slo := range col.SLOMap {
		modeCounts[string(slo.Meta.CognitiveMode)]++
	}
	stats["cognitive_modes"] = modeCounts

	return stats
}
