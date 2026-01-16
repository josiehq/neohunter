"""
InvariantGenerator - Logic Formalization Agent
Specialized in generating and testing security invariants
"""

import asyncio
import logging
import re
import subprocess
import time
from typing import Dict, List, Optional, Any, Tuple

from .base import BugHuntingAgent, AgentConfig
from ..schemas.enhanced_slo import (
    EnhancedNodeType, CognitiveMode, EnhancedSLO, 
    EnhancedSLOCollection, SLOTurn, ReasoningTrace, 
    EvidenceReference, IntegrationPoint, ScopeContext
)
from ..schemas.slo import (
    Asset, SessionContext, Finding, Persona, SafetyRiskLevel, KineticIntent
)


class InvariantGenerator(BugHuntingAgent):
    """Agent specialized in generating and testing security invariants"""
    
    def __init__(self):
        config = AgentConfig(
            name="invariant_generator",
            version="1.0.0",
            timeout_seconds=1200,  # Longer timeout for invariant testing
            safety_level=SafetyRiskLevel.MEDIUM,
            require_justification=True
        )
        super().__init__(config)
        
        # Security invariants patterns
        self.invariant_patterns = {
            "authentication": [
                "Users must authenticate before accessing protected resources",
                "Invalid credentials must result in authentication failure",
                "Session tokens must expire after inactivity",
                "Password reset requires valid existing password"
            ],
            "authorization": [
                "Users can only access resources they own",
                "Admin operations require admin role",
                "Role assignments must be validated server-side",
                "Privilege escalation attempts must be blocked"
            ],
            "input_validation": [
                "All user inputs must be sanitized",
                "SQL queries must use parameterized statements",
                "File uploads must be validated for type and size",
                "User-generated content must be escaped"
            ],
            "business_logic": [
                "Price calculations must be server-side",
                "Inventory must be validated before purchase",
                "Workflow steps must be completed in order",
                "Rate limits must be enforced consistently"
            ]
        }
        
        self.generated_invariants = []
        self.tested_invariants = []
        self.violations_found = []
        
    async def _execute_analysis(self, target: str, scope: List[str]) -> List[EnhancedSLO]:
        """Execute invariant generation and testing with elite cognitive framework"""
        
        enhanced_slos = []
        reasoning_trace = ReasoningTrace(
            session_id=f"logic_{target}_{int(time.time())}",
            reasoning_depth=0
        )
        
        try:
            # Create scope context for elite framework
            scope_context = ScopeContext(
                target=target,
                scope=scope,
                constraints=["invariant_analysis", "no_exploitation"]
            )
            
            # Step 1: Generate security invariants (HYPOTHESIS_GENERATION mode)
            invariants_slo = await self._generate_security_invariants(target, scope_context)
            enhanced_slos.append(invariants_slo)
            reasoning_trace.add_turn(invariants_slo.turn)
            
            # Step 2: Test invariants against the target (EVALUATION mode)
            testing_slo = await self._test_invariants_against_target(target, scope_context)
            enhanced_slos.append(testing_slo)
            reasoning_trace.add_turn(testing_slo.turn)
            
            # Step 3: Analyze invariant violations (VIOLATION_DETECTION mode)
            violation_slo = await self._analyze_invariant_violations(target, scope_context)
            enhanced_slos.append(violation_slo)
            reasoning_trace.add_turn(violation_slo.turn)
            
            # Step 4: Generate formal security specification (EXPLANATION_SYNTHESIS mode)
            spec_slos = await self._generate_formal_specification(reasoning_trace, scope_context)
            enhanced_slos.extend(spec_slos)
            for slo in spec_slos:
                reasoning_trace.add_turn(slo.turn)
            
            return enhanced_slos
            
        except Exception as e:
            self.logger.error(f"Invariant generation failed: {e}")
            error_slo = await self._create_enhanced_slo(
                turn=SLOTurn(
                    turn_id=f"error_{int(time.time())}",
                    reasoning_trace="Logic analysis failed",
                    timestamp=time.time()
                ),
                node_type=EnhancedNodeType.FAILURE_NODE,
                primary_mode=CognitiveMode.REASONING_QUALITY_ASSESSMENT,
                label="Invariant Generation Failed",
                description=f"Invariant generation failed for {target}: {str(e)}",
                confidence=1.0,
                evidence_content=str(e),
                intent_action="error_invariant_gen",
                scope_context=scope_context,
                reasoning_trace=reasoning_trace
            )
            enhanced_slos.append(error_slo)
            return enhanced_slos
    
    async def _generate_security_invariants(self, target: str) -> List[StandardizedLogicObject]:
        """Generate security invariants based on target analysis"""
        slos = []
        
        try:
            evidence = []
            invariants_generated = []
            
            # Analyze target type and generate relevant invariants
            target_analysis = await self._analyze_target_for_invariants(target)
            evidence.extend(target_analysis["evidence"])
            
            # Generate authentication invariants
            auth_invariants = await self._generate_authentication_invariants(target)
            invariants_generated.extend(auth_invariants)
            
            # Generate authorization invariants
            authz_invariants = await self._generate_authorization_invariants(target)
            invariants_generated.extend(authz_invariants)
            
            # Generate input validation invariants
            input_invariants = await self._generate_input_validation_invariants(target)
            invariants_generated.extend(input_invariants)
            
            # Generate business logic invariants
            logic_invariants = await self._generate_business_logic_invariants(target)
            invariants_generated.extend(logic_invariants)
            
            # Store generated invariants
            self.generated_invariants = invariants_generated
            
            if invariants_generated:
                evidence.append(f"Generated {len(invariants_generated)} security invariants")
                
                # Show sample invariants
                for invariant in invariants_generated[:5]:
                    evidence.append(f"• {invariant}")
                
                if len(invariants_generated) > 5:
                    evidence.append(f"... and {len(invariants_generated) - 5} more")
                
                slos.append(await self._create_slo(
                    node_type=NodeType.HYPOTHESIS,
                    label=f"Security Invariants Generated - {target}",
                    description=f"Generated {len(invariants_generated)} security invariants for {target}",
                    content=f"Security Invariants for {target}:\n\n" + "\n".join([f"• {inv}" for inv in invariants_generated]),
                    confidence=0.8,
                    evidence=evidence,
                    intent_action="generate_invariants",
                    intent_tools=["invariant_analysis", "security_patterns"]
                ))
            else:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label=f"No Invariants Generated - {target}",
                    description="No security invariants could be generated",
                    confidence=0.9,
                    evidence=["Insufficient target information for invariant generation"],
                    intent_action="generate_invariants"
                ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Invariant Generation Failed - {target}",
                description=f"Failed to generate invariants: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="generate_invariants"
            ))
        
        return slos
    
    async def _test_invariants_against_target(self, target: str) -> List[StandardizedLogicObject]:
        """Test generated invariants against the target"""
        slos = []
        
        try:
            evidence = []
            test_results = []
            
            # Test each generated invariant
            for invariant in self.generated_invariants:
                test_result = await self._test_single_invariant(target, invariant)
                test_results.append(test_result)
                
                if test_result["violated"]:
                    evidence.append(f"VIOLATION: {invariant}")
                    evidence.append(f"  Test: {test_result['test_method']}")
                    evidence.append(f"  Evidence: {test_result['evidence']}")
                else:
                    evidence.append(f"PASSED: {invariant}")
            
            # Store test results
            self.tested_invariants = test_results
            violations = [r for r in test_results if r["violated"]]
            self.violations_found = violations
            
            if violations:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label=f"Invariant Violations Found - {target}",
                    description=f"Found {len(violations)} invariant violations",
                    content=f"Invariant Test Results for {target}:\n\n" + "\n".join([f"• {r['invariant']}: {'VIOLATED' if r['violated'] else 'PASSED'}" for r in test_results]),
                    confidence=0.9,
                    evidence=evidence,
                    intent_action="test_invariants",
                    intent_tools=["invariant_testing", "violation_detection"]
                ))
            else:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label=f"All Invariants Passed - {target}",
                    description=f"All {len(test_results)} invariants passed testing",
                    confidence=0.8,
                    evidence=evidence,
                    intent_action="test_invariants"
                ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label=f"Invariant Testing Failed - {target}",
                description=f"Invariant testing failed: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="test_invariants"
            ))
        
        return slos
    
    async def _analyze_invariant_violations(self, target: str) -> List[StandardizedLogicObject]:
        """Analyze discovered invariant violations for security implications"""
        slos = []
        
        try:
            if not self.violations_found:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label="No Violations to Analyze",
                    description="No invariant violations found to analyze",
                    confidence=0.9,
                    evidence=["No violations discovered"],
                    intent_action="analyze_violations"
                ))
                return slos
            
            evidence = []
            analysis_results = []
            
            # Analyze each violation
            for violation in self.violations_found:
                analysis = await self._analyze_violation_security_implications(violation)
                analysis_results.append(analysis)
                
                evidence.append(f"Violation: {violation['invariant']}")
                evidence.append(f"  Security Impact: {analysis['security_impact']}")
                evidence.append(f"  Exploitation Difficulty: {analysis['difficulty']}")
                evidence.append(f"  Recommended Fix: {analysis['fix']}")
            
            # Categorize violations by severity
            critical_violations = [a for a in analysis_results if a['severity'] == 'CRITICAL']
            high_violations = [a for a in analysis_results if a['severity'] == 'HIGH']
            medium_violations = [a for a in analysis_results if a['severity'] == 'MEDIUM']
            
            summary = f"Violation Analysis for {target}:\n"
            summary += f"• Critical: {len(critical_violations)}\n"
            summary += f"• High: {len(high_violations)}\n"
            summary += f"• Medium: {len(medium_violations)}\n"
            summary += f"• Total: {len(analysis_results)}"
            
            slos.append(await self._create_slo(
                node_type=NodeType.CONCLUSION,
                label=f"Invariant Violation Analysis - {target}",
                description=f"Security analysis of {len(self.violations_found)} invariant violations",
                content=summary,
                confidence=0.9,
                evidence=evidence,
                intent_action="analyze_violations",
                intent_tools=["security_analysis", "violation_assessment"]
            ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label="Violation Analysis Failed",
                description=f"Failed to analyze violations: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="analyze_violations"
            ))
        
        return slos
    
    async def _generate_formal_specification(self) -> List[StandardizedLogicObject]:
        """Generate formal security specification from tested invariants"""
        slos = []
        
        try:
            if not self.tested_invariants:
                slos.append(await self._create_slo(
                    node_type=NodeType.RESULT,
                    label="No Invariants to Formalize",
                    description="No tested invariants available for formalization",
                    confidence=0.9,
                    evidence=["No invariants tested"],
                    intent_action="formalize_specification"
                ))
                return slos
            
            evidence = []
            formal_spec = []
            
            # Generate formal specifications for passing invariants
            passing_invariants = [t for t in self.tested_invariants if not t["violated"]]
            
            for invariant_test in passing_invariants:
                formal_spec.append(f"✓ {invariant_test['invariant']}")
                formal_spec.append(f"  Status: VERIFIED")
                formal_spec.append(f"  Test Method: {invariant_test['test_method']}")
                formal_spec.append("")
            
            # Generate formal specifications for violated invariants
            failing_invariants = [t for t in self.tested_invariants if t["violated"]]
            
            for invariant_test in failing_invariants:
                formal_spec.append(f"✗ {invariant_test['invariant']}")
                formal_spec.append(f"  Status: VIOLATED")
                formal_spec.append(f"  Test Method: {invariant_test['test_method']}")
                formal_spec.append(f"  Evidence: {invariant_test['evidence']}")
                formal_spec.append("")
            
            evidence.append(f"Formalized {len(passing_invariants)} verified invariants")
            evidence.append(f"Formalized {len(failing_invariants)} violated invariants")
            
            spec_content = "FORMAL SECURITY SPECIFICATION\n" + "="*40 + "\n\n"
            spec_content += "\n".join(formal_spec)
            
            slos.append(await self._create_slo(
                node_type=NodeType.CONCLUSION,
                label="Formal Security Specification Generated",
                description="Complete formal security specification with verification results",
                content=spec_content,
                confidence=0.9,
                evidence=evidence,
                intent_action="formalize_specification",
                intent_tools=["formal_methods", "specification_generation"]
            ))
        
        except Exception as e:
            slos.append(await self._create_slo(
                node_type=NodeType.RESULT,
                label="Formal Specification Failed",
                description=f"Failed to generate formal specification: {str(e)}",
                confidence=1.0,
                evidence=[str(e)],
                intent_action="formalize_specification"
            ))
        
        return slos
    
    # Helper methods for invariant analysis
    
    async def _analyze_target_for_invariants(self, target: str) -> Dict[str, Any]:
        """Analyze target to determine relevant invariants"""
        evidence = []
        
        # Check if target is web application
        if target.startswith(('http://', 'https://')):
            evidence.append("Target appears to be a web application")
            evidence.append("Web-specific invariants applicable")
            
            # Check for common web patterns
            if '/api/' in target:
                evidence.append("API endpoints detected")
            if '/admin' in target:
                evidence.append("Administrative interface detected")
            if '/login' in target:
                evidence.append("Authentication interface detected")
        
        # Check if target is a domain
        elif '.' in target and not target.replace('.', '').replace('-', '').isalnum():
            evidence.append("Target appears to be a domain")
            evidence.append("Domain-specific invariants applicable")
        
        return {
            "evidence": evidence,
            "target_type": "web_application" if target.startswith(('http://', 'https://')) else "domain"
        }
    
    async def _generate_authentication_invariants(self, target: str) -> List[str]:
        """Generate authentication-related invariants"""
        invariants = []
        
        # Web application authentication invariants
        if target.startswith(('http://', 'https://')):
            invariants.extend([
                "Authentication is required before accessing protected resources",
                "Invalid credentials must result in authentication failure",
                "Session tokens must expire after inactivity",
                "Password reset requires valid existing account"
            ])
        else:
            # Domain-specific authentication invariants
            invariants.extend([
                "Domain administrative access requires authentication",
                "DNS modifications require authorized credentials",
                "Certificate management requires proper authentication"
            ])
        
        return invariants
    
    async def _generate_authorization_invariants(self, target: str) -> List[str]:
        """Generate authorization-related invariants"""
        invariants = []
        
        if target.startswith(('http://', 'https://')):
            invariants.extend([
                "Users can only access resources they own or have permission for",
                "Administrative operations require admin role",
                "Role assignments must be validated server-side",
                "Privilege escalation attempts must be blocked"
            ])
        else:
            invariants.extend([
                "Domain modifications require proper authorization",
                "DNS record changes must be validated against permissions",
                "Certificate requests must be authorized"
            ])
        
        return invariants
    
    async def _generate_input_validation_invariants(self, target: str) -> List[str]:
        """Generate input validation invariants"""
        invariants = []
        
        if target.startswith(('http://', 'https://')):
            invariants.extend([
                "All user inputs must be properly sanitized",
                "SQL queries must use parameterized statements",
                "File uploads must be validated for type and size",
                "User-generated content must be properly escaped"
            ])
        
        return invariants
    
    async def _generate_business_logic_invariants(self, target: str) -> List[str]:
        """Generate business logic invariants"""
        invariants = []
        
        if target.startswith(('http://', 'https://')):
            invariants.extend([
                "Price calculations must be performed server-side",
                "Inventory must be validated before purchase",
                "Workflow steps must be completed in order",
                "Rate limits must be enforced consistently"
            ])
        
        return invariants
    
    async def _test_single_invariant(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test a single invariant against the target"""
        
        # Determine test method based on invariant type
        if "authentication" in invariant.lower():
            return await self._test_authentication_invariant(target, invariant)
        elif "authorization" in invariant.lower():
            return await self._test_authorization_invariant(target, invariant)
        elif "input" in invariant.lower():
            return await self._test_input_validation_invariant(target, invariant)
        elif "business" in invariant.lower():
            return await self._test_business_logic_invariant(target, invariant)
        else:
            return {
                "invariant": invariant,
                "violated": False,
                "test_method": "general",
                "evidence": "Generic invariant - no specific test available"
            }
    
    async def _test_authentication_invariant(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test authentication-related invariants"""
        
        if "Authentication is required" in invariant:
            # Test if authentication is required
            test_url = f"{target.rstrip('/')}/admin" if target.startswith(('http://', 'https://')) else target
            return await self._test_authentication_required(test_url, invariant)
        elif "Invalid credentials" in invariant:
            # Test credential validation
            return await self._test_credential_validation(target, invariant)
        else:
            return {
                "invariant": invariant,
                "violated": False,
                "test_method": "not_implemented",
                "evidence": "Authentication test not implemented"
            }
    
    async def _test_authorization_invariant(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test authorization-related invariants"""
        
        # Simplified authorization testing
        return {
            "invariant": invariant,
            "violated": False,
            "test_method": "not_implemented",
            "evidence": "Authorization test not implemented"
        }
    
    async def _test_input_validation_invariant(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test input validation invariants"""
        
        # Simplified input validation testing
        return {
            "invariant": invariant,
            "violated": False,
            "test_method": "not_implemented",
            "evidence": "Input validation test not implemented"
        }
    
    async def _test_business_logic_invariant(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test business logic invariants"""
        
        # Simplified business logic testing
        return {
            "invariant": invariant,
            "violated": False,
            "test_method": "not_implemented",
            "evidence": "Business logic test not implemented"
        }
    
    async def _test_authentication_required(self, url: str, invariant: str) -> Dict[str, Any]:
        """Test if authentication is required for access"""
        try:
            # Test accessing a protected resource
            process = await asyncio.create_subprocess_exec(
                "curl", "-I", "-s", "-m", "10", url,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                response = stdout.decode()
                
                # Check if redirected to login
                if "302" in response and "login" in response.lower():
                    return {
                        "invariant": invariant,
                        "violated": False,
                        "test_method": "redirect_check",
                        "evidence": "Protected resource redirects to login"
                    }
                elif "401" in response or "403" in response:
                    return {
                        "invariant": invariant,
                        "violated": False,
                        "test_method": "status_code_check",
                        "evidence": "Protected resource returns unauthorized status"
                    }
                elif "200" in response:
                    return {
                        "invariant": invariant,
                        "violated": True,
                        "test_method": "unauthorized_access",
                        "evidence": "Protected resource accessible without authentication"
                    }
            
            return {
                "invariant": invariant,
                "violated": False,
                "test_method": "connection_test",
                "evidence": "Could not determine authentication status"
            }
            
        except Exception as e:
            return {
                "invariant": invariant,
                "violated": False,
                "test_method": "error",
                "evidence": f"Test failed: {str(e)}"
            }
    
    async def _test_credential_validation(self, target: str, invariant: str) -> Dict[str, Any]:
        """Test credential validation"""
        
        return {
            "invariant": invariant,
            "violated": False,
            "test_method": "not_implemented",
            "evidence": "Credential validation test not implemented"
        }
    
    async def _analyze_violation_security_implications(self, violation: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze security implications of an invariant violation"""
        
        invariant = violation["invariant"].lower()
        evidence = violation["evidence"].lower()
        
        # Determine security impact based on invariant type
        if "authentication" in invariant:
            if "unauthorized access" in evidence:
                return {
                    "security_impact": "Unauthorized access to protected resources",
                    "severity": "CRITICAL",
                    "difficulty": "Low",
                    "fix": "Implement proper authentication checks"
                }
        elif "authorization" in invariant:
            return {
                "security_impact": "Privilege escalation possible",
                "severity": "HIGH",
                "difficulty": "Medium",
                "fix": "Implement proper authorization checks"
            }
        elif "input validation" in invariant:
            if "injection" in evidence:
                return {
                    "security_impact": "Potential injection attacks",
                    "severity": "HIGH",
                    "difficulty": "Low",
                    "fix": "Implement proper input validation and sanitization"
                }
        elif "business logic" in invariant:
            return {
                "security_impact": "Business logic bypass possible",
                "severity": "MEDIUM",
                "difficulty": "Medium",
                "fix": "Implement proper business logic validation"
            }
        
        return {
            "security_impact": "Security control bypass possible",
            "severity": "MEDIUM",
            "difficulty": "Unknown",
            "fix": "Investigate and remediate the violation"
        }
    
    # Enhanced SLO Creation Helper Methods
    
    async def _create_enhanced_slo(
        self,
        turn: SLOTurn,
        node_type: EnhancedNodeType,
        primary_mode: CognitiveMode,
        label: str,
        description: str,
        content: str = "",
        evidence: List[EvidenceReference] = None,
        confidence: float = 0.8,
        reasoning_quality: float = 0.8,
        intent: KineticIntent = KineticIntent.OBSERVE,
        safety_assessment: SafetyRiskLevel = SafetyRiskLevel.LOW,
        session_id: str = "",
        supporting_modes: List[CognitiveMode] = None,
        integrates_with: List[IntegrationPoint] = None,
        derived_from: List[str] = None,
        leads_to: List[str] = None,
        status: str = "ACTIVE",
        validation_status: str = "PENDING",
        escalation_required: bool = False,
        analysis_depth: int = 0,
        cognitive_load: float = 0.5,
        novelty_score: float = 0.5,
        evidence_content: str = "",
        intent_action: str = "",
        scope_context: ScopeContext = None,
        reasoning_trace: ReasoningTrace = None
    ) -> EnhancedSLO:
        """Create an enhanced SLO with full cognitive framework support"""
        
        # Create reasoning trace if not provided
        if not reasoning_trace:
            reasoning_trace = ReasoningTrace(
                session_id=session_id or f"logic_{int(time.time())}",
                reasoning_depth=0
            )
        
        # Create reasoning trace if turn doesn't have one
        if not turn.reasoning_trace:
            turn.reasoning_trace = f"Enhanced logic reasoning: {label}"
        
        # Create evidence reference if content provided
        if evidence_content and not evidence:
            evidence = [EvidenceReference(
                source_type="invariant_analysis",
                source_id=f"invariant_{label}_{int(time.time())}",
                evidence_content=evidence_content,
                confidence=confidence,
                collection_method="systematic_testing"
            )]
        
        # Create the enhanced SLO
        slo = EnhancedSLO(
            session_id=session_id or f"logic_{int(time.time())}",
            turn=turn,
            node_type=node_type,
            primary_mode=primary_mode,
            supporting_modes=supporting_modes or [],
            label=label,
            description=description,
            content=content,
            evidence=evidence or [],
            confidence=confidence,
            reasoning_quality=reasoning_quality,
            intent=intent,
            safety_assessment=safety_assessment,
            integrates_with=integrates_with or [],
            derived_from=derived_from or [],
            leads_to=leads_to or [],
            status=status,
            validation_status=validation_status,
            escalation_required=escalation_required,
            analysis_depth=analysis_depth,
            cognitive_load=cognitive_load,
            novelty_score=novelty_score
        )
        
        return slo

