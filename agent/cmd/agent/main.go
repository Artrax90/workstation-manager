package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"time"

	"workstation-agent/internal/collector"
	"workstation-agent/internal/executor"

	"github.com/kardianos/service"
)

type Config struct {
	ServerURL string `json:"server_url"`
	Token     string `json:"token"`
	Group     string `json:"group"`
	DeviceID  string `json:"device_id"`
	AuthToken string `json:"auth_token"`
}

type program struct {
	cfg        *Config
	configPath string
	exit       chan struct{}
}

func (p *program) Start(s service.Service) error {
	p.exit = make(chan struct{})
	go p.run()
	return nil
}

func (p *program) Stop(s service.Service) error {
	close(p.exit)
	return nil
}

func (p *program) run() {
	log.Println("[WM-AGENT] Workstation Manager Agent v1.0.0 started.")

	// 1. Enrollment check
	if p.cfg.DeviceID == "" {
		log.Println("[WM-AGENT] Workstation not enrolled. Starting enrollment handshake...")
		if err := p.enroll(); err != nil {
			log.Printf("[WM-AGENT] Enrollment failed: %v. Retrying in 15 seconds...\n", err)
			time.Sleep(15 * time.Second)
		}
	}

	// 2. Heartbeat & telemetry loop
	ticker := time.NewTicker(30 * time.Second)
	defer ticker.Stop()

	// Initial heartbeat immediately
	p.sendHeartbeat()

	for {
		select {
		case <-ticker.C:
			p.sendHeartbeat()
		case <-p.exit:
			log.Println("[WM-AGENT] Workstation Agent stopping.")
			return
		}
	}
}

func (p *program) enroll() error {
	host, mac, ip, osName, osVer := collector.GetSystemIdentity()
	snap := collector.CollectHardwareSnapshot()

	payload := map[string]interface{}{
		"token":             p.cfg.Token,
		"hostname":          host,
		"mac":               mac,
		"ip":                ip,
		"os_name":           osName,
		"os_version":        osVer,
		"agent_version":     "1.0.0",
		"hardware_snapshot": snap,
	}

	body, _ := json.Marshal(payload)
	url := fmt.Sprintf("%s/api/v1/agents/enroll", p.cfg.ServerURL)

	resp, err := http.Post(url, "application/json", bytes.NewReader(body))
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("server returned HTTP %d", resp.StatusCode)
	}

	var res struct {
		DeviceID  string `json:"device_id"`
		AuthToken string `json:"auth_token"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&res); err != nil {
		return err
	}

	p.cfg.DeviceID = res.DeviceID
	p.cfg.AuthToken = res.AuthToken

	// Save persisted config
	if data, err := json.MarshalIndent(p.cfg, "", "  "); err == nil {
		_ = os.WriteFile(p.configPath, data, 0600)
	}

	log.Printf("[WM-AGENT] Enrollment SUCCESS! Device ID: %s\n", res.DeviceID)
	return nil
}

func (p *program) sendHeartbeat() {
	if p.cfg.DeviceID == "" {
		_ = p.enroll()
		return
	}

	metrics := collector.CollectMetrics()
	payload := map[string]interface{}{
		"device_id":      p.cfg.DeviceID,
		"auth_token":     p.cfg.AuthToken,
		"agent_version":  "1.0.0",
		"current_user":   metrics.CurrentUser,
		"cpu_usage":      metrics.CPUUsage,
		"ram_usage":      metrics.RAMUsage,
		"disk_usage":     metrics.DiskUsage,
		"network_rx_mb":  metrics.NetworkRxMB,
		"network_tx_mb":  metrics.NetworkTxMB,
		"uptime":         metrics.Uptime,
	}

	body, _ := json.Marshal(payload)
	url := fmt.Sprintf("%s/api/v1/agents/heartbeat", p.cfg.ServerURL)

	resp, err := http.Post(url, "application/json", bytes.NewReader(body))
	if err != nil {
		log.Printf("[WM-AGENT] Heartbeat failed: %v\n", err)
		return
	}
	defer resp.Body.Close()
}

func main() {
	svcFlag := flag.String("service", "", "Control the system service: install, uninstall, start, stop")
	serverFlag := flag.String("server", "http://127.0.0.1:8000", "Workstation Manager server URL")
	tokenFlag := flag.String("token", "WM-7F4K-29MZ-8A21", "Temporary enrollment token")
	groupFlag := flag.String("group", "Office", "Default group assignment")
	configFlag := flag.String("config", "config.json", "Path to config file")
	flag.Parse()

	// Load or initialize config
	cfg := &Config{
		ServerURL: *serverFlag,
		Token:     *tokenFlag,
		Group:     *groupFlag,
	}

	configPath := *configFlag
	if !filepath.IsAbs(configPath) {
		exeDir, _ := os.Executable()
		configPath = filepath.Join(filepath.Dir(exeDir), *configFlag)
	}

	if data, err := os.ReadFile(configPath); err == nil {
		_ = json.Unmarshal(data, cfg)
	}

	svcConfig := &service.Config{
		Name:        "WorkstationAgent",
		DisplayName: "Workstation Manager Agent",
		Description: "Background daemon for centralized physical PC management, WoL lifecycle, and hardware inventory.",
	}

	prg := &program{cfg: cfg, configPath: configPath}
	s, err := service.New(prg, svcConfig)
	if err != nil {
		log.Fatalf("[WM-AGENT] Service init error: %v", err)
	}

	if *svcFlag != "" {
		err = service.Control(s, *svcFlag)
		if err != nil {
			log.Fatalf("[WM-AGENT] Failed to %s service: %v", *svcFlag, err)
		}
		fmt.Printf("[WM-AGENT] Service %s successfully.\n", *svcFlag)
		return
	}

	if err := s.Run(); err != nil {
		log.Fatal(err)
	}
}
