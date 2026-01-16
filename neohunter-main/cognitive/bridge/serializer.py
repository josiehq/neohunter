"""
SLO Serializer for NeoHunter
Handles conversion between Python Pydantic models and Go JSON formats
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from decimal import Decimal

from ..schemas.slo import (
    StandardizedLogicObject, SLOCollection, NodeType, CognitiveMode, 
    Persona, SafetyRiskLevel, KineticIntent, SLOMeta, LogicNode, 
    LogicTrace, SLOEdge, VulnerabilityType, Severity, Vulnerability, 
    Asset, Finding, BountyTarget, SessionContext, WorkflowStep, 
    BugHuntingWorkflow
)


class SLOEncoder:
    """Handles encoding Python SLO objects to JSON"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def slo_to_dict(self, slo: StandardizedLogicObject) -> Dict[str, Any]:
        """Convert SLO to dictionary for JSON serialization"""
        return {
            "meta": self._meta_to_dict(slo.meta),
            "node": self._node_to_dict(slo.node),
            "trace": self._trace_to_dict(slo.trace),
            "intent": self._intent_to_dict(slo.intent)
        }
    
    def _meta_to_dict(self, meta: SLOMeta) -> Dict[str, Any]:
        """Convert SLOMeta to dictionary"""
        result = {
            "turn_id": meta.turn_id,
            "session_id": meta.session_id,
            "timestamp": meta.timestamp.isoformat(),
            "persona": meta.persona.value,
            "cognitive_mode": meta.cognitive_mode.value,
            "children_ids": meta.children_ids,
            "tags": meta.tags
        }
        
        if meta.parent_id is not None:
            result["parent_id"] = meta.parent_id
        
        return result
    
    def _node_to_dict(self, node: LogicNode) -> Dict[str, Any]:
        """Convert LogicNode to dictionary"""
        return {
            "type": node.type.value,
            "label": node.label,
            "description": node.description,
            "content": node.content,
            "confidence": node.confidence,
            "evidence": node.evidence,
            "created_at": node.created_at.isoformat()
        }
    
    def _trace_to_dict(self, trace: LogicTrace) -> Dict[str, Any]:
        """Convert LogicTrace to dictionary"""
        result = {
            "edge_type": trace.edge_type,
            "reasoning": trace.reasoning,
            "validation": trace.validation,
            "timestamp": trace.timestamp.isoformat()
        }
        
        if trace.parent_turn_id is not None:
            result["parent_turn_id"] = trace.parent_turn_id
        
        return result
    
    def _intent_to_dict(self, intent: KineticIntent) -> Dict[str, Any]:
        """Convert KineticIntent to dictionary"""
        return {
            "target": intent.target,
            "action": intent.action,
            "tools": intent.tools,
            "scope": intent.scope,
            "risk_level": intent.risk_level.value,
            "justification": intent.justification,
            "timestamp": intent.timestamp.isoformat()
        }
    
    def collection_to_dict(self, collection: SLOCollection) -> Dict[str, Any]:
        """Convert SLOCollection to dictionary"""
        slo_map = {}
        for turn_id, slo in collection.slo_map.items():
            slo_map[str(turn_id)] = self.slo_to_dict(slo)
        
        edges = []
        for edge in collection.edges:
            edges.append(self._edge_to_dict(edge))
        
        return {
            "session_id": collection.session_id,
            "slo_map": slo_map,
            "edges": edges,
            "created_at": collection.created_at.isoformat()
        }
    
    def _edge_to_dict(self, edge: SLOEdge) -> Dict[str, Any]:
        """Convert SLOEdge to dictionary"""
        return {
            "from": edge.from_turn,
            "to": edge.to_turn,
            "edge_type": edge.edge_type,
            "label": edge.label,
            "weight": edge.weight
        }
    
    def vulnerability_to_dict(self, vuln: Vulnerability) -> Dict[str, Any]:
        """Convert Vulnerability to dictionary"""
        return {
            "id": vuln.id,
            "type": vuln.type.value,
            "severity": vuln.severity.value,
            "title": vuln.title,
            "description": vuln.description,
            "affected_url": vuln.affected_url,
            "payload": vuln.payload,
            "evidence": vuln.evidence,
            "remediation": vuln.remediation,
            "references": vuln.references,
            "discovered_at": vuln.discovered_at.isoformat(),
            "cve_ids": vuln.cve_ids,
            "cvss_score": vuln.cvss_score
        }
    
    def asset_to_dict(self, asset: Asset) -> Dict[str, Any]:
        """Convert Asset to dictionary"""
        return {
            "id": asset.id,
            "type": asset.type,
            "value": asset.value,
            "metadata": asset.metadata,
            "discovered_at": asset.discovered_at.isoformat(),
            "tags": asset.tags,
            "status": asset.status
        }
    
    def finding_to_dict(self, finding: Finding) -> Dict[str, Any]:
        """Convert Finding to dictionary"""
        result = {
            "id": finding.id,
            "title": finding.title,
            "description": finding.description,
            "status": finding.status,
            "confidence": finding.confidence,
            "created_at": finding.created_at.isoformat(),
            "updated_at": finding.updated_at.isoformat()
        }
        
        if finding.vulnerability:
            result["vulnerability"] = self.vulnerability_to_dict(finding.vulnerability)
        
        if finding.asset:
            result["asset"] = self.asset_to_dict(finding.asset)
        
        if finding.target:
            result["target"] = self._target_to_dict(finding.target)
        
        return result
    
    def _target_to_dict(self, target: BountyTarget) -> Dict[str, Any]:
        """Convert BountyTarget to dictionary"""
        result = {
            "program_name": target.program_name,
            "scope": target.scope,
            "out_of_scope": target.out_of_scope,
            "rewards": target.rewards,
            "start_date": target.start_date.isoformat(),
            "platform": target.platform,
            "program_url": target.program_url
        }
        
        if target.end_date:
            result["end_date"] = target.end_date.isoformat()
        
        return result
    
    def workflow_to_dict(self, workflow: BugHuntingWorkflow) -> Dict[str, Any]:
        """Convert BugHuntingWorkflow to dictionary"""
        result = {
            "workflow_id": workflow.workflow_id,
            "session_id": workflow.session_id,
            "name": workflow.name,
            "target": workflow.target,
            "current_step_index": workflow.current_step_index,
            "status": workflow.status,
            "created_at": workflow.created_at.isoformat(),
            "steps": []
        }
        
        for step in workflow.steps:
            result["steps"].append(self._step_to_dict(step))
        
        if workflow.started_at:
            result["started_at"] = workflow.started_at.isoformat()
        
        if workflow.completed_at:
            result["completed_at"] = workflow.completed_at.isoformat()
        
        if workflow.slo_collection:
            result["slo_collection"] = self.collection_to_dict(workflow.slo_collection)
        
        return result
    
    def _step_to_dict(self, step: WorkflowStep) -> Dict[str, Any]:
        """Convert WorkflowStep to dictionary"""
        result = {
            "step_id": step.step_id,
            "name": step.name,
            "description": step.description,
            "cognitive_mode": step.cognitive_mode.value,
            "expected_output": step.expected_output,
            "safety_requirements": step.safety_requirements,
            "status": step.status,
            "slo_turn_ids": step.slo_turn_ids
        }
        
        if step.started_at:
            result["started_at"] = step.started_at.isoformat()
        
        if step.completed_at:
            result["completed_at"] = step.completed_at.isoformat()
        
        return result


class SLODecoder:
    """Handles decoding JSON to Python SLO objects"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def slo_from_dict(self, data: Dict[str, Any]) -> StandardizedLogicObject:
        """Create SLO from dictionary"""
        return StandardizedLogicObject(
            meta=self._meta_from_dict(data.get("meta", {})),
            node=self._node_from_dict(data.get("node", {})),
            trace=self._trace_from_dict(data.get("trace", {})),
            intent=self._intent_from_dict(data.get("intent", {}))
        )
    
    def _meta_from_dict(self, data: Dict[str, Any]) -> SLOMeta:
        """Create SLOMeta from dictionary"""
        return SLOMeta(
            turn_id=data.get("turn_id", 0),
            session_id=data.get("session_id", ""),
            timestamp=self._parse_datetime(data.get("timestamp")),
            persona=Persona(data.get("persona", Persona.ROARK)),
            cognitive_mode=CognitiveMode(data.get("cognitive_mode", CognitiveMode.RECONNAISSANCE)),
            parent_id=data.get("parent_id"),
            children_ids=data.get("children_ids", []),
            tags=data.get("tags", [])
        )
    
    def _node_from_dict(self, data: Dict[str, Any]) -> LogicNode:
        """Create LogicNode from dictionary"""
        return LogicNode(
            type=NodeType(data.get("type", NodeType.OBSERVATION)),
            label=data.get("label", ""),
            description=data.get("description", ""),
            content=data.get("content", ""),
            confidence=data.get("confidence", 0.5),
            evidence=data.get("evidence", []),
            created_at=self._parse_datetime(data.get("created_at"))
        )
    
    def _trace_from_dict(self, data: Dict[str, Any]) -> LogicTrace:
        """Create LogicTrace from dictionary"""
        return LogicTrace(
            parent_turn_id=data.get("parent_turn_id"),
            edge_type=data.get("edge_type", "DERIVES_FROM"),
            reasoning=data.get("reasoning", ""),
            validation=data.get("validation", False),
            timestamp=self._parse_datetime(data.get("timestamp"))
        )
    
    def _intent_from_dict(self, data: Dict[str, Any]) -> KineticIntent:
        """Create KineticIntent from dictionary"""
        return KineticIntent(
            target=data.get("target", ""),
            action=data.get("action", ""),
            tools=data.get("tools", []),
            scope=data.get("scope", []),
            risk_level=SafetyRiskLevel(data.get("risk_level", SafetyRiskLevel.LOW)),
            justification=data.get("justification", ""),
            timestamp=self._parse_datetime(data.get("timestamp"))
        )
    
    def collection_from_dict(self, data: Dict[str, Any]) -> SLOCollection:
        """Create SLOCollection from dictionary"""
        collection = SLOCollection(
            session_id=data.get("session_id", ""),
            created_at=self._parse_datetime(data.get("created_at"))
        )
        
        # Add SLOs
        slo_map = data.get("slo_map", {})
        for turn_id_str, slo_data in slo_map.items():
            try:
                turn_id = int(turn_id_str)
                slo = self.slo_from_dict(slo_data)
                collection.add_slo(slo)
            except (ValueError, TypeError) as e:
                self.logger.warning(f"Failed to parse SLO {turn_id_str}: {e}")
        
        # Add edges
        edges_data = data.get("edges", [])
        for edge_data in edges_data:
            try:
                edge = self._edge_from_dict(edge_data)
                collection.edges.append(edge)
            except (ValueError, TypeError) as e:
                self.logger.warning(f"Failed to parse edge: {e}")
        
        return collection
    
    def _edge_from_dict(self, data: Dict[str, Any]) -> SLOEdge:
        """Create SLOEdge from dictionary"""
        return SLOEdge(
            from_turn=data.get("from", 0),
            to_turn=data.get("to", 0),
            edge_type=data.get("edge_type", "DERIVES_FROM"),
            label=data.get("label", "derived from"),
            weight=data.get("weight", 1.0)
        )
    
    def vulnerability_from_dict(self, data: Dict[str, Any]) -> Vulnerability:
        """Create Vulnerability from dictionary"""
        return Vulnerability(
            id=data.get("id"),
            type=VulnerabilityType(data.get("type", VulnerabilityType.SQL_INJECTION)),
            severity=Severity(data.get("severity", Severity.LOW)),
            title=data.get("title", ""),
            description=data.get("description", ""),
            affected_url=data.get("affected_url", ""),
            payload=data.get("payload"),
            evidence=data.get("evidence", []),
            remediation=data.get("remediation", ""),
            references=data.get("references", []),
            discovered_at=self._parse_datetime(data.get("discovered_at")),
            cve_ids=data.get("cve_ids", []),
            cvss_score=data.get("cvss_score")
        )
    
    def asset_from_dict(self, data: Dict[str, Any]) -> Asset:
        """Create Asset from dictionary"""
        return Asset(
            id=data.get("id"),
            type=data.get("type", ""),
            value=data.get("value", ""),
            metadata=data.get("metadata", {}),
            discovered_at=self._parse_datetime(data.get("discovered_at")),
            tags=data.get("tags", []),
            status=data.get("status", "active")
        )
    
    def finding_from_dict(self, data: Dict[str, Any]) -> Finding:
        """Create Finding from dictionary"""
        finding = Finding(
            id=data.get("id"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            status=data.get("status", "new"),
            confidence=data.get("confidence", 0.5),
            created_at=self._parse_datetime(data.get("created_at")),
            updated_at=self._parse_datetime(data.get("updated_at"))
        )
        
        # Set optional fields
        vuln_data = data.get("vulnerability")
        if vuln_data:
            finding.vulnerability = self.vulnerability_from_dict(vuln_data)
        
        asset_data = data.get("asset")
        if asset_data:
            finding.asset = self.asset_from_dict(asset_data)
        
        target_data = data.get("target")
        if target_data:
            finding.target = self._target_from_dict(target_data)
        
        return finding
    
    def _target_from_dict(self, data: Dict[str, Any]) -> BountyTarget:
        """Create BountyTarget from dictionary"""
        return BountyTarget(
            program_name=data.get("program_name", ""),
            scope=data.get("scope", []),
            out_of_scope=data.get("out_of_scope", []),
            rewards=data.get("rewards", {}),
            start_date=self._parse_datetime(data.get("start_date")),
            end_date=self._parse_datetime(data.get("end_date")),
            platform=data.get("platform", ""),
            program_url=data.get("program_url", "")
        )
    
    def workflow_from_dict(self, data: Dict[str, Any]) -> BugHuntingWorkflow:
        """Create BugHuntingWorkflow from dictionary"""
        workflow = BugHuntingWorkflow(
            workflow_id=data.get("workflow_id"),
            session_id=data.get("session_id", ""),
            name=data.get("name", ""),
            target=data.get("target", ""),
            current_step_index=data.get("current_step_index", 0),
            status=data.get("status", "created"),
            created_at=self._parse_datetime(data.get("created_at")),
            steps=[self._step_from_dict(step_data) for step_data in data.get("steps", [])],
            started_at=self._parse_datetime(data.get("started_at")),
            completed_at=self._parse_datetime(data.get("completed_at"))
        )
        
        slo_collection_data = data.get("slo_collection")
        if slo_collection_data:
            workflow.slo_collection = self.collection_from_dict(slo_collection_data)
        
        return workflow
    
    def _step_from_dict(self, data: Dict[str, Any]) -> WorkflowStep:
        """Create WorkflowStep from dictionary"""
        return WorkflowStep(
            step_id=data.get("step_id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            cognitive_mode=CognitiveMode(data.get("cognitive_mode", CognitiveMode.RECONNAISSANCE)),
            expected_output=data.get("expected_output", ""),
            safety_requirements=data.get("safety_requirements", []),
            status=data.get("status", "pending"),
            started_at=self._parse_datetime(data.get("started_at")),
            completed_at=self._parse_datetime(data.get("completed_at")),
            slo_turn_ids=data.get("slo_turn_ids", [])
        )
    
    def _parse_datetime(self, dt_str: str) -> datetime:
        """Parse datetime string to datetime object"""
        if not dt_str:
            return datetime.now()
        
        try:
            # Handle various datetime formats
            if dt_str.endswith('Z'):
                dt_str = dt_str[:-1] + '+00:00'
            
            # Try ISO format first
            return datetime.fromisoformat(dt_str)
        except (ValueError, AttributeError):
            try:
                # Fallback to parsing as timestamp
                import time
                timestamp = float(dt_str)
                return datetime.fromtimestamp(timestamp)
            except (ValueError, TypeError):
                # Return current time as fallback
                self.logger.warning(f"Failed to parse datetime: {dt_str}, using current time")
                return datetime.now()


class SchemaValidator:
    """Validates SLO schemas for consistency"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def validate_slo_dict(self, data: Dict[str, Any]) -> bool:
        """Validate SLO dictionary structure"""
        required_fields = ['meta', 'node', 'trace', 'intent']
        
        for field in required_fields:
            if field not in data:
                self.logger.error(f"Missing required field: {field}")
                return False
        
        # Validate meta
        meta = data.get('meta', {})
        required_meta_fields = ['turn_id', 'session_id', 'persona', 'cognitive_mode']
        for field in required_meta_fields:
            if field not in meta:
                self.logger.error(f"Missing required meta field: {field}")
                return False
        
        # Validate node
        node = data.get('node', {})
        required_node_fields = ['type', 'label']
        for field in required_node_fields:
            if field not in node:
                self.logger.error(f"Missing required node field: {field}")
                return False
        
        return True
    
    def validate_enum_values(self, data: Dict[str, Any]) -> bool:
        """Validate enum values in SLO data"""
        # Validate NodeType
        if 'node' in data and 'type' in data['node']:
            try:
                NodeType(data['node']['type'])
            except ValueError:
                self.logger.error(f"Invalid NodeType: {data['node']['type']}")
                return False
        
        # Validate CognitiveMode
        if 'meta' in data and 'cognitive_mode' in data['meta']:
            try:
                CognitiveMode(data['meta']['cognitive_mode'])
            except ValueError:
                self.logger.error(f"Invalid CognitiveMode: {data['meta']['cognitive_mode']}")
                return False
        
        # Validate Persona
        if 'meta' in data and 'persona' in data['meta']:
            try:
                Persona(data['meta']['persona'])
            except ValueError:
                self.logger.error(f"Invalid Persona: {data['meta']['persona']}")
                return False
        
        # Validate SafetyRiskLevel
        if 'intent' in data and 'risk_level' in data['intent']:
            try:
                SafetyRiskLevel(data['intent']['risk_level'])
            except ValueError:
                self.logger.error(f"Invalid SafetyRiskLevel: {data['intent']['risk_level']}")
                return False
        
        return True


# Global instances
_global_encoder = SLOEncoder()
_global_decoder = SLODecoder()
_global_validator = SchemaValidator()


def get_slo_encoder() -> SLOEncoder:
    """Get global SLO encoder instance"""
    return _global_encoder


def get_slo_decoder() -> SLODecoder:
    """Get global SLO decoder instance"""
    return _global_decoder


def get_schema_validator() -> SchemaValidator:
    """Get global schema validator instance"""
    return _global_validator


def slo_to_json(slo: StandardizedLogicObject) -> str:
    """Convert SLO to JSON string"""
    encoder = get_slo_encoder()
    return json.dumps(encoder.slo_to_dict(slo), indent=2)


def json_to_slo(json_str: str) -> Optional[StandardizedLogicObject]:
    """Convert JSON string to SLO"""
    try:
        data = json.loads(json_str)
        decoder = get_slo_decoder()
        validator = get_schema_validator()
        
        if validator.validate_slo_dict(data) and validator.validate_enum_values(data):
            return decoder.slo_from_dict(data)
        else:
            return None
    except (json.JSONDecodeError, ValueError) as e:
        logging.error(f"Failed to convert JSON to SLO: {e}")
        return None


def validate_slo_json(json_str: str) -> bool:
    """Validate JSON string as SLO"""
    try:
        data = json.loads(json_str)
        validator = get_schema_validator()
        return validator.validate_slo_dict(data) and validator.validate_enum_values(data)
    except json.JSONDecodeError:
        return False

