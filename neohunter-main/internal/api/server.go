package api

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"time"

	"neohunter/internal/core"
)

// Server provides HTTP API for NeoHunter
type Server struct {
	orchestrator *core.Orchestrator
	httpServer   *http.Server
	port         int
}

// NewServer creates a new API server
func NewServer(orchestrator *core.Orchestrator, port int) *Server {
	return &Server{
		orchestrator: orchestrator,
		port:         port,
	}
}

// Start begins serving HTTP requests
func (s *Server) Start() error {
	mux := http.NewServeMux()

	// Health endpoint
	mux.HandleFunc("/health", s.handleHealth)

	// Session endpoints
	mux.HandleFunc("/api/sessions", s.handleSessions)
	mux.HandleFunc("/api/sessions/new", s.handleNewSession)

	// Workflow endpoints
	mux.HandleFunc("/api/workflow/recon", s.handleReconWorkflow)
	mux.HandleFunc("/api/workflow/analysis", s.handleAnalysisWorkflow)

	// Chat endpoint
	mux.HandleFunc("/api/chat", s.handleChat)

	// JobHunter endpoints
	mux.HandleFunc("/api/jobhunter/stats", s.handleJobHunterStats)
	mux.HandleFunc("/api/jobhunter/applications", s.handleJobHunterApplications)

	// System endpoints
	mux.HandleFunc("/api/system/stats", s.handleSystemStats)

	s.httpServer = &http.Server{
		Addr:         fmt.Sprintf(":%d", s.port),
		Handler:      s.corsMiddleware(mux),
		ReadTimeout:  30 * time.Second,
		WriteTimeout: 30 * time.Second,
	}

	log.Printf("🌐 API server starting on port %d", s.port)
	return s.httpServer.ListenAndServe()
}

// Stop gracefully shuts down the server
func (s *Server) Stop(ctx context.Context) error {
	log.Println("🛑 API server stopping...")
	return s.httpServer.Shutdown(ctx)
}

// corsMiddleware adds CORS headers
func (s *Server) corsMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
		w.Header().Set("Access-Control-Allow-Headers", "Content-Type")

		if r.Method == "OPTIONS" {
			w.WriteHeader(http.StatusOK)
			return
		}

		next.ServeHTTP(w, r)
	})
}

// handleHealth returns server health status
func (s *Server) handleHealth(w http.ResponseWriter, r *http.Request) {
	response := map[string]interface{}{
		"status":    "healthy",
		"running":   s.orchestrator.IsRunning(),
		"timestamp": time.Now().Unix(),
	}
	s.writeJSON(w, http.StatusOK, response)
}

// handleSessions lists all sessions
func (s *Server) handleSessions(w http.ResponseWriter, r *http.Request) {
	// Implementation depends on SessionManager.ListSessions()
	response := map[string]interface{}{
		"sessions": []interface{}{},
	}
	s.writeJSON(w, http.StatusOK, response)
}

// handleNewSession creates a new session
func (s *Server) handleNewSession(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Target string `json:"target"`
	}

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		s.writeError(w, http.StatusBadRequest, "invalid request body")
		return
	}

	// Create session (would use orchestrator)
	response := map[string]interface{}{
		"session_id": "new-session-id",
		"target":     req.Target,
		"status":     "created",
	}

	s.writeJSON(w, http.StatusCreated, response)
}

// handleReconWorkflow runs reconnaissance workflow
func (s *Server) handleReconWorkflow(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Target string `json:"target"`
	}

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		s.writeError(w, http.StatusBadRequest, "invalid request body")
		return
	}

	ctx := r.Context()
	result, err := s.orchestrator.RunCognitiveWorkflow(ctx, req.Target, core.ModeRecon)
	if err != nil {
		s.writeError(w, http.StatusInternalServerError, err.Error())
		return
	}

	s.writeJSON(w, http.StatusOK, result)
}

// handleAnalysisWorkflow runs analysis workflow
func (s *Server) handleAnalysisWorkflow(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Target string `json:"target"`
	}

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		s.writeError(w, http.StatusBadRequest, "invalid request body")
		return
	}

	ctx := r.Context()
	result, err := s.orchestrator.RunCognitiveWorkflow(ctx, req.Target, core.ModeAnalysis)
	if err != nil {
		s.writeError(w, http.StatusInternalServerError, err.Error())
		return
	}

	s.writeJSON(w, http.StatusOK, result)
}

// handleChat processes chat messages
func (s *Server) handleChat(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Message   string `json:"message"`
		SessionID string `json:"session_id"`
	}

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		s.writeError(w, http.StatusBadRequest, "invalid request body")
		return
	}

	ctx := r.Context()
	response, err := s.orchestrator.Chat(ctx, req.Message, req.SessionID)
	if err != nil {
		s.writeError(w, http.StatusInternalServerError, err.Error())
		return
	}

	s.writeJSON(w, http.StatusOK, map[string]interface{}{
		"response": response,
	})
}

// handleJobHunterStats returns JobHunter statistics
func (s *Server) handleJobHunterStats(w http.ResponseWriter, r *http.Request) {
	stats := s.orchestrator.GetJobHunterStats()
	s.writeJSON(w, http.StatusOK, stats)
}

// handleJobHunterApplications returns application history
func (s *Server) handleJobHunterApplications(w http.ResponseWriter, r *http.Request) {
	applications := s.orchestrator.GetJobHunterApplications()
	s.writeJSON(w, http.StatusOK, map[string]interface{}{
		"applications": applications,
	})
}

// handleSystemStats returns system statistics
func (s *Server) handleSystemStats(w http.ResponseWriter, r *http.Request) {
	stats := s.orchestrator.GetSystemStats()
	s.writeJSON(w, http.StatusOK, stats)
}

// writeJSON writes JSON response
func (s *Server) writeJSON(w http.ResponseWriter, status int, data interface{}) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	json.NewEncoder(w).Encode(data)
}

// writeError writes error response
func (s *Server) writeError(w http.ResponseWriter, status int, message string) {
	s.writeJSON(w, status, map[string]interface{}{
		"error": message,
	})
}
