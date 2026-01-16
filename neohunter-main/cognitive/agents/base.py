"""
Base Cognitive Agent for NeoHunter Bug Hunting Framework
Provides foundation for all specialized bug hunting agents
"""

import logging
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

from ..schemas.slo import (
    StandardizedLogicObject, SLOCollection, SessionContext, 
    CognitiveMode, Persona, SafetyRiskLevel, KineticIntent,
    SLOMeta, LogicNode, LogicTrace, Finding, Vulnerability,
    Asset, NodeType, WorkflowStep
)
from ..bridge.ipc_client import get_ipc_client
from ..bridge.serializer import get_slo_encoder


@dataclass
class AgentConfig:
    """Configuration for cognitive agents"""
    name: str
    version: str = "1.0.0"
    max_context_size: int = 100
    timeout_seconds: int = 300
    retry_attempts: int = 3
    safety_level: SafetyRiskLevel = SafetyRiskLevel.MEDIUM
    auto_approve_low_risk: bool = True
    require_justification: bool = True
    enable_learning: bool = True
    save_artifacts: bool = True


class BugHuntingAgent(ABC):
    """Base class for all bug hunting cognitive agents"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.session_context: Optional[SessionContext] = None
        self.slo_collection: Optional[SLOCollection] = None
        self.findings: List[Finding] = []
        self.assets: List[Asset] = []
        self.is_active = False
        self.last_activity = datetime.now()
        
    async def initialize(self, session_context: SessionContext) -> bool:
        """Initialize the agent with a session context"""
        try:
            self.session_context = session_context
            self.slo_collection = SLOCollection(session_id=session_context.session_id)
            self.is_active = True
            
            self.logger.info(f"Agent {self.config.name} initialized for session {session_context.session_id}")
            
            # Send initialization SLO
            await self._create_slo(
                node_type=NodeType.OBSERVATION,
                label=f"{self.config.name} Initialized",
                description=f"Agent {self.config.name} has been initialized for bug hunting session",
                confidence=1.0,
                intent_action="initialize",
                intent_tools=["cognitive_engine"]
            )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}")
            return False
    
    async def analyze_target(self, target: str, scope: List[str] = None) -> List[StandardizedLogicObject]:
        """
        Main analysis method - must be implemented by specific agents
        Returns list of SLOs generated during analysis
        """
        if not self.is_active:
            raise RuntimeError("Agent is not initialized")
        
        self.last_activity = datetime.now()
        
        try:
            # Update session context
            if scope and self.session_context:
                self.session_context.scope = scope
            
            # Validate target with safety guardian
            safety_result = await self._validate_target_safety(target)
            if not safety_result[0]:
                raise SecurityError(f"Target validation failed: {safety_result[1]}")
            
            # Execute the specific analysis
            slos = await self._execute_analysis(target, scope or [])
            
            # Send SLOs to backend
            await self._send_slos_to_backend(slos)
            
            # Update findings based on SLOs
            await self._extract_findings_from_slos(slos)
            
            return slos
            
        except Exception as e:
            self.logger.error(f"Analysis failed for target {target}: {e}")
            await self._handle_analysis_error(target, e)
            raise
    
    async def _execute_analysis(self, target: str, scope: List[str]) -> List[StandardizedLogicObject]:
        """Execute the specific analysis logic - to be implemented by subclasses"""
        raise NotImplementedError("Subclasses must implement _execute_analysis")
    
    async def _create_slo(
        self,
        node_type: NodeType,
        label: str,
        description: str = "",
        content: str = "",
        confidence: float = 0.5,
        evidence: List[str] = None,
        intent_action: str = "",
        intent_tools: List[str] = None,
        parent_turn_id: int = None
    ) -> StandardizedLogicObject:
        """Create a new SLO with proper metadata"""
        
        if not self.session_context:
            raise RuntimeError("Agent not initialized")
        
        # Generate turn ID
        turn_id = len(self.slo_collection.slo_map) + 1 if self.slo_collection else 1
        
        # Create intent
        intent = KineticIntent(
            target=self.session_context.target,
            action=intent_action or "analyze",
            tools=intent_tools or [self.config.name],
            scope=self.session_context.scope,
            risk_level=self._assess_action_risk(intent_action or "analyze"),
            justification=f"Generated by {self.config.name} agent"
        )
        
        # Create metadata
        meta = SLOMeta(
            turn_id=turn_id,
            session_id=self.session_context.session_id,
            persona=self.session_context.persona,
            cognitive_mode=self.session_context.cognitive_mode,
            parent_id=parent_turn_id,
            tags=[self.config.name, node_type.value.lower()]
        )
        
        # Create logic node
        node = LogicNode(
            type=node_type,
            label=label,
            description=description,
            content=content,
            confidence=confidence,
            evidence=evidence or []
        )
        
        # Create trace
        trace = LogicTrace(
            parent_turn_id=parent_turn_id,
            edge_type="GENERATED_BY" if parent_turn_id else "ROOT",
            reasoning=f"SLO generated by {self.config.name} agent",
            validation=False
        )
        
        # Create SLO
        slo = StandardizedLogicObject(
            meta=meta,
            node=node,
            trace=trace,
            intent=intent
        )
        
        # Add to collection
        if self.slo_collection:
            self.slo_collection.add_slo(slo)
        
        self.logger.debug(f"Created SLO {turn_id}: {label}")
        return slo
    
    async def _send_slos_to_backend(self, slos: List[StandardizedLogicObject]):
        """Send SLOs to Go backend via IPC"""
        ipc_client = get_ipc_client()
        if not ipc_client:
            self.logger.warning("No IPC client available for sending SLOs")
            return
        
        for slo in slos:
            try:
                success = ipc_client.send_slo(slo)
                if not success:
                    self.logger.warning(f"Failed to send SLO {slo.meta.turn_id}")
            except Exception as e:
                self.logger.error(f"Error sending SLO {slo.meta.turn_id}: {e}")
    
    async def _validate_target_safety(self, target: str) -> Tuple[bool, str]:
        """Validate target with safety guardian"""
        # This would call the Go safety guardian via IPC
        # For now, return safe default
        return True, "Target validation passed"
    
    def _assess_action_risk(self, action: str) -> SafetyRiskLevel:
        """Assess risk level of an action"""
        high_risk_actions = ["exploit", "inject", "bypass", "upload", "execute"]
        medium_risk_actions = ["scan", "probe", "fuzz", "brute"]
        
        action_lower = action.lower()
        
        if any(hra in action_lower for hra in high_risk_actions):
            return SafetyRiskLevel.HIGH
        elif any(mra in action_lower for mra in medium_risk_actions):
            return SafetyRiskLevel.MEDIUM
        else:
            return SafetyRiskLevel.LOW
    
    async def _extract_findings_from_slos(self, slos: List[StandardizedLogicObject]):
        """Extract findings from generated SLOs"""
        for slo in slos:
            # Look for high-confidence results that might indicate vulnerabilities
            if slo.node.confidence > 0.7 and slo.node.type in [NodeType.RESULT, NodeType.CONCLUSION]:
                finding = Finding(
                    title=f"Potential finding from {slo.node.label}",
                    description=slo.node.description,
                    confidence=slo.node.confidence,
                    status="preliminary"
                )
                
                # Add evidence from SLO
                if slo.node.evidence:
                    finding.description += f"\n\nEvidence: {'; '.join(slo.node.evidence)}"
                
                self.findings.append(finding)
    
    async def _handle_analysis_error(self, target: str, error: Exception):
        """Handle analysis errors"""
        await self._create_slo(
            node_type=NodeType.RESULT,
            label="Analysis Error",
            description=f"Analysis failed for target {target}: {str(error)}",
            confidence=1.0,
            intent_action="error_handling"
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "name": self.config.name,
            "version": self.config.version,
            "is_active": self.is_active,
            "session_id": self.session_context.session_id if self.session_context else None,
            "slo_count": len(self.slo_collection.slo_map) if self.slo_collection else 0,
            "findings_count": len(self.findings),
            "assets_count": len(self.assets),
            "last_activity": self.last_activity.isoformat(),
            "cognitive_mode": self.session_context.cognitive_mode.value if self.session_context else None,
            "persona": self.session_context.persona.value if self.session_context else None
        }
    
    async def shutdown(self):
        """Shutdown the agent gracefully"""
        if self.is_active:
            self.is_active = False
            
            # Create shutdown SLO
            await self._create_slo(
                node_type=NodeType.CONCLUSION,
                label=f"{self.config.name} Shutdown",
                description=f"Agent {self.config.name} has been shut down",
                confidence=1.0,
                intent_action="shutdown"
            )
            
            self.logger.info(f"Agent {self.config.name} shut down gracefully")


class SecurityError(Exception):
    """Raised when security validation fails"""
    pass


class AgentTimeoutError(Exception):
    """Raised when agent operation times out"""
    pass


class CognitiveWorkflow:
    """Orchestrates multiple agents in a bug hunting workflow"""
    
    def __init__(self):
        self.agents: Dict[str, BugHuntingAgent] = {}
        self.active_workflow: Optional[str] = None
        self.workflow_steps: List[WorkflowStep] = []
        self.current_step_index = 0
        self.logger = logging.getLogger(__name__)
    
    def register_agent(self, agent: BugHuntingAgent):
        """Register an agent with the workflow"""
        self.agents[agent.config.name] = agent
        self.logger.info(f"Registered agent: {agent.config.name}")
    
    async def execute_workflow(
        self, 
        session_context: SessionContext,
        workflow_name: str = "standard_bug_hunt"
    ) -> Dict[str, Any]:
        """Execute the complete bug hunting workflow"""
        
        try:
            self.active_workflow = workflow_name
            
            # Define workflow steps
            self.workflow_steps = [
                WorkflowStep(
                    name="reconnaissance",
                    description="Surface enumeration and target discovery",
                    cognitive_mode=CognitiveMode.RECONNAISSANCE,
                    expected_output="List of discovered subdomains, ports, and services"
                ),
                WorkflowStep(
                    name="analysis", 
                    description="Attack surface analysis and assumption mining",
                    cognitive_mode=CognitiveMode.ANALYSIS,
                    expected_output="Identified attack vectors and security assumptions"
                ),
                WorkflowStep(
                    name="invariant_generation",
                    description="Formalize security invariants and test them",
                    cognitive_mode=CognitiveMode.INVARIANT_GEN,
                    expected_output="Formal security invariants with test results"
                ),
                WorkflowStep(
                    name="exploitation",
                    description="Attempt to exploit discovered vulnerabilities",
                    cognitive_mode=CognitiveMode.EXPLOITATION,
                    expected_output="Confirmed vulnerabilities with proof of concept"
                )
            ]
            
            results = {
                "workflow_id": workflow_name,
                "session_id": session_context.session_id,
                "steps_completed": 0,
                "total_steps": len(self.workflow_steps),
                "findings": [],
                "assets": [],
                "slo_count": 0,
                "start_time": datetime.now().isoformat()
            }
            
            # Initialize all agents
            for agent in self.agents.values():
                if not await agent.initialize(session_context):
                    raise RuntimeError(f"Failed to initialize agent {agent.config.name}")
            
            # Execute each step
            for i, step in enumerate(self.workflow_steps):
                self.current_step_index = i
                step.started_at = datetime.now()
                
                try:
                    # Execute step with appropriate agent
                    agent = self._get_agent_for_step(step)
                    slos = await agent.analyze_target(
                        session_context.target, 
                        session_context.scope
                    )
                    
                    step.status = "completed"
                    step.completed_at = datetime.now()
                    step.slo_turn_ids = [slo.meta.turn_id for slo in slos]
                    
                    # Aggregate results
                    results["steps_completed"] += 1
                    results["findings"].extend(agent.findings)
                    results["assets"].extend(agent.assets)
                    results["slo_count"] += len(slos)
                    
                    self.logger.info(f"Completed step {i+1}/{len(self.workflow_steps)}: {step.name}")
                    
                except Exception as e:
                    step.status = "failed"
                    self.logger.error(f"Failed step {i+1}/{len(self.workflow_steps)}: {step.name} - {e}")
                    results["error"] = str(e)
                    break
            
            results["end_time"] = datetime.now().isoformat()
            return results
            
        finally:
            # Shutdown all agents
            for agent in self.agents.values():
                await agent.shutdown()
            
            self.active_workflow = None
    
    def _get_agent_for_step(self, step: WorkflowStep) -> BugHuntingAgent:
        """Get the appropriate agent for a workflow step"""
        step_agent_mapping = {
            "reconnaissance": "recon_cartographer",
            "analysis": "boundary_mapper", 
            "invariant_generation": "invariant_generator",
            "exploitation": "protocol_mutator"
        }
        
        agent_name = step_agent_mapping.get(step.name)
        if agent_name and agent_name in self.agents:
            return self.agents[agent_name]
        
        # Fallback to first available agent
        if self.agents:
            return next(iter(self.agents.values()))
        
        raise RuntimeError("No agents available for workflow")
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status"""
        return {
            "active_workflow": self.active_workflow,
            "current_step": self.current_step_index,
            "total_steps": len(self.workflow_steps),
            "step_progress": f"{self.current_step_index}/{len(self.workflow_steps)}",
            "registered_agents": list(self.agents.keys())
        }


# Global workflow instance
_global_workflow = None
_workflow_lock = asyncio.Lock()


def get_cognitive_workflow() -> CognitiveWorkflow:
    """Get the global cognitive workflow instance"""
    global _global_workflow
    if _global_workflow is None:
        _global_workflow = CognitiveWorkflow()
    return _global_workflow


async def execute_bug_hunting_workflow(
    session_context: SessionContext,
    agents: List[BugHuntingAgent] = None
) -> Dict[str, Any]:
    """Execute a complete bug hunting workflow"""
    
    workflow = get_cognitive_workflow()
    
    # Register agents if provided
    if agents:
        for agent in agents:
            workflow.register_agent(agent)
    
    # Execute workflow
    return await workflow.execute_workflow(session_context)
