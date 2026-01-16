package storage

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sync"
	"time"

	"github.com/google/uuid"
)

// Artifact represents a cognitive analysis artifact
type Artifact struct {
	ID        string                 `json:"id"`
	SessionID string                 `json:"session_id"`
	Type      string                 `json:"type"`
	Data      map[string]interface{} `json:"data"`
	CreatedAt time.Time              `json:"created_at"`
}

// ArtifactStore manages artifact persistence
type ArtifactStore struct {
	basePath  string
	artifacts map[string]Artifact
	mu        sync.RWMutex
}

// NewArtifactStore creates a new artifact store
func NewArtifactStore(basePath string) *ArtifactStore {
	if err := os.MkdirAll(basePath, 0755); err != nil {
		panic(fmt.Sprintf("failed to create artifact directory: %v", err))
	}

	return &ArtifactStore{
		basePath:  basePath,
		artifacts: make(map[string]Artifact),
	}
}

// Store saves an artifact
func (as *ArtifactStore) Store(artifact Artifact) error {
	as.mu.Lock()
	defer as.mu.Unlock()

	if artifact.ID == "" {
		artifact.ID = uuid.New().String()
	}

	if artifact.CreatedAt.IsZero() {
		artifact.CreatedAt = time.Now()
	}

	as.artifacts[artifact.ID] = artifact
	return nil
}

// Get retrieves an artifact by ID
func (as *ArtifactStore) Get(id string) (Artifact, bool) {
	as.mu.RLock()
	defer as.mu.RUnlock()

	artifact, exists := as.artifacts[id]
	return artifact, exists
}

// GetBySession retrieves all artifacts for a session
func (as *ArtifactStore) GetBySession(sessionID string) []Artifact {
	as.mu.RLock()
	defer as.mu.RUnlock()

	results := make([]Artifact, 0)
	for _, artifact := range as.artifacts {
		if artifact.SessionID == sessionID {
			results = append(results, artifact)
		}
	}
	return results
}

// GetByType retrieves all artifacts of a specific type
func (as *ArtifactStore) GetByType(artifactType string) []Artifact {
	as.mu.RLock()
	defer as.mu.RUnlock()

	results := make([]Artifact, 0)
	for _, artifact := range as.artifacts {
		if artifact.Type == artifactType {
			results = append(results, artifact)
		}
	}
	return results
}

// Flush writes all artifacts to disk
func (as *ArtifactStore) Flush() error {
	as.mu.RLock()
	defer as.mu.RUnlock()

	for _, artifact := range as.artifacts {
		if err := as.writeArtifact(artifact); err != nil {
			return fmt.Errorf("failed to write artifact %s: %w", artifact.ID, err)
		}
	}

	return nil
}

// writeArtifact writes a single artifact to disk
func (as *ArtifactStore) writeArtifact(artifact Artifact) error {
	sessionDir := filepath.Join(as.basePath, artifact.SessionID)
	if err := os.MkdirAll(sessionDir, 0755); err != nil {
		return err
	}

	filename := filepath.Join(sessionDir, fmt.Sprintf("%s.json", artifact.ID))
	data, err := json.MarshalIndent(artifact, "", "  ")
	if err != nil {
		return err
	}

	return os.WriteFile(filename, data, 0644)
}

// Count returns total artifact count
func (as *ArtifactStore) Count() int {
	as.mu.RLock()
	defer as.mu.RUnlock()
	return len(as.artifacts)
}

// Clear removes all artifacts (use with caution)
func (as *ArtifactStore) Clear() {
	as.mu.Lock()
	defer as.mu.Unlock()
	as.artifacts = make(map[string]Artifact)
}
