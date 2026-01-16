"""
Enhanced SLO System v2.0
Implements full 50 cognitive modes with turn-based reasoning
Matches elite bug hunter cognitive patterns
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from pydantic import BaseModel, Field, validator
import uuid

# Import from original schemas for compatibility
from .slo import Persona, SafetyRiskLevel, KineticIntent, SessionContext


# ============================================================================
# I. CORE COGNITIVE TAXONOMY (50+ Modes)
# ============================================================================

class CognitiveMode(Enum):
    """50 cognitive modes exhibited by elite bug hunters"""
    
    # I. PERCEPTION & ORIENTATION MODES
    SURFACE_ENUMERATION = "SURFACE_ENUMERATION"
    BOUNDARY_IDENTIFICATION = "BOUNDARY_IDENTIFICATION"
    CAPABILITY_RECOGNITION = "CAPABILITY_RECOGNITION"
    CONTEXT_RECONSTRUCTION = "CONTEXT_RECONSTRUCTION"
    
    # II. MODELING MODES
    SYSTEM_MODELING = "SYSTEM_MODELING"
    STATE_MODELING = "STATE_MODELING"
    THREAT_MODELING = "THREAT_MODELING"
    ASSUMPTION_MODELING = "ASSUMPTION_MODELING"
    INVARIANT_MODELING = "INVARIANT_MODELING"
    
    # III. HYPOTHESIS MODES
    HYPOTHESIS_GENERATION = "HYPOTHESIS_GENERATION"
    WEAK_SIGNAL_DETECTION = "WEAK_SIGNAL_DETECTION"
    PATTERN_MATCHING = "PATTERN_MATCHING"
    ANTI_PATTERN_RECOGNITION = "ANTI_PATTERN_RECOGNITION"
    
    # IV. ADVERSARIAL REASONING MODES
    ADVERSARIAL_PERSPECTIVE_SHIFTING = "ADVERSARIAL_PERSPECTIVE_SHIFTING"
    CONSTRAINT_SUBVERSION = "CONSTRAINT_SUBVERSION"
    TRUST_ABUSE = "TRUST_ABUSE"
    AUTHORITY_ESCALATION_REASONING = "AUTHORITY_ESCALATION_REASONING"
    
    # ENHANCED ADVERSARIAL REASONING MODES (Critical Missing)
    MULTI_STAKEHOLDER_ATTACK_MODELING = "MULTI_STAKEHOLDER_ATTACK_MODELING"
    INSIDER_THREAT_REASONING = "INSIDER_THREAT_REASONING"
    SUPPLY_CHAIN_ATTACK_ANALYSIS = "SUPPLY_CHAIN_ATTACK_ANALYSIS"
    THIRD_PARTY_DEPENDENCY_EXPLOITATION = "THIRD_PARTY_DEPENDENCY_EXPLOITATION"
    API_INTEGRATION_ATTACK_CHAINING = "API_INTEGRATION_ATTACK_CHAINING"
    ORCHESTRATED_ATTACK_COORDINATION = "ORCHESTRATED_ATTACK_COORDINATION"
    LONG_TERM_PERSISTENCE_REASONING = "LONG_TERM_PERSISTENCE_REASONING"
    
    # ENHANCED PROTOCOL ANALYSIS MODES (Critical Missing)
    PROTOCOL_STATE_MACHINE_EXPLOITATION = "PROTOCOL_STATE_MACHINE_EXPLOITATION"
    PROTOCOL_CONFUSION_ATTACK_REASONING = "PROTOCOL_CONFUSION_ATTACK_REASONING"
    DOWNGRADE_ATTACK_ANALYSIS = "DOWNGRADE_ATTACK_ANALYSIS"
    PROTOCOL_BYPASS_REASONING = "PROTOCOL_BYPASS_REASONING"
    CRYPTOGRAPHIC_PROTOCOL_FLAW_DETECTION = "CRYPTOGRAPHIC_PROTOCOL_FLAW_DETECTION"
    PROTOCOL_IMPLEMENTATION_GAP_EXPLOITATION = "PROTOCOL_IMPLEMENTATION_GAP_EXPLOITATION"
    
    # V. TRANSITION & TEMPORAL MODES
    TRANSITION_ABUSE = "TRANSITION_ABUSE"
    TEMPORAL_REASONING = "TEMPORAL_REASONING"
    LIFECYCLE_ANALYSIS = "LIFECYCLE_ANALYSIS"
    DIFF_AWARENESS = "DIFF_AWARENESS"
    
    # ENHANCED TEMPORAL REASONING MODES (Critical Missing)
    RACE_CONDITION_DETECTION = "RACE_CONDITION_DETECTION"
    EVENT_ORDERING_ANALYSIS = "EVENT_ORDERING_ANALYSIS"
    TIMING_SIDE_CHANNEL_REASONING = "TIMING_SIDE_CHANNEL_REASONING"
    SESSION_HIJACKING_TEMPORAL = "SESSION_HIJACKING_TEMPORAL"
    CACHE_INVALIDATION_TIMING = "CACHE_INVALIDATION_TIMING"
    CONSISTENCY_GAP_EXPLOITATION = "CONSISTENCY_GAP_EXPLOITATION"
    EVENTUAL_CONSISTENCY_ABUSE = "EVENTUAL_CONSISTENCY_ABUSE"
    TIME_SHIFT_ATTACK_REASONING = "TIME_SHIFT_ATTACK_REASONING"
    ASYNCHRONOUS_STATE_EXPLOITATION = "ASYNCHRONOUS_STATE_EXPLOITATION"
    DEADLOCK_DETECTION = "DEADLOCK_DETECTION"
    
    # ENHANCED STATE MACHINE ANALYSIS MODES (Critical Missing)
    TRANSITION_GRAPH_ANALYSIS = "TRANSITION_GRAPH_ANALYSIS"
    DEAD_STATE_DETECTION = "DEAD_STATE_DETECTION"
    PARALLEL_STATE_EXPLOITATION = "PARALLEL_STATE_EXPLOITATION"
    STATE_CONFUSION_ATTACKS = "STATE_CONFUSION_ATTACKS"
    STATE_POLLUTION_REASONING = "STATE_POLLUTION_REASONING"
    IMPERSONATION_STATE_DETECTION = "IMPERSONATION_STATE_DETECTION"
    PRIVILEGE_ESCALATION_STATES = "PRIVILEGE_ESCALATION_STATES"
    BYPASS_STATE_REASONING = "BYPASS_STATE_REASONING"
    
    # VI. MUTATION & EXPLORATION MODES
    INPUT_MUTATION = "INPUT_MUTATION"
    SEMANTIC_MUTATION = "SEMANTIC_MUTATION"
    NEGATIVE_SPACE_EXPLORATION = "NEGATIVE_SPACE_EXPLORATION"
    BOUNDARY_FUZZING = "BOUNDARY_FUZZING"
    
    # VII. CORRELATION MODES
    CROSS_SURFACE_CORRELATION = "CROSS_SURFACE_CORRELATION"
    CROSS_ROLE_COMPARISON = "CROSS_ROLE_COMPARISON"
    CROSS_VERSION_COMPARISON = "CROSS_VERSION_COMPARISON"
    CROSS_PROTOCOL_REASONING = "CROSS_PROTOCOL_REASONING"
    
    # VIII. INTERPRETATION MODES
    RESPONSE_SEMANTICS_ANALYSIS = "RESPONSE_SEMANTICS_ANALYSIS"
    SIDE_CHANNEL_AWARENESS = "SIDE_CHANNEL_AWARENESS"
    ERROR_INTERPRETATION = "ERROR_INTERPRETATION"
    AMBIGUITY_RESOLUTION = "AMBIGUITY_RESOLUTION"
    
    # IX. ABSTRACTION & REDUCTION MODES
    PRIMITIVE_EXTRACTION = "PRIMITIVE_EXTRACTION"
    GENERALIZATION = "GENERALIZATION"
    MINIMAL_REPRODUCTION = "MINIMAL_REPRODUCTION"
    
    # X. COMPOSITION MODES
    CHAINING_REASONING = "CHAINING_REASONING"
    ESCALATION_MODELING = "ESCALATION_MODELING"
    BLAST_RADIUS_ESTIMATION = "BLAST_RADIUS_ESTIMATION"
    
    # XI. EVALUATION & JUDGMENT MODES
    SIGNAL_TO_NOISE_FILTERING = "SIGNAL_TO_NOISE_FILTERING"
    SEVERITY_CALIBRATION = "SEVERITY_CALIBRATION"
    NOVELTY_ASSESSMENT = "NOVELTY_ASSESSMENT"
    ETHICAL_RISK_ASSESSMENT = "ETHICAL_RISK_ASSESSMENT"
    
    # XII. META-COGNITIVE MODES
    STRATEGY_SELECTION = "STRATEGY_SELECTION"
    ATTENTION_ALLOCATION = "ATTENTION_ALLOCATION"
    STOPPING_JUDGMENT = "STOPPING_JUDGMENT"
    REFLECTION_REFRAMING = "REFLECTION_REFRAMING"
    
    # ENHANCED META-COGNITIVE OPTIMIZATION MODES (Elite Performance)
    COGNITIVE_LOAD_OPTIMIZATION = "COGNITIVE_LOAD_OPTIMIZATION"
    REASONING_EFFICIENCY_MAXIMIZATION = "REASONING_EFFICIENCY_MAXIMIZATION"
    MENTAL_MODEL_CORRUPTION_DETECTION = "MENTAL_MODEL_CORRUPTION_DETECTION"
    COGNITIVE_BIAS_MITIGATION = "COGNITIVE_BIAS_MITIGATION"
    ELITE_HUNTER_PATTERN_LEARNING = "ELITE_HUNTER_PATTERN_LEARNING"
    REASONING_QUALITY_ASSESSMENT = "REASONING_QUALITY_ASSESSMENT"
    COGNITIVE_FLOW_OPTIMIZATION = "COGNITIVE_FLOW_OPTIMIZATION"
    ELITE_STRATEGY_SYNTHESIS = "ELITE_STRATEGY_SYNTHESIS"
    
    # XIII. COMMUNICATION MODES
    EXPLANATION_SYNTHESIS = "EXPLANATION_SYNTHESIS"
    EVIDENCE_STRUCTURING = "EVIDENCE_STRUCTURING"
    PERSUASION_FRAMING = "PERSUASION_FRAMING"
    
    # LEGACY MODES (for backward compatibility)
    RECONNAISSANCE = "RECONNAISSANCE"
    ANALYSIS = "ANALYSIS"
    EXPLOITATION = "EXPLOITATION"
    ASSUMPTION_EXTRACTION = "ASSUMPTION_EXTRACTION"
    INVARIANT_GEN = "INVARIANT_GEN"
    RESPONSE_SEMANTICS = "RESPONSE_SEMANTICS"


class EnhancedNodeType(Enum):
    """Enhanced node types with granular categorization"""
    
    # PERCEPTION NODES
    SURFACE_NODE = "SURFACE_NODE"          # Assets, endpoints, capabilities
    BEHAVIORAL_NODE = "BEHAVIORAL_NODE"    # Patterns, flows, interactions
    CONTEXT_NODE = "CONTEXT_NODE"          # Environment, scope, constraints
    ANOMALY_NODE = "ANOMALY_NODE"          # Deviations, weak signals
    
    # HYPOTHESIS NODES
    ASSUMPTION_HYPOTHESIS = "ASSUMPTION_HYPOTHESIS"    # What system assumes
    VULNERABILITY_HYPOTHESIS = "VULNERABILITY_HYPOTHESIS"  # What might be broken
    BOUNDARY_HYPOTHESIS = "BOUNDARY_HYPOTHESIS"        # Where controls exist/fail
    TRANSITION_HYPOTHESIS = "TRANSITION_HYPOTHESIS"    # What happens between states
    
    # REASONING NODES
    STRATEGY_NODE = "STRATEGY_NODE"                # Approach selection
    CONSTRAINT_NODE = "CONSTRAINT_NODE"            # Limitations, scope
    PRIORITIZATION_NODE = "PRIORITIZATION_NODE"    # What to test first
    MODE_SWITCH_NODE = "MODE_SWITCH_NODE"          # Cognitive mode changes
    
    # EXECUTION NODES
    PROBE_NODE = "PROBE_NODE"              # Active testing
    MUTATION_NODE = "MUTATION_NODE"        # Parameter changes
    CORRELATION_NODE = "CORRELATION_NODE"  # Cross-reference
    EXPLORATION_NODE = "EXPLORATION_NODE"  # Discovery actions
    
    # OUTCOME NODES
    FINDING_NODE = "FINDING_NODE"          # Confirmed issues
    CONFIRMATION_NODE = "CONFIRMATION_NODE"  # Hypothesis validation
    FAILURE_NODE = "FAILURE_NODE"          # Negative results
    PARTIAL_NODE = "PARTIAL_NODE"          # Incomplete/inconclusive
    
    # SYNTHESIS NODES
    IMPACT_ASSESSMENT_NODE = "IMPACT_ASSESSMENT_NODE"
    EXPLOITABILITY_NODE = "EXPLOITABILITY_NODE"
    CHAINING_POTENTIAL_NODE = "CHAINING_POTENTIAL_NODE"
    RECOMMENDATION_NODE = "RECOMMENDATION_NODE"
    
    # LEGACY NODES (for backward compatibility)
    OBSERVATION = "OBSERVATION"
    HYPOTHESIS = "HYPOTHESIS"
    DECISION = "DECISION"
    ACTION = "ACTION"
    RESULT = "RESULT"
    CONCLUSION = "CONCLUSION"


class ScopeContext(BaseModel):
    """Context for scope and constraints"""
    target: str = Field(..., description="Target being analyzed")
    scope: List[str] = Field(default_factory=list, description="In-scope items")
    constraints: List[str] = Field(default_factory=list, description="Operational constraints")


# ============================================================================
# II. TURN-BASED REASONING STRUCTURE
# ============================================================================

class SLOTurn(BaseModel):
    """Represents a single cognitive turn in reasoning process"""
    
    turn_id: int = Field(..., description="Sequential turn number")
    timestamp: datetime = Field(default_factory=datetime.now, description="When this turn occurred")
    parent_turn_id: Optional[int] = Field(None, description="Parent turn in reasoning chain")
    cognitive_mode: CognitiveMode = Field(..., description="Active reasoning mode")
    node_type: EnhancedNodeType = Field(..., description="What type of thinking occurred")
    persona: Persona = Field(..., description="Which persona was active")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in this turn")
    
    # Evidence and reasoning
    evidence_sources: List[str] = Field(default_factory=list, description="Sources of evidence")
    reasoning_trace: str = Field("", description="How we arrived at this conclusion")
    reasoning_quality: float = Field(0.0, ge=0.0, le=1.0, description="Quality of reasoning")
    
    # Flow control
    next_modes: List[CognitiveMode] = Field(default_factory=list, description="Logical next steps")
    mode_switch_triggers: List[str] = Field(default_factory=list, description="What triggered mode switch")
    
    # Safety and scope
    safety_level: SafetyRiskLevel = Field(..., description="Risk assessment")
    scope_context: ScopeContext = Field(..., description="What was in scope")
    
    # Integration points
    integrates_with: List[int] = Field(default_factory=list, description="Turns this integrates with")
    derived_from: List[int] = Field(default_factory=list, description="Previous turns this builds on")
    
    @validator('confidence', 'reasoning_quality')
    def validate_scores(cls, v):
        if not (0.0 <= v <= 1.0):
            raise ValueError('Scores must be between 0.0 and 1.0')
        return v


class ReasoningTrace(BaseModel):
    """Tracks the complete reasoning flow"""
    
    session_id: str = Field(..., description="Session identifier")
    turns: List[SLOTurn] = Field(default_factory=list, description="All turns in order")
    current_turn: int = Field(0, description="Current turn index")
    
    # Flow analysis
    mode_transitions: List[Dict[str, Any]] = Field(default_factory=list, description="Mode switch history")
    reasoning_gaps: List[Dict[str, Any]] = Field(default_factory=list, description="Logical gaps detected")
    confidence_trend: List[float] = Field(default_factory=list, description="Confidence over time")
    
    # Quality metrics
    continuity_score: float = Field(0.0, ge=0.0, le=1.0, description="Logical flow quality")
    evidence_quality: float = Field(0.0, ge=0.0, le=1.0, description="Overall evidence quality")
    reasoning_depth: int = Field(0, description="Reasoning depth (hops from root)")
    
    def add_turn(self, turn: SLOTurn):
        """Add a new turn to the reasoning trace"""
        turn.turn_id = len(self.turns) + 1
        self.turns.append(turn)
        self.current_turn = turn.turn_id
        
        # Update metrics
        self._update_metrics()
    
    def _update_metrics(self):
        """Update reasoning trace metrics"""
        if not self.turns:
            return
            
        # Calculate continuity score
        logical_flows = 0
        total_transitions = len(self.mode_transitions)
        
        if total_transitions > 0:
            for transition in self.mode_transitions:
                if transition.get('justified', False):
                    logical_flows += 1
            
            self.continuity_score = logical_flows / total_transitions
        
        # Update confidence trend
        self.confidence_trend = [turn.confidence for turn in self.turns]


# ============================================================================
# III. ENHANCED SLO SYSTEM
# ============================================================================

class EvidenceReference(BaseModel):
    """Reference to evidence supporting an SLO"""
    
    source_type: str = Field(..., description="Type of evidence source")
    source_id: str = Field(..., description="Unique identifier for source")
    evidence_content: str = Field(..., description="The actual evidence")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Evidence reliability")
    timestamp: datetime = Field(default_factory=datetime.now, description="When collected")
    
    # Evidence metadata
    collection_method: str = Field("", description="How evidence was collected")
    validation_status: str = Field("UNVALIDATED", description="Validation state")
    artifacts: List[str] = Field(default_factory=list, description="Related files/artifacts")


class IntegrationPoint(BaseModel):
    """Points where this SLO integrates with others"""
    
    integrated_slo_id: str = Field(..., description="ID of integrated SLO")
    integration_type: str = Field(..., description="Type of integration")
    integration_strength: float = Field(..., ge=0.0, le=1.0, description="How strongly connected")
    integration_reason: str = Field("", description="Why these are connected")


class EnhancedSLO(BaseModel):
    """Enhanced Standardized Logic Object with full cognitive capabilities"""
    
    # Core identification
    slo_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique SLO identifier")
    session_id: str = Field(..., description="Session this belongs to")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    
    # Turn-based structure
    turn: SLOTurn = Field(..., description="Turn this SLO represents")
    reasoning_trace: Optional[ReasoningTrace] = Field(None, description="Complete reasoning context")
    
    # Enhanced content
    node_type: EnhancedNodeType = Field(..., description="Type of reasoning node")
    primary_mode: CognitiveMode = Field(..., description="Primary cognitive mode")
    supporting_modes: List[CognitiveMode] = Field(default_factory=list, description="Supporting modes")
    
    # Content fields
    label: str = Field(..., description="Short descriptive label")
    description: str = Field("", description="Detailed description")
    content: str = Field("", description="Full content/data")
    
    # Evidence and confidence
    evidence: List[EvidenceReference] = Field(default_factory=list, description="Supporting evidence")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence")
    reasoning_quality: float = Field(..., ge=0.0, le=1.0, description="Quality of reasoning")
    
    # Intent and action
    intent: KineticIntent = Field(..., description="Action intent and safety")
    safety_assessment: SafetyRiskLevel = Field(..., description="Risk assessment")
    
    # Integration and relationships
    integrates_with: List[IntegrationPoint] = Field(default_factory=list, description="Connected SLOs")
    derived_from: List[str] = Field(default_factory=list, description="Parent SLOs")
    leads_to: List[str] = Field(default_factory=list, description="Child SLOs")
    
    # Status and lifecycle
    status: str = Field("ACTIVE", description="Current status")
    validation_status: str = Field("PENDING", description="Validation state")
    escalation_required: bool = Field(False, description="Needs human review")
    
    # Metrics and analysis
    analysis_depth: int = Field(0, description="Depth of analysis performed")
    cognitive_load: float = Field(0.0, ge=0.0, le=1.0, description="Cognitive effort required")
    novelty_score: float = Field(0.0, ge=0.0, le=1.0, description="How novel this is")
    
    @validator('confidence', 'reasoning_quality', 'cognitive_load', 'novelty_score')
    def validate_scores(cls, v):
        if not (0.0 <= v <= 1.0):
            raise ValueError('All scores must be between 0.0 and 1.0')
        return v
    
    def is_high_risk(self) -> bool:
        """Check if this SLO represents high-risk activity"""
        return self.safety_assessment in [SafetyRiskLevel.HIGH, SafetyRiskLevel.CRITICAL]
    
    def has_children(self) -> bool:
        """Check if this SLO has child SLOs"""
        return len(self.leads_to) > 0
    
    def get_age(self) -> float:
        """Get age of SLO in seconds"""
        return (datetime.now() - self.created_at).total_seconds()
    
    def add_evidence(self, evidence: EvidenceReference):
        """Add evidence to this SLO"""
        self.evidence.append(evidence)
        # Recalculate confidence based on evidence quality
        if self.evidence:
            total_evidence_confidence = sum(e.confidence for e in self.evidence)
            self.confidence = min(1.0, total_evidence_confidence / len(self.evidence))
    
    def integrate_with(self, other_slo_id: str, integration_type: str, strength: float = 1.0):
        """Mark this SLO as integrating with another"""
        integration = IntegrationPoint(
            integrated_slo_id=other_slo_id,
            integration_type=integration_type,
            integration_strength=strength
        )
        self.integrates_with.append(integration)
    
    def escalate(self, reason: str):
        """Mark this SLO for escalation"""
        self.escalation_required = True
        self.status = "ESCALATED"
        self.description = f"{self.description}\n\nESCALATION: {reason}"


# ============================================================================
# IV. SLO COLLECTION AND MANAGEMENT
# ============================================================================

class EnhancedSLOCollection(BaseModel):
    """Enhanced collection of SLOs with turn-based management"""
    
    session_id: str = Field(..., description="Session identifier")
    created_at: datetime = Field(default_factory=datetime.now, description="Collection creation")
    
    # SLO storage
    slos: Dict[str, EnhancedSLO] = Field(default_factory=dict, description="All SLOs by ID")
    turn_index: Dict[int, str] = Field(default_factory=dict, description="Turn ID to SLO ID mapping")
    
    # Turn-based organization
    reasoning_traces: Dict[str, ReasoningTrace] = Field(default_factory=dict, description="Reasoning traces")
    cognitive_flows: List[Dict[str, Any]] = Field(default_factory=list, description="Cognitive flow analysis")
    
    # Analysis and metrics
    statistics: Dict[str, Any] = Field(default_factory=dict, description="Collection statistics")
    quality_metrics: Dict[str, float] = Field(default_factory=dict, description="Quality scores")
    
    def add_slo(self, slo: EnhancedSLO) -> str:
        """Add an SLO to the collection"""
        self.slos[slo.slo_id] = slo
        self.turn_index[slo.turn.turn_id] = slo.slo_id
        
        # Update statistics
        self._update_statistics()
        return slo.slo_id
    
    def get_slo_by_turn(self, turn_id: int) -> Optional[EnhancedSLO]:
        """Get SLO by turn ID"""
        slo_id = self.turn_index.get(turn_id)
        return self.slos.get(slo_id) if slo_id else None
    
    def get_reasoning_chain(self, start_turn: int, end_turn: Optional[int] = None) -> List[EnhancedSLO]:
        """Get reasoning chain between turn IDs"""
        if end_turn is None:
            end_turn = len(self.turn_index)
        
        chain = []
        for turn_id in range(start_turn, end_turn + 1):
            slo = self.get_slo_by_turn(turn_id)
            if slo:
                chain.append(slo)
        
        return chain
    
    def analyze_cognitive_flow(self) -> Dict[str, Any]:
        """Analyze the cognitive flow patterns"""
        if not self.slos:
            return {}
        
        # Mode usage analysis
        mode_usage = {}
        for slo in self.slos.values():
            mode = slo.primary_mode.value
            mode_usage[mode] = mode_usage.get(mode, 0) + 1
        
        # Turn analysis
        turns = sorted(self.slos.values(), key=lambda x: x.turn.turn_id)
        
        # Mode transitions
        transitions = []
        for i in range(1, len(turns)):
            prev_mode = turns[i-1].primary_mode.value
            curr_mode = turns[i].primary_mode.value
            if prev_mode != curr_mode:
                transitions.append({
                    'from': prev_mode,
                    'to': curr_mode,
                    'turn': turns[i].turn.turn_id,
                    'justified': len(turns[i].turn.mode_switch_triggers) > 0
                })
        
        return {
            'mode_usage': mode_usage,
            'mode_transitions': transitions,
            'total_turns': len(turns),
            'unique_modes': len(mode_usage),
            'transition_justification_rate': sum(1 for t in transitions if t['justified']) / max(1, len(transitions))
        }
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get comprehensive session statistics"""
        if not self.slos:
            return {}
        
        slos_list = list(self.slos.values())
        
        # Basic counts
        stats = {
            'total_slos': len(slos_list),
            'unique_sessions': 1,
            'session_age_seconds': (datetime.now() - self.created_at).total_seconds(),
            'created_at': self.created_at.isoformat(),
        }
        
        # Node type distribution
        node_type_counts = {}
        for slo in slos_list:
            node_type = slo.node_type.value
            node_type_counts[node_type] = node_type_counts.get(node_type, 0) + 1
        stats['node_type_distribution'] = node_type_counts
        
        # Cognitive mode usage
        mode_counts = {}
        for slo in slos_list:
            mode = slo.primary_mode.value
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        stats['cognitive_mode_usage'] = mode_counts
        
        # Persona usage
        persona_counts = {}
        for slo in slos_list:
            persona = slo.turn.persona.value
            persona_counts[persona] = persona_counts.get(persona, 0) + 1
        stats['persona_usage'] = persona_counts
        
        # Safety distribution
        safety_counts = {}
        for slo in slos_list:
            safety = slo.safety_assessment.value
            safety_counts[safety] = safety_counts.get(safety, 0) + 1
        stats['safety_distribution'] = safety_counts
        
        # Quality metrics
        if slos_list:
            stats['average_confidence'] = sum(slo.confidence for slo in slos_list) / len(slos_list)
            stats['average_reasoning_quality'] = sum(slo.reasoning_quality for slo in slos_list) / len(slos_list)
            stats['high_risk_slos'] = sum(1 for slo in slos_list if slo.is_high_risk())
            stats['escalation_required'] = sum(1 for slo in slos_list if slo.escalation_required)
        
        # Turn-based analysis
        turn_analysis = self.analyze_cognitive_flow()
        stats.update(turn_analysis)
        
        return stats
    
    def _update_statistics(self):
        """Update collection statistics"""
        self.statistics = self.get_session_stats()


# ============================================================================
# V. LEGACY COMPATIBILITY LAYER
# ============================================================================

# Backward compatibility with existing code
NodeType = EnhancedNodeType  # Alias for backward compatibility
StandardizedLogicObject = EnhancedSLO  # Alias for backward compatibility
SLOCollection = EnhancedSLOCollection  # Alias for backward compatibility

# Export the enhanced versions
__all__ = [
    # Core enums
    "CognitiveMode", 
    "EnhancedNodeType",
    "SafetyRiskLevel", 
    "Persona",
    
    # Turn-based structure
    "SLOTurn",
    "ReasoningTrace",
    
    # Enhanced SLO system
    "EvidenceReference",
    "IntegrationPoint", 
    "EnhancedSLO",
    "EnhancedSLOCollection",
    
    # Legacy compatibility
    "NodeType",
    "StandardizedLogicObject", 
    "SLOCollection"
]
