# Implementation Plan

[Overview]
Implement a streamlined bug bounty hunting application focused on practical functionality over complex architecture. Build a simplified cognitive engine that handles the core bug hunting workflow (Reconnaissance → Analysis → Exploitation) with a clean, modern cockpit-style GUI and reliable peripheral integrations. The focus is on getting a working bug hunting tool that demonstrates the Fountainhead principles without unnecessary complexity.

[Types]  
Complete type system for the Fountainhead framework spanning multiple languages and providing the foundation for the SLO taxonomy and meta-learning capabilities.

Detailed type definitions:
- **Go Structs**: StandardizedLogicObject, CognitiveMode, Persona, SafetyRiskLevel, NodeType enum (OBSERVATION, HYPOTHESIS, DECISION, ACTION, RESULT, CONCLUSION)
- **Pydantic Models**: SLOSchema, CognitiveAgent, ToolMastery, SessionTemplate, BountyTarget
- **IPC Types**: MessageType enum, IPCMessage struct, StreamFrame
- **GUI State Types**: PersonaTheme, CognitiveModeState, ToolXPProgress, SessionContext
- **Configuration Types**: AgentConfig, LLMProviderConfig, MCPClientConfig, SafetyConfig

[Files]
Complete file structure implementation with new files, modifications, and deletions to achieve the full Fountainhead framework.

**New Files to Create:**
- `artifacts/.keep` - Initialize persistence directory
- `cognitive/__init__.py` - Python package initialization
- `cognitive/agents/__init__.py` - Agent package initialization  
- `cognitive/agents/base.py` - CognitiveRole superclass with safety checks
- `cognitive/agents/recon.py` - ReconCartographer (Surface Enumeration)
- `cognitive/agents/modeling.py` - BoundaryMapper & AssumptionMiner
- `cognitive/agents/logic.py` - InvariantGenerator (The Logic Core)
- `cognitive/agents/violation.py` - ProtocolMutator (The Attacker)
- `cognitive/agents/analysis.py` - ResponseSemanticsAnalyzer
- `cognitive/bridge/__init__.py` - Bridge package initialization
- `cognitive/bridge/ipc_client.py` - Stdin/Stdout IPC logic
- `cognitive/bridge/serializer.py` - JSON strict enforcement
- `cognitive/core/__init__.py` - Core package initialization
- `cognitive/core/memory.py` - Context window management
- `cognitive/core/prompts.py` - System prompts for Roark/Josie modes
- `cognitive/schemas/__init__.py` - Schema package initialization
- `cognitive/schemas/slo.py` - Standardized Logic Object definition
- `cognitive/schemas/artifacts.py` - Vulnerability/Asset schemas
- `internal/core/types.go` - Core type definitions (StandardizedLogicObject, etc.)
- `internal/core/safety/guardian.go` - Scope enforcement logic
- `internal/core/safety/killswitch.go` - STOP_AND_ESCALATE handler
- `internal/core/session/manager.go` - State tracking
- `internal/agents/jobhunter/scraper.go` - Go-Rod/Playwright logic
- `internal/agents/jobhunter/parser.go` - Platform-specific HTML parsing
- `internal/agents/jobhunter/manager.go` - Hunter's Pulse controller
- `internal/api/handlers/chat.go` - Chat endpoint logic
- `internal/api/handlers/workflow.go` - Workflow endpoint logic
- `internal/api/handlers/stats.go` - Stats endpoint logic
- `internal/api/middleware/cors.go` - CORS middleware
- `internal/api/middleware/auth.go` - Authentication middleware
- `internal/api/middleware/ratelimit.go` - Rate limiting middleware
- `internal/mcp/tools/burp.go` - Burp Suite integration
- `internal/mcp/tools/ghidra.go` - Ghidra integration
- `internal/mcp/tools/nuclei.go` - Nuclei integration
- `internal/storage/types.go` - Storage type definitions
- `interface/.streamlit/config.toml` - Server settings
- `interface/components/peripherals/browser_pulse.py` - Hunter's Pulse visualizer
- `interface/components/sidebar/file_browser.py` - File browser widget
- `interface/components/workspace/inbox.py` - Gamified bounty list
- `interface/core/gamification.py` - XP/Badge calculation logic
- `interface/modules/slo_canvas/` - Logic Tree visualizer components
- `interface/modules/xterm_terminal/` - Terminal component files
- `interface/styles/roark.css` - Blueprint theme
- `interface/styles/josie.css` - Cyber-kinetic theme
- `scripts/setup.sh` - Environment setup
- `scripts/run_dev.sh` - Development mode launcher
- `scripts/run_prod.sh` - Production launcher

**Existing Files to Modify:**
- `go.mod` - Add dependencies for websocket, uuid, yaml parsing
- `interface/requirements.txt` - Add pydantic, asyncio, streamlit components
- `interface/main.py` - Integrate SLO visualization and persona selection
- `interface/core/api.py` - Add WebSocket support for real-time SLO updates
- `interface/core/state.py` - Add session management and persona persistence
- `interface/core/theme.py` - Implement Roark/Josie theme switching
- `internal/core/orchestrator.go` - Integrate SLO workflow and safety mechanisms
- `internal/llm/manager.go` - Add cognitive mode support and persona prompts
- `internal/mcp/client.go` - Enhance for real-time tool status updates
- `internal/storage/artifacts.go` - Implement SLO persistence and retrieval

**Files to Delete:**
- `cognitive/agents/` - Remove placeholder directories
- `internal/agents/jobhunter.go` - Consolidate into jobhunter/ subdirectory

**Configuration Updates:**
- `config/agents.yaml` - Add detailed agent configurations with cognitive modes
- `config/mcp_tools.yaml` - Add tool-specific integration settings
- `Makefile` - Add comprehensive build targets for all components

[Functions]
Complete function implementation across all components with detailed signatures and purposes.

**New Functions to Create:**
- `cognitive/agents/base.py`:
  - `BugHuntingAgent.__init__(self, config: AgentConfig)` - Initialize simplified bug hunting agent
  - `BugHuntingAgent.analyze_target(self, target: str, mode: CognitiveMode) -> SLO` - Analyze target with current mode
  - `BugHuntingAgent.generate_findings(self, scan_results: dict) -> List[Finding]` - Generate security findings
  - `BugHuntingAgent.validate_safety(self, intent: KineticIntent) -> bool` - Safety validation for actions

- `cognitive/bridge/ipc_client.py`:
  - `IPCClient.__init__(self, mode: str = "stdio")` - Initialize IPC communication
  - `IPCClient.send_slo(self, slo: SLO) -> bool` - Send SLO to Go backend
  - `IPCClient.receive_slo(self) -> SLO` - Receive SLO from Go backend
  - `IPCClient.stream_results(self) -> Iterator[SLO]` - Real-time result streaming

- `cognitive/bridge/serializer.py`:
  - `SLOEncoder.default(self, obj: StandardizedLogicObject) -> dict` - JSON serialization
  - `SLODecoder.object_hook(self, data: dict) -> StandardizedLogicObject` - JSON deserialization
  - `validate_slo_schema(self, slo: dict) -> bool` - Schema validation

- `cognitive/core/memory.py`:
  - `ContextWindow.add_slo(self, slo: SLO) -> None` - Add SLO to context
  - `ContextWindow.get_relevant_context(self, query: str) -> List[SLO]` - Retrieve relevant context
  - `ContextWindow.summarize_context(self) -> str` - Generate context summary

- `cognitive/core/prompts.py`:
  - `RoarkSystemPrompts.get_recon_prompt(self, target: str) -> str` - Roark-style reconnaissance prompt
  - `JosieSystemPrompts.get_mutation_prompt(self, findings: List[str]) -> str` - Josie-style mutation prompt
  - `generate_persona_prompt(self, persona: Persona, mode: CognitiveMode) -> str`

- `internal/core/types.go`:
  - `NewStandardizedLogicObject(meta *SLOMeta, node *LogicNode, trace *LogicTrace, intent *KineticIntent) *StandardizedLogicObject`
  - `ValidateSLO(slo *StandardizedLogicObject) error`
  - `SLOToJSON(slo *StandardizedLogicObject) ([]byte, error)`

- `internal/core/safety/guardian.go`:
  - `NewSafetyGuardian(config *SafetyConfig) *SafetyGuardian`
  - `guardian.ValidateScope(target string) error`
  - `guardian.AssessRisk(intent *KineticIntent) SafetyRiskLevel`
  - `guardian.ShouldEscalate(slo *StandardizedLogicObject) bool`

- `internal/agents/jobhunter/manager.go`:
  - `NewJobHunterManager(client MCPClient, platforms []JobPlatform, profile HunterProfile) *JobHunterManager`
  - `manager.StartHunting(ctx context.Context) error`
  - `manager.StopHunting() error`
  - `manager.GetPulseStatus() *HunterPulse`
  - `manager.GetActiveBounties() []BountyTarget`

- `internal/api/handlers/workflow.go`:
  - `StartWorkflow(w http.ResponseWriter, r *http.Request)` - Initiate cognitive workflow
  - `StreamSLOs(w http.ResponseWriter, r *http.Request)` - WebSocket endpoint for real-time SLOs
  - `ApproveSLO(w http.ResponseWriter, r *http.Request)` - User approval for high-risk actions

- `interface/components/peripherals/browser_pulse.py`:
  - `render_hunters_pulse(status: HunterPulse) -> None` - Visualize JobHunter status
  - `render_pulse_animation(state: str) -> str` - Generate CSS animations for pulse states
  - `render_ghost_view(toggle: bool) -> None` - Mini-browser preview

- `interface/modules/slo_canvas/`:
  - `create_logic_tree(slos: List[SLO]) -> dict` - Generate node graph data
  - `update_canvas_realtime(new_slo: SLO) -> None` - Real-time canvas updates
  - `highlight_active_node(node_id: str) -> None` - Visual focus on current thinking

**Modified Functions:**
- `internal/core/orchestrator.go`:
  - `RunCognitiveWorkflow` - Integrate SLO generation and safety validation
  - `Chat` - Add persona context and memory integration
  - `Start/Stop` - Add SLO persistence and cleanup

- `interface/main.py`:
  - `main()` - Add persona selection and SLO visualization integration
  - Add WebSocket connection for real-time SLO updates

- `interface/core/api.py`:
  - `initialize_api_client()` - Add WebSocket support for SLO streaming
  - Add methods for SLO submission and approval

[Classes]
Complete class implementation with inheritance hierarchies and interfaces for the cognitive agents and system components.

**New Classes to Create:**
- `BugHuntingAgent` (cognitive/agents/base.py):
  - **Purpose**: Simplified cognitive agent for bug hunting workflow
  - **Key Methods**: `analyze_target()`, `generate_findings()`, `validate_safety()`
  - **Inheritance**: None (single agent class)
  - **Modes**: Reconnaissance, Analysis, Exploitation (enum states)

- `SimpleCognitiveEngine` (cognitive/agents/engine.py):
  - **Purpose**: Streamlined cognitive processing for bug hunting
  - **Key Methods**: `process_recon()`, `analyze_vulnerabilities()`, `generate_exploits()`
  - **Inheritance**: None (stateless processing engine)
  - **Integration**: Direct SLO generation without complex agent hierarchy

- `IPCClient` (cognitive/bridge/ipc_client.py):
  - **Purpose**: Communication bridge between Python and Go
  - **Key Methods**: `send_slo()`, `receive_slo()`, `stream_results()`
  - **Inheritance**: None
  - **Interfaces**: CommunicationBridge

- `SafetyGuardian` (internal/core/safety/guardian.go):
  - **Purpose**: Scope and risk validation
  - **Key Methods**: `ValidateScope()`, `AssessRisk()`, `ShouldEscalate()`
  - **Inheritance**: None
  - **Interfaces**: SafetyContract

- `JobHunterManager` (internal/agents/jobhunter/manager.go):
  - **Purpose**: Automated bounty hunting subprocess
  - **Key Methods**: `StartHunting()`, `GetPulseStatus()`, `GetActiveBounties()`
  - **Inheritance**: None
  - **Interfaces**: BackgroundAgent, StatusProvider

- `SLOCanvas` (interface/modules/slo_canvas/):
  - **Purpose**: Real-time SLO visualization
  - **Key Methods**: `create_logic_tree()`, `update_canvas_realtime()`, `highlight_active_node()`
  - **Inheritance**: None
  - **Interfaces**: Visualizer, RealTimeUpdater

**Modified Classes:**
- `Orchestrator` (internal/core/orchestrator.go):
  - **Modifications**: Add SLO workflow integration, safety validation, persona support
  - **New Fields**: `sloValidator`, `personaManager`, `safetyGuardian`
  - **Enhanced Methods**: RunCognitiveWorkflow, Chat, healthCheck

- `StreamlitApp` (interface/main.py):
  - **Modifications**: Add persona selection, SLO visualization, real-time updates
  - **New Fields**: `sloCanvas`, `personaSelector`, `huntersPulse`
  - **Enhanced Methods**: main(), initialize_components()

**Removed Classes:**
- `JobHunterAgent` - Consolidated into JobHunterManager with subcomponents

[Dependencies]
Complete dependency management for the multi-language Fountainhead framework with proper versioning and integration.

**Go Module Dependencies (go.mod):**
- `github.com/google/uuid v1.5.0` - SLO and session identification
- `github.com/gorilla/mux v1.8.1` - HTTP routing for API server
- `github.com/gorilla/websocket v1.5.1` - Real-time SLO streaming
- `gopkg.in/yaml.v3 v3.0.1` - Configuration parsing
- `github.com/chromedp/chromedp v0.13.0` - Browser automation for JobHunter
- `github.com/go-playground/validator/v10 v10.16.0` - SLO schema validation

**Python Package Dependencies (interface/requirements.txt):**
- `streamlit>=1.28.0` - Base GUI framework
- `pydantic>=2.4.0` - SLO schema validation and serialization
- `asyncio-mqtt>=0.16.0` - Asynchronous IPC communication
- `websocket-client>=1.6.0` - WebSocket client for real-time updates
- `python-dateutil>=2.8.0` - Date/time handling for SLO timestamps
- `plotly>=5.17.0` - SLO canvas visualization
- `streamlit-plotly-events>=0.0.6` - Interactive graph events
- `streamlit-option-menu>=0.3.6` - Enhanced UI components

**Development Dependencies:**
- `pytest>=7.4.0` - Testing framework
- `pytest-asyncio>=0.21.0` - Async testing support
- `black>=23.0.0` - Python code formatting
- `flake8>=6.0.0` - Python linting
- `golangci-lint` - Go linting and formatting

**System Dependencies:**
- `chromium-browser` - Required for JobHunter browser automation
- `xterm.js` - Terminal component (loaded via CDN)
- `Node.js 18+` - For custom React components compilation

**Integration Requirements:**
- Cross-language IPC via stdio with JSON protocol
- WebSocket server for real-time GUI updates
- File-based SLO persistence with atomic operations
- Hot-reload support for development mode
- Container-based terminal isolation for security

[Testing]
Comprehensive testing strategy spanning all four pillars with immediate validation of peripherals and GUI functionality.

**Test File Requirements:**
- `cognitive/tests/test_cognitive_agents.py` - Unit tests for all cognitive agents
- `cognitive/tests/test_ipc_bridge.py` - IPC communication testing
- `cognitive/tests/test_slo_schemas.py` - SLO validation and serialization
- `internal/core/tests/test_safety.py` - Safety mechanism testing
- `internal/agents/tests/test_jobhunter.py` - JobHunter subprocess testing
- `internal/api/tests/test_handlers.py` - API endpoint testing
- `interface/tests/test_gui_components.py` - GUI component testing
- `interface/tests/test_slo_canvas.py` - SLO visualization testing
- `integration/tests/test_orchestration.py` - End-to-end orchestration testing
- `integration/tests/test_peripherals.py` - MCP tool integration testing

**Existing Test Modifications:**
- Update `test_runner.py` to include new test suites
- Modify `interactive_test.py` to validate SLO workflow
- Enhance `mcp_validator.py` for real-time tool status testing

**Validation Strategies:**
- **Unit Testing**: Mock IPC communication, test SLO generation independently
- **Integration Testing**: Test Go-Python communication with real SLO objects
- **GUI Testing**: Automated UI testing with Streamlit test client
- **Peripheral Testing**: Live tool connectivity validation with timeout handling
- **Safety Testing**: Scope validation, risk assessment, and escalation testing
- **Performance Testing**: IPC latency, GUI responsiveness, memory usage
- **Security Testing**: Terminal isolation, SLO integrity, input validation

**Continuous Integration:**
- Automated testing on every commit
- GUI testing with screenshot comparison
- Performance benchmarking with regression detection
- Security scanning for dependency vulnerabilities

[Implementation Order]
Sequential implementation plan ensuring minimal conflicts and successful integration across all components.

**Phase 1: Foundation Infrastructure (Days 1-2)**
1. Create missing directory structure and `.keep` files
2. Implement core Go types (StandardizedLogicObject, enums, interfaces)
3. Create basic Pydantic schemas for SLO validation
4. Set up IPC bridge foundation with JSON protocol
5. Implement basic safety guardian with scope validation

**Phase 2: Cognitive Layer (Days 3-5)**
1. Implement simplified BugHuntingAgent with single cognitive engine
2. Create core bug hunting workflow (Recon → Analysis → Exploitation)
3. Implement memory management and context window
4. Create persona-specific prompt templates (Roark vs Josie)
5. Add safety validation and SLO generation

**Phase 3: Orchestration Integration (Days 6-7)**
1. Integrate SLO workflow into existing orchestrator
2. Implement real-time SLO streaming via WebSocket
3. Add persona context to LLM manager
4. Create session management with SLO persistence
5. Implement safety escalation and user approval workflows

**Phase 4: GUI Enhancement (Days 8-10)**
1. Add persona selection and theme switching
2. Implement SLO canvas with real-time visualization
3. Create Hunter's Pulse peripheral widget
4. Add gamification layer with XP tracking
5. Implement "Blank Chat" tab and enhanced HUD

**Phase 5: Peripheral Integration (Days 11-12)**
1. Implement JobHunter subprocess with browser automation
2. Create MCP tool wrappers (Burp, Ghidra, Nuclei)
3. Add real-time tool status monitoring
4. Implement file browser and artifact management
5. Create comprehensive tool validation and testing

**Phase 6: API and Middleware (Days 13-14)**
1. Implement API handlers for workflow, chat, and stats
2. Add middleware for CORS, authentication, rate limiting
3. Create WebSocket endpoints for real-time updates
4. Implement SLO approval workflows
5. Add comprehensive error handling and logging

**Phase 7: Testing and Validation (Days 15-16)**
1. Run comprehensive test suite across all components
2. Perform end-to-end integration testing
3. Validate GUI functionality and user experience
4. Test peripheral integrations with real tools
5. Performance tuning and optimization

**Phase 8: Documentation and Polish (Days 17-18)**
1. Create comprehensive setup and deployment scripts
2. Generate API documentation and user guides
3. Implement monitoring and health checks
4. Add logging and debugging capabilities
5. Finalize Makefile and build system

**Key Milestones:**
- **Day 5**: Simplified cognitive engine operational with core bug hunting workflow
- **Day 10**: GUI fully functional with persona switching and SLO visualization
- **Day 12**: All peripherals integrated and tested (JobHunter, MCP tools)
- **Day 16**: Complete bug hunting system operational with end-to-end workflows
- **Day 18**: Production-ready deployment with comprehensive documentation

**Risk Mitigation:**
- Daily integration testing to catch conflicts early
- Feature flags for gradual rollout of complex components
- Rollback procedures for each phase
- Performance monitoring throughout implementation
- User feedback integration for GUI refinements
