package agents

import (
	"context"
	"fmt"
	"log"
	"math/rand"
	"time"

	"neohunter/internal/mcp"
)

// JobPlatform represents a bug bounty platform
type JobPlatform struct {
	Name      string    `json:"name"`
	URL       string    `json:"url"`
	SignupURL string    `json:"signup_url"`
	LoginURL  string    `json:"login_url"`
	Selectors Selectors `json:"selectors"`
	Enabled   bool      `json:"enabled"`
}

// Selectors defines CSS selectors for platform automation
type Selectors struct {
	UsernameField string `json:"username_field"`
	PasswordField string `json:"password_field"`
	EmailField    string `json:"email_field"`
	SubmitButton  string `json:"submit_button"`
	ProgramList   string `json:"program_list"`
	ApplyButton   string `json:"apply_button"`
}

// JobHunterAgent autonomously applies to bug bounty programs
type JobHunterAgent struct {
	browser        mcp.MCPClient
	platforms      []JobPlatform
	profile        HunterProfile
	applicationLog []ApplicationRecord
	running        bool
	ctx            context.Context
	cancel         context.CancelFunc
}

// HunterProfile represents the hunter's credentials and preferences
type HunterProfile struct {
	Username      string   `json:"username"`
	Email         string   `json:"email"`
	Password      string   `json:"password"`
	Skills        []string `json:"skills"`
	Experience    string   `json:"experience"`
	PreferredTags []string `json:"preferred_tags"` // e.g., ["web", "mobile", "api"]
}

// ApplicationRecord tracks applications
type ApplicationRecord struct {
	Platform    string    `json:"platform"`
	ProgramName string    `json:"program_name"`
	ProgramURL  string    `json:"program_url"`
	Status      string    `json:"status"` // "pending", "applied", "accepted", "rejected", "error"
	AppliedAt   time.Time `json:"applied_at"`
	Error       string    `json:"error,omitempty"`
}

// NewJobHunterAgent creates a new job hunter agent
func NewJobHunterAgent(browser mcp.MCPClient, platforms []JobPlatform, profile HunterProfile) *JobHunterAgent {
	ctx, cancel := context.WithCancel(context.Background())
	return &JobHunterAgent{
		browser:        browser,
		platforms:      platforms,
		profile:        profile,
		applicationLog: make([]ApplicationRecord, 0),
		running:        false,
		ctx:            ctx,
		cancel:         cancel,
	}
}

// Start begins the job hunting subprocess
func (j *JobHunterAgent) Start() {
	if j.running {
		log.Println("🎯 JobHunter already running")
		return
	}

	j.running = true
	log.Println("🎯 JobHunter Agent started (running in background)")
	log.Println("🤖 Cheeky mode: Auto-applying to approved bug bounty platforms...")

	go j.run()
}

// Stop halts the job hunting subprocess
func (j *JobHunterAgent) Stop() {
	if !j.running {
		return
	}

	log.Println("🎯 JobHunter Agent stopping...")
	j.cancel()
	j.running = false
}

// run is the main job hunting loop
func (j *JobHunterAgent) run() {
	ticker := time.NewTicker(2 * time.Hour) // Check every 2 hours
	defer ticker.Stop()

	// Initial run
	j.huntForJobs()

	for {
		select {
		case <-j.ctx.Done():
			log.Println("🎯 JobHunter Agent stopped")
			return
		case <-ticker.C:
			j.huntForJobs()
		}
	}
}

// huntForJobs scans platforms and applies to new programs
func (j *JobHunterAgent) huntForJobs() {
	log.Println("🔍 JobHunter: Scanning for new bug bounty programs...")

	for _, platform := range j.platforms {
		if !platform.Enabled {
			continue
		}

		log.Printf("🎯 Checking platform: %s", platform.Name)

		if err := j.processPlatform(platform); err != nil {
			log.Printf("❌ JobHunter error on %s: %v", platform.Name, err)
			continue
		}

		// Be polite - add delay between platforms
		time.Sleep(time.Duration(10+rand.Intn(20)) * time.Second)
	}

	log.Printf("✅ JobHunter sweep complete. Applications: %d", len(j.applicationLog))
}

// processPlatform handles one platform
func (j *JobHunterAgent) processPlatform(platform JobPlatform) error {
	ctx, cancel := context.WithTimeout(j.ctx, 5*time.Minute)
	defer cancel()

	// Step 1: Navigate to platform
	log.Printf("🌐 Navigating to %s", platform.URL)
	if _, err := j.browser.(*mcp.BrowserClient).NavigateTo(ctx, platform.URL); err != nil {
		return fmt.Errorf("navigation failed: %w", err)
	}

	time.Sleep(2 * time.Second) // Let page load

	// Step 2: Check if logged in (or login if needed)
	if err := j.ensureLoggedIn(ctx, platform); err != nil {
		return fmt.Errorf("login failed: %w", err)
	}

	// Step 3: Find available programs
	programs, err := j.findAvailablePrograms(ctx, platform)
	if err != nil {
		return fmt.Errorf("program discovery failed: %w", err)
	}

	log.Printf("📋 Found %d programs on %s", len(programs), platform.Name)

	// Step 4: Apply to programs
	for _, program := range programs {
		if err := j.applyToProgram(ctx, platform, program); err != nil {
			log.Printf("⚠️  Failed to apply to %s: %v", program.Name, err)
			j.logApplication(platform.Name, program, "error", err.Error())
			continue
		}

		j.logApplication(platform.Name, program, "applied", "")
		log.Printf("✅ Applied to: %s", program.Name)

		// Be respectful - don't spam
		time.Sleep(time.Duration(15+rand.Intn(30)) * time.Second)
	}

	return nil
}

// ensureLoggedIn checks login state and logs in if necessary
func (j *JobHunterAgent) ensureLoggedIn(ctx context.Context, platform JobPlatform) error {
	// Check if already logged in (look for logout button or profile link)
	resp, err := j.browser.Execute(ctx, &mcp.ToolRequest{
		Tool: "extract_text",
		Parameters: map[string]interface{}{
			"selector": "nav, header",
		},
		Timeout: 10,
	})

	if err == nil && resp.Success {
		// Check if logged in by looking for username/profile
		if navText, ok := resp.Data["text"].(string); ok {
			if contains(navText, j.profile.Username) || contains(navText, "Logout") {
				log.Printf("✅ Already logged in to %s", platform.Name)
				return nil
			}
		}
	}

	// Not logged in - navigate to login page
	log.Printf("🔐 Logging in to %s", platform.Name)
	if _, err := j.browser.(*mcp.BrowserClient).NavigateTo(ctx, platform.LoginURL); err != nil {
		return err
	}

	time.Sleep(2 * time.Second)

	// Fill login form
	if _, err := j.browser.(*mcp.BrowserClient).FillForm(ctx, platform.Selectors.UsernameField, j.profile.Email); err != nil {
		return fmt.Errorf("failed to fill username: %w", err)
	}

	time.Sleep(500 * time.Millisecond)

	if _, err := j.browser.(*mcp.BrowserClient).FillForm(ctx, platform.Selectors.PasswordField, j.profile.Password); err != nil {
		return fmt.Errorf("failed to fill password: %w", err)
	}

	time.Sleep(500 * time.Millisecond)

	// Submit login
	if _, err := j.browser.(*mcp.BrowserClient).Click(ctx, platform.Selectors.SubmitButton); err != nil {
		return fmt.Errorf("failed to submit login: %w", err)
	}

	time.Sleep(3 * time.Second) // Wait for redirect

	log.Printf("✅ Logged in to %s", platform.Name)
	return nil
}

// Program represents a bug bounty program
type Program struct {
	Name        string
	URL         string
	Tags        []string
	MaxBounty   string
	Description string
}

// findAvailablePrograms discovers programs on platform
func (j *JobHunterAgent) findAvailablePrograms(ctx context.Context, platform JobPlatform) ([]Program, error) {
	// Extract program list
	resp, err := j.browser.Execute(ctx, &mcp.ToolRequest{
		Tool: "execute_javascript",
		Parameters: map[string]interface{}{
			"script": fmt.Sprintf(`
                const programs = [];
                document.querySelectorAll('%s').forEach(el => {
                    const name = el.querySelector('h3, .program-name')?.textContent.trim();
                    const url = el.querySelector('a')?.href;
                    if (name && url) {
                        programs.push({name, url});
                    }
                });
                return JSON.stringify(programs);
            `, platform.Selectors.ProgramList),
		},
		Timeout: 15,
	})

	if err != nil {
		return nil, fmt.Errorf("failed to extract programs: %w", err)
	}

	if !resp.Success {
		return nil, fmt.Errorf("program extraction unsuccessful")
	}

	// Parse programs from response
	programs := make([]Program, 0)
	if programsData, ok := resp.Data["result"].(string); ok {
		// Parse JSON result
		// In production, implement proper JSON parsing
		// For now, return mock data
		programs = append(programs, Program{
			Name: "Example Program 1",
			URL:  platform.URL + "/program/1",
		})
	}

	// Filter by preferences
	filtered := j.filterPrograms(programs)

	return filtered, nil
}

// filterPrograms filters programs based on hunter preferences
func (j *JobHunterAgent) filterPrograms(programs []Program) []Program {
	filtered := make([]Program, 0)

	for _, program := range programs {
		// Skip if already applied
		if j.hasApplied(program.URL) {
			continue
		}

		// Check if tags match preferences
		if len(j.profile.PreferredTags) > 0 {
			hasMatch := false
			for _, prefTag := range j.profile.PreferredTags {
				for _, progTag := range program.Tags {
					if prefTag == progTag {
						hasMatch = true
						break
					}
				}
				if hasMatch {
					break
				}
			}
			if !hasMatch {
				continue
			}
		}

		filtered = append(filtered, program)
	}

	return filtered
}

// hasApplied checks if already applied to this program
func (j *JobHunterAgent) hasApplied(programURL string) bool {
	for _, record := range j.applicationLog {
		if record.ProgramURL == programURL && record.Status != "error" {
			return true
		}
	}
	return false
}

// applyToProgram submits application to a program
func (j *JobHunterAgent) applyToProgram(ctx context.Context, platform JobPlatform, program Program) error {
	// Navigate to program page
	if _, err := j.browser.(*mcp.BrowserClient).NavigateTo(ctx, program.URL); err != nil {
		return fmt.Errorf("navigation failed: %w", err)
	}

	time.Sleep(2 * time.Second)

	// Look for "Apply" button
	resp, err := j.browser.Execute(ctx, &mcp.ToolRequest{
		Tool: "execute_javascript",
		Parameters: map[string]interface{}{
			"script": fmt.Sprintf(`
                const applyBtn = document.querySelector('%s');
                if (applyBtn) {
                    applyBtn.click();
                    return 'clicked';
                }
                return 'not_found';
            `, platform.Selectors.ApplyButton),
		},
		Timeout: 10,
	})

	if err != nil {
		return fmt.Errorf("apply button interaction failed: %w", err)
	}

	if result, ok := resp.Data["result"].(string); ok && result == "not_found" {
		return fmt.Errorf("apply button not found")
	}

	time.Sleep(3 * time.Second)

	// Some platforms have application forms - fill them if present
	// For now, assume the click was enough (many platforms auto-add you)

	return nil
}

// logApplication records an application attempt
func (j *JobHunterAgent) logApplication(platform string, program Program, status string, errorMsg string) {
	record := ApplicationRecord{
		Platform:    platform,
		ProgramName: program.Name,
		ProgramURL:  program.URL,
		Status:      status,
		AppliedAt:   time.Now(),
		Error:       errorMsg,
	}
	j.applicationLog = append(j.applicationLog, record)
}

// GetApplicationLog returns all application records
func (j *JobHunterAgent) GetApplicationLog() []ApplicationRecord {
	return j.applicationLog
}

// GetStats returns job hunter statistics
func (j *JobHunterAgent) GetStats() map[string]interface{} {
	stats := map[string]interface{}{
		"total_applications": len(j.applicationLog),
		"running":            j.running,
		"platforms_enabled":  0,
	}

	statusCounts := make(map[string]int)
	for _, record := range j.applicationLog {
		statusCounts[record.Status]++
	}

	for _, platform := range j.platforms {
		if platform.Enabled {
			stats["platforms_enabled"] = stats["platforms_enabled"].(int) + 1
		}
	}

	stats["status_breakdown"] = statusCounts

	return stats
}

// Helper function
func contains(s, substr string) bool {
	return len(s) >= len(substr) && (s == substr || len(s) > len(substr) &&
		(s[:len(substr)] == substr || s[len(s)-len(substr):] == substr ||
			len(s) > len(substr) && findSubstring(s, substr)))
}

func findSubstring(s, substr string) bool {
	for i := 0; i <= len(s)-len(substr); i++ {
		if s[i:i+len(substr)] == substr {
			return true
		}
	}
	return false
}
