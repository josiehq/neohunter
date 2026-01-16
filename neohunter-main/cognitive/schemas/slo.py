"""
Pydantic schemas for NeoHunter cognitive framework
Mirrors the Go types for validation and serialization
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
import uuid


class NodeType(str, Enum):
    """Node types in the reasoning graph"""
    OBSERVATION = "OBSERVATION"
    HYPOTHESIS = "HYPOTHESIS"
    DECISION = "DECISION"
    ACTION = "ACTION"
    RESULT = "RESULT"
    CONCLUSION = "CONCLUSION"


class CognitiveMode(str, Enum):
    """Different thinking modes for cognitive processing"""
    RECONNAISSANCE = "RECONNAISSANCE"
    ANALYSIS = "ANALYSIS"
    EXPLOITATION = "EXPLOITATION"
    ASSUMPTION_MINING = "ASSUMPTION_EXTRACTION"
    INVARIANT_GEN = "INVARIANT_FORMALIZATION"
    SEMANTIC_ANALYSIS = "RESPONSE_SEMANTICS"


class Persona(str, Enum):
    """AI personas for different thinking styles"""
    ROARK = "ROARK"  # Blueprint thinker
    JOSIE = "JOSIE"  # Cyber-kinetic attacker


class SafetyRiskLevel(str, Enum):
    """Risk assessment levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class KineticIntent(BaseModel):
    """Represents the intent behind an action"""
    target: str = Field(..., description="Target URL/domain/IP")
    action: str = Field(..., description="Action to perform")
    tools: List[str] = Field(default_factory=list, description="Tools to use")
    scope: List[str] = Field(default_factory=list, description="Authorized scope")
    risk_level: SafetyRiskLevel = Field(default=SafetyRiskLevel.LOW, description="Assessed risk")
    justification: str = Field(default="", description="Why this action")
    timestamp: datetime = Field(default_factory=datetime.now, description="When intent was created")

    @field_validator('target')
    @classmethod
    def target_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Target cannot be empty')
        return v.strip()

    @field_validator('action')
    @classmethod
    def action_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Action cannot be empty')
        return v.strip()


class SLOMeta(BaseModel):
    """Metadata about the Standardized Logic Object"""
    turn_id: int = Field(..., description="Sequential turn number")
    session_id: str = Field(..., description="Session identifier")
    timestamp: datetime = Field(default_factory=datetime.now, description="When created")
    persona: Persona = Field(..., description="Active persona")
    cognitive_mode: CognitiveMode = Field(..., description="Current thinking mode")
    parent_id: Optional[int] = Field(default=None, description="Parent SLO turn ID")
    children_ids: List[int] = Field(default_factory=list, description="Child SLO turn IDs")
    tags: List[str] = Field(default_factory=list, description="Arbitrary tags")

    @field_validator('tags')
    @classmethod
    def max_tags(cls, v):
        if len(v) > 20:
            raise ValueError('Too many tags (max 20)')
        return v

    @field_validator('turn_id')
    @classmethod
    def turn_id_positive(cls, v):
        if v < 0:
            raise ValueError('Turn ID must be non-negative')
        return v


class LogicNode(BaseModel):
    """Represents a single node in the reasoning graph"""
    type: NodeType = Field(..., description="Node type")
    label: str = Field(..., description="Short label")
    description: str = Field(default="", description="Detailed description")
    content: str = Field(default="", description="Full content/data")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence level 0.0-1.0")
    evidence: List[str] = Field(default_factory=list, description="Supporting evidence")
    created_at: datetime = Field(default_factory=datetime.now, description="When created")

    @field_validator('label')
    @classmethod
    def label_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Label cannot be empty')
        return v.strip()


class LogicTrace(BaseModel):
    """Contains the reasoning trace"""
    parent_turn_id: Optional[int] = Field(default=None, description="Parent turn ID")
    edge_type: str = Field(default="DERIVES_FROM", description="Type of logical connection")
    reasoning: str = Field(default="", description="Explanation of connection")
    validation: bool = Field(default=False, description="Whether trace is validated")
    timestamp: datetime = Field(default_factory=datetime.now, description="When traced")


class StandardizedLogicObject(BaseModel):
    """Complete cognitive unit"""
    meta: SLOMeta = Field(..., description="Metadata")
    node: LogicNode = Field(..., description="Logic content")
    trace: LogicTrace = Field(default_factory=LogicTrace, description="Reasoning trace")
    intent: KineticIntent = Field(default_factory=KineticIntent, description="Action intent")

    def get_slo_id(self) -> str:
        """Generate a unique identifier for the SLO"""
        return str(uuid.uuid4())

    def get_age(self) -> float:
        """Get age in seconds"""
        return (datetime.now() - self.meta.timestamp).total_seconds()

    def is_high_risk(self) -> bool:
        """Check if this SLO represents high-risk action"""
        return self.intent.risk_level in [SafetyRiskLevel.HIGH, SafetyRiskLevel.CRITICAL]

    def has_children(self) -> bool:
        """Check if SLO has child SLOs"""
        return len(self.meta.children_ids) > 0

    def add_child(self, child_id: int):
        """Add child SLO ID"""
        if child_id not in self.meta.children_ids:
            self.meta.children_ids.append(child_id)

    def set_parent(self, parent_id: int):
        """Set parent SLO ID"""
        self.meta.parent_id = parent_id


class SLOEdge(BaseModel):
    """Represents a connection between two SLOs"""
    from_turn: int = Field(..., description="Source SLO turn ID")
    to_turn: int = Field(..., description="Target SLO turn ID")
    edge_type: str = Field(default="DERIVES_FROM", description="Type of connection")
    label: str = Field(default="derived from", description="Edge label")
    weight: float = Field(default=1.0, ge=0.0, le=1.0, description="Connection strength")


class SLOCollection(BaseModel):
    """Collection of SLOs for a session"""
    session_id: str = Field(..., description="Session identifier")
    slo_map: Dict[int, StandardizedLogicObject] = Field(default_factory=dict, description="Map of turn ID to SLO")
    edges: List[SLOEdge] = Field(default_factory=list, description="Connections between SLOs")
    created_at: datetime = Field(default_factory=datetime.now, description="When collection was created")

    def add_slo(self, slo: StandardizedLogicObject):
        """Add SLO to collection"""
        self.slo_map[slo.meta.turn_id] = slo

        # Add edge to parent if exists
        if slo.meta.parent_id is not None:
            edge = SLOEdge(
                from_turn=slo.meta.parent_id,
                to_turn=slo.meta.turn_id,
                edge_type="DERIVES_FROM",
                label="derived from",
                weight=1.0
            )
            self.edges.append(edge)

    def get_slo(self, turn_id: int) -> Optional[StandardizedLogicObject]:
        """Get SLO by turn ID"""
        return self.slo_map.get(turn_id)

    def get_all_slos(self) -> List[StandardizedLogicObject]:
        """Get all SLOs"""
        return list(self.slo_map.values())

    def get_root_slos(self) -> List[StandardizedLogicObject]:
        """Get SLOs without parents"""
        return [slo for slo in self.slo_map.values() if slo.meta.parent_id is None]

    def get_leaf_slos(self) -> List[StandardizedLogicObject]:
        """Get SLOs without children"""
        return [slo for slo in self.slo_map.values() if len(slo.meta.children_ids) == 0]

    def get_slo_count(self) -> int:
        """Get number of SLOs"""
        return len(self.slo_map)

    def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about the SLO collection"""
        slos = list(self.slo_map.values())
        
        stats = {
            "total_slos": len(slos),
            "root_slos": len(self.get_root_slos()),
            "leaf_slos": len(self.get_leaf_slos()),
            "edges": len(self.edges),
            "session_age_seconds": (datetime.now() - self.created_at).total_seconds(),
            "created_at": self.created_at.isoformat(),
        }

        # Count SLOs by type
        type_counts = {}
        for slo in slos:
            node_type = slo.node.type.value
            type_counts[node_type] = type_counts.get(node_type, 0) + 1
        stats["slo_types"] = type_counts

        # Count SLOs by persona
        persona_counts = {}
        for slo in slos:
            persona = slo.meta.persona.value
            persona_counts[persona] = persona_counts.get(persona, 0) + 1
        stats["persona_usage"] = persona_counts

        # Count SLOs by cognitive mode
        mode_counts = {}
        for slo in slos:
            mode = slo.meta.cognitive_mode.value
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        stats["cognitive_modes"] = mode_counts

        return stats


# Vulnerability and artifact schemas

class VulnerabilityType(str, Enum):
    """Types of vulnerabilities"""
    SQL_INJECTION = "SQL_INJECTION"
    XSS = "XSS"
    CSRF = "CSRF"
    AUTHENTICATION_BYPASS = "AUTHENTICATION_BYPASS"
    AUTHORIZATION_BYPASS = "AUTHORIZATION_BYPASS"
    DIRECTORY_TRAVERSAL = "DIRECTORY_TRAVERSAL"
    FILE_UPLOAD = "FILE_UPLOAD"
    COMMAND_INJECTION = "COMMAND_INJECTION"
    BUFFER_OVERFLOW = "BUFFER_OVERFLOW"
    BUSINESS_LOGIC = "BUSINESS_LOGIC"


class Severity(str, Enum):
    """Vulnerability severity levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Vulnerability(BaseModel):
    """Represents a discovered vulnerability"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Vulnerability ID")
    type: VulnerabilityType = Field(..., description="Type of vulnerability")
    severity: Severity = Field(..., description="Severity level")
    title: str = Field(..., description="Brief description")
    description: str = Field(..., description="Detailed description")
    affected_url: str = Field(..., description="Affected URL or endpoint")
    payload: Optional[str] = Field(default=None, description="Exploit payload used")
    evidence: List[str] = Field(default_factory=list, description="Evidence strings")
    remediation: str = Field(default="", description="Suggested remediation")
    references: List[str] = Field(default_factory=list, description="Reference URLs")
    discovered_at: datetime = Field(default_factory=datetime.now, description="When discovered")
    cve_ids: List[str] = Field(default_factory=list, description="Related CVE IDs")
    cvss_score: Optional[float] = Field(default=None, ge=0.0, le=10.0, description="CVSS score")


class Asset(BaseModel):
    """Represents a discovered asset"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Asset ID")
    type: str = Field(..., description="Asset type (subdomain, IP, port, etc.)")
    value: str = Field(..., description="Asset value")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    discovered_at: datetime = Field(default_factory=datetime.now, description="When discovered")
    tags: List[str] = Field(default_factory=list, description="Asset tags")
    status: str = Field(default="active", description="Asset status")


class BountyTarget(BaseModel):
    """Represents a bug bounty target"""
    program_name: str = Field(..., description="Program name")
    scope: List[str] = Field(..., description="In-scope targets")
    out_of_scope: List[str] = Field(default_factory=list, description="Out-of-scope targets")
    rewards: Dict[str, str] = Field(default_factory=dict, description="Reward structure")
    start_date: datetime = Field(..., description="Program start date")
    end_date: Optional[datetime] = Field(default=None, description="Program end date")
    platform: str = Field(..., description="Platform (hackerone, bugcrowd, etc.)")
    program_url: str = Field(..., description="Program URL")


class Finding(BaseModel):
    """Represents a security finding"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Finding ID")
    title: str = Field(..., description="Finding title")
    description: str = Field(..., description="Finding description")
    vulnerability: Optional[Vulnerability] = Field(default=None, description="Associated vulnerability")
    asset: Optional[Asset] = Field(default=None, description="Associated asset")
    target: Optional[BountyTarget] = Field(default=None, description="Associated bounty target")
    status: str = Field(default="new", description="Finding status")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence level")
    created_at: datetime = Field(default_factory=datetime.now, description="When created")
    updated_at: datetime = Field(default_factory=datetime.now, description="When last updated")


# Session and workflow schemas

class SessionContext(BaseModel):
    """Context for a bug hunting session"""
    session_id: str = Field(..., description="Session identifier")
    target: str = Field(..., description="Primary target")
    scope: List[str] = Field(default_factory=list, description="Authorized scope")
    persona: Persona = Field(..., description="Active persona")
    cognitive_mode: CognitiveMode = Field(default=CognitiveMode.RECONNAISSANCE, description="Current cognitive mode")
    active_tools: List[str] = Field(default_factory=list, description="Currently active tools")
    session_started: datetime = Field(default_factory=datetime.now, description="Session start time")
    last_activity: datetime = Field(default_factory=datetime.now, description="Last activity time")


class WorkflowStep(BaseModel):
    """Represents a step in a bug hunting workflow"""
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Step identifier")
    name: str = Field(..., description="Step name")
    description: str = Field(..., description="Step description")
    cognitive_mode: CognitiveMode = Field(..., description="Required cognitive mode")
    expected_output: str = Field(..., description="Expected output description")
    safety_requirements: List[str] = Field(default_factory=list, description="Safety requirements")
    status: str = Field(default="pending", description="Step status")
    started_at: Optional[datetime] = Field(default=None, description="When started")
    completed_at: Optional[datetime] = Field(default=None, description="When completed")
    slo_turn_ids: List[int] = Field(default_factory=list, description="SLO turn IDs generated")


class BugHuntingWorkflow(BaseModel):
    """Complete bug hunting workflow"""
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Workflow identifier")
    session_id: str = Field(..., description="Associated session")
    name: str = Field(..., description="Workflow name")
    target: str = Field(..., description="Target of the workflow")
    steps: List[WorkflowStep] = Field(default_factory=list, description="Workflow steps")
    current_step_index: int = Field(default=0, description="Current step index")
    status: str = Field(default="created", description="Workflow status")
    created_at: datetime = Field(default_factory=datetime.now, description="When created")
    started_at: Optional[datetime] = Field(default=None, description="When started")
    completed_at: Optional[datetime] = Field(default=None, description="When completed")
    slo_collection: Optional[SLOCollection] = Field(default=None, description="Generated SLOs")

