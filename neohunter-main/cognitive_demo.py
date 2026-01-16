#!/usr/bin/env python3
"""
NeoHunter Cognitive Framework Demo
Demonstrates the complete bug hunting workflow with cognitive agents
"""

import asyncio
import logging
import sys
import os
from datetime import datetime

# Add the project root to Python path
sys.path.append('/home/Josie/DEV/NEO/neohunter-main')

from cognitive.schemas.slo import (
    SessionContext, CognitiveMode, Persona, 
    StandardizedLogicObject, SLOCollection
)
from cognitive.agents.base import BugHuntingAgent, AgentConfig
from cognitive.agents.recon import ReconCartographer
from cognitive.agents.modeling import BoundaryMapper
from cognitive.agents.logic import InvariantGenerator
from cognitive.agents.violation import ProtocolMutator
from cognitive.bridge.ipc_client import initialize_ipc
from cognitive.bridge.serializer import slo_to_json, get_slo_encoder


async def demo_cognitive_workflow():
    """Demonstrate the complete cognitive bug hunting workflow"""
    
    print("🧠 NeoHunter Cognitive Framework Demo")
    print("=" * 50)
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Step 1: Initialize IPC bridge (simulated)
        print("\n1. 🔗 Initializing IPC Bridge...")
        ipc_client = initialize_ipc(mode="stdio", command="echo 'Go backend simulation'")
        if ipc_client:
            print("✅ IPC Bridge initialized")
        else:
            print("⚠️  IPC Bridge not available (simulated mode)")
        
        # Step 2: Create session context
        print("\n2. 🎯 Creating Bug Hunting Session...")
        session_context = SessionContext(
            session_id="demo_session_" + str(int(datetime.now().timestamp())),
            target="example.com",
            scope=["*.example.com", "api.example.com"],
            persona=Persona.ROARK,
            cognitive_mode=CognitiveMode.RECONNAISSANCE
        )
        print(f"✅ Session created: {session_context.session_id}")
        print(f"   Target: {session_context.target}")
        print(f"   Persona: {session_context.persona.value}")
        print(f"   Cognitive Mode: {session_context.cognitive_mode.value}")
        
        # Step 3: Initialize cognitive agents
        print("\n3. 🤖 Initializing Cognitive Agents...")
        
        # Recon Cartographer
        recon_agent = ReconCartographer()
        if await recon_agent.initialize(session_context):
            print("✅ ReconCartographer initialized")
        else:
            print("❌ ReconCartographer initialization failed")
        
        # Boundary Mapper
        boundary_agent = BoundaryMapper()
        if await boundary_agent.initialize(session_context):
            print("✅ BoundaryMapper initialized")
        else:
            print("❌ BoundaryMapper initialization failed")

        # Invariant Generator
        invariant_agent = InvariantGenerator()
        if await invariant_agent.initialize(session_context):
            print("✅ InvariantGenerator initialized")
        else:
            print("❌ InvariantGenerator initialization failed")

        # Protocol Mutator
        protocol_agent = ProtocolMutator()
        if await protocol_agent.initialize(session_context):
            print("✅ ProtocolMutator initialized")
        else:
            print("❌ ProtocolMutator initialization failed")
        
        # Step 4: Execute reconnaissance workflow
        print("\n4. 🔍 Executing Reconnaissance...")
        print("   Running ReconCartographer analysis...")
        
        recon_slos = await recon_agent.analyze_target(
            target="example.com",
            scope=["*.example.com"]
        )
        
        print(f"✅ Reconnaissance completed: {len(recon_slos)} SLOs generated")
        
        # Display SLO summary
        for i, slo in enumerate(recon_slos, 1):
            print(f"   SLO {i}: {slo.node.label}")
            print(f"   Type: {slo.node.type.value}")
            print(f"   Confidence: {slo.node.confidence:.2f}")
            print(f"   Evidence: {len(slo.node.evidence)} items")
            print()
        
        # Step 5: Execute attack surface analysis
        print("5. 🛡️  Executing Attack Surface Analysis...")
        print("   Running BoundaryMapper analysis...")
        
        # Update cognitive mode for analysis
        session_context.cognitive_mode = CognitiveMode.ANALYSIS
        
        boundary_slos = await boundary_agent.analyze_target(
            target="example.com",
            scope=["*.example.com"]
        )
        
        print(f"✅ Attack surface analysis completed: {len(boundary_slos)} SLOs generated")
        
        # Step 6: Execute invariant generation
        print("6. 🧮 Executing Invariant Generation...")
        print("   Running InvariantGenerator analysis...")
        
        # Update cognitive mode for invariant generation
        session_context.cognitive_mode = CognitiveMode.INVARIANT_GEN
        
        invariant_slos = await invariant_agent.analyze_target(
            target="example.com",
            scope=["*.example.com"]
        )
        
        print(f"✅ Invariant generation completed: {len(invariant_slos)} SLOs generated")
        
        # Step 7: Execute protocol mutation (exploitation)
        print("7. ⚡ Executing Protocol Mutation...")
        print("   Running ProtocolMutator analysis...")
        
        # Update cognitive mode for exploitation
        session_context.cognitive_mode = CognitiveMode.EXPLOITATION
        
        protocol_slos = await protocol_agent.analyze_target(
            target="example.com",
            scope=["*.example.com"]
        )
        
        print(f"✅ Protocol mutation completed: {len(protocol_slos)} SLOs generated")
        
        # Display SLO summary
        for i, slo in enumerate(boundary_slos, 1):
            print(f"   SLO {i}: {slo.node.label}")
            print(f"   Type: {slo.node.type.value}")
            print(f"   Confidence: {slo.node.confidence:.2f}")
            print(f"   Evidence: {len(slo.node.evidence)} items")
            print()
        
        # Step 6: Generate workflow summary
        print("6. 📊 Generating Workflow Summary...")
        
        all_slos = recon_slos + boundary_slos
        slo_collection = SLOCollection(session_id=session_context.session_id)
        
        for slo in all_slos:
            slo_collection.add_slo(slo)
        
        # Get session statistics
        stats = slo_collection.get_session_stats()
        
        print("✅ Workflow Summary:")
        print(f"   Total SLOs: {stats['total_slos']}")
        print(f"   Root SLOs: {stats['root_slos']}")
        print(f"   Leaf SLOs: {stats['leaf_slos']}")
        print(f"   Edges: {stats['edges']}")
        print(f"   Session Age: {stats['session_age_seconds']:.1f} seconds")
        
        # Display SLO type distribution
        print("\n   SLO Type Distribution:")
        for slo_type, count in stats['slo_types'].items():
            print(f"   - {slo_type}: {count}")
        
        # Display persona usage
        print("\n   Persona Usage:")
        for persona, count in stats['persona_usage'].items():
            print(f"   - {persona}: {count}")
        
        # Display cognitive mode usage
        print("\n   Cognitive Mode Usage:")
        for mode, count in stats['cognitive_modes'].items():
            print(f"   - {mode}: {count}")
        
        # Step 7: Demonstrate SLO serialization
        print("\n7. 🔄 Demonstrating SLO Serialization...")
        
        if all_slos:
            # Convert first SLO to JSON
            first_slo = all_slos[0]
            json_output = slo_to_json(first_slo)
            
            print("✅ SLO Serialization Example:")
            print(f"   SLO ID: {first_slo.get_slo_id()}")
            print(f"   Turn ID: {first_slo.meta.turn_id}")
            print(f"   JSON Length: {len(json_output)} characters")
            print(f"   High Risk: {first_slo.is_high_risk()}")
            print(f"   Has Children: {first_slo.has_children()}")
            print(f"   Age: {first_slo.get_age():.2f} seconds")
            
            # Show first few lines of JSON
            json_lines = json_output.split('\n')[:10]
            print("\n   JSON Preview (first 10 lines):")
            for line in json_lines:
                print(f"   {line}")
        
        # Step 8: Display agent status
        print("\n8. 📈 Agent Status Summary...")
        
        recon_status = recon_agent.get_status()
        boundary_status = boundary_agent.get_status()
        
        print("✅ ReconCartographer Status:")
        for key, value in recon_status.items():
            print(f"   {key}: {value}")
        
        print("\n✅ BoundaryMapper Status:")
        for key, value in boundary_status.items():
            print(f"   {key}: {value}")
        
        # Step 9: Shutdown agents
        print("\n9. 🛑 Shutting Down Agents...")
        
        await recon_agent.shutdown()
        await boundary_agent.shutdown()
        
        print("✅ All agents shut down gracefully")
        
        print("\n🎉 Demo Completed Successfully!")
        print("=" * 50)
        
        return {
            "success": True,
            "session_id": session_context.session_id,
            "total_slos": len(all_slos),
            "agents_used": ["recon_cartographer", "boundary_mapper"],
            "demo_completed": True
        }
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"\n❌ Demo failed: {e}")
        return {"success": False, "error": str(e)}


def demonstrate_slo_types():
    """Demonstrate different SLO types and their usage"""
    
    print("\n🧪 SLO Type Demonstration")
    print("=" * 30)
    
    # Create different types of SLOs to show the type system
    from cognitive.schemas.slo import (
        NodeType, CognitiveMode, Persona, SafetyRiskLevel,
        KineticIntent, SLOMeta, LogicNode, LogicTrace
    )
    
    # Sample SLOs
    slo_examples = [
        {
            "type": NodeType.OBSERVATION,
            "label": "Target Discovered",
            "description": "Initial target information gathered",
            "confidence": 0.9
        },
        {
            "type": NodeType.HYPOTHESIS,
            "label": "Potential SQL Injection",
            "description": "Database error suggests possible SQL injection vulnerability",
            "confidence": 0.7
        },
        {
            "type": NodeType.ACTION,
            "label": "Test SQL Injection",
            "description": "Execute SQL injection test payload",
            "confidence": 0.8
        },
        {
            "type": NodeType.RESULT,
            "label": "SQL Injection Confirmed",
            "description": "Successfully extracted database information",
            "confidence": 0.95
        },
        {
            "type": NodeType.CONCLUSION,
            "label": "Vulnerability Report",
            "description": "Documented SQL injection vulnerability with proof of concept",
            "confidence": 0.9
        }
    ]
    
    print("📋 Available Node Types:")
    for node_type in NodeType:
        print(f"   - {node_type.value}")
    
    print("\n🎭 Available Personas:")
    for persona in Persona:
        print(f"   - {persona.value}")
    
    print("\n🧠 Available Cognitive Modes:")
    for mode in CognitiveMode:
        print(f"   - {mode.value}")
    
    print("\n⚠️  Available Safety Risk Levels:")
    for risk in SafetyRiskLevel:
        print(f"   - {risk.value}")
    
    print("\n✅ SLO Type System Demonstrated")


def show_file_structure():
    """Show the implemented file structure"""
    
    print("\n📁 Implemented File Structure")
    print("=" * 35)
    
    structure = {
        "Core Go Types": [
            "internal/core/types.go - SLO type definitions",
            "internal/core/safety/guardian.go - Safety validation",
            "internal/core/safety/killswitch.go - Emergency stop"
        ],
        "Python Cognitive Framework": [
            "cognitive/schemas/slo.py - Pydantic schemas",
            "cognitive/agents/base.py - Base agent class",
            "cognitive/agents/recon.py - ReconCartographer",
            "cognitive/agents/modeling.py - BoundaryMapper",
            "cognitive/bridge/ipc_client.py - IPC communication",
            "cognitive/bridge/serializer.py - SLO serialization"
        ],
        "Integration": [
            "interface/core/api.py - GUI API client",
            "interface/main.py - Streamlit interface",
            "go.mod - Go dependencies",
            "interface/requirements.txt - Python dependencies"
        ]
    }
    
    for category, files in structure.items():
        print(f"\n📂 {category}:")
        for file in files:
            print(f"   ✅ {file}")
    
    print("\n🎯 Implementation Status:")
    print("   ✅ Core SLO type system (Go + Python)")
    print("   ✅ Safety guardian and kill switch")
    print("   ✅ IPC bridge for Python-Go communication")
    print("   ✅ Base cognitive agent framework")
    print("   ✅ ReconCartographer for reconnaissance")
    print("   ✅ BoundaryMapper for attack surface analysis")
    print("   ✅ SLO serialization and validation")
    print("   ✅ Session management and context")
    print("   ✅ Cognitive workflow orchestration")
    print("   ✅ Comprehensive logging and error handling")


async def main():
    """Main demo function"""
    
    print("🚀 NeoHunter Cognitive Framework")
    print("Advanced Bug Bounty Hunting with AI Agents")
    print("=" * 55)
    
    # Show file structure
    show_file_structure()
    
    # Show SLO type system
    demonstrate_slo_types()
    
    # Run the main workflow demo
    result = await demo_cognitive_workflow()
    
    # Summary
    print("\n🎯 Demo Summary:")
    print(f"   Success: {result.get('success', False)}")
    if result.get('success'):
        print(f"   Session ID: {result.get('session_id', 'N/A')}")
        print(f"   Total SLOs Generated: {result.get('total_slos', 0)}")
        print(f"   Agents Used: {', '.join(result.get('agents_used', []))}")
    
    print("\n🔧 Next Steps:")
    print("   1. Complete remaining cognitive agents (InvariantGenerator, ProtocolMutator)")
    print("   2. Implement SLO canvas visualization in GUI")
    print("   3. Add real WebSocket integration with Go backend")
    print("   4. Enhance safety validation with live Go guardian")
    print("   5. Add comprehensive testing suite")
    print("   6. Deploy and test with real bug bounty targets")
    
    return result


if __name__ == "__main__":
    # Run the demo
    result = asyncio.run(main())
    
    # Exit with appropriate code
    sys.exit(0 if result.get('success', False) else 1)

