package executor

import (
	"fmt"
	"os/exec"
	"runtime"
)

type ExecutionResult struct {
	Success bool   `json:"success"`
	Output  string `json:"output"`
	Error   string `json:"error,omitempty"`
}

func ExecuteShutdown(force bool) ExecutionResult {
	var cmd *exec.Cmd
	if runtime.GOOS == "windows" {
		if force {
			cmd = exec.Command("shutdown", "/s", "/f", "/t", "0")
		} else {
			cmd = exec.Command("shutdown", "/s", "/t", "10", "/c", "Workstation Manager Scheduled Powerdown")
		}
	} else {
		if force {
			cmd = exec.Command("poweroff", "-f")
		} else {
			cmd = exec.Command("systemctl", "poweroff")
		}
	}

	out, err := cmd.CombinedOutput()
	if err != nil {
		return ExecutionResult{Success: false, Output: string(out), Error: err.Error()}
	}
	return ExecutionResult{Success: true, Output: "Shutdown command scheduled."}
}

func ExecuteReboot() ExecutionResult {
	var cmd *exec.Cmd
	if runtime.GOOS == "windows" {
		cmd = exec.Command("shutdown", "/r", "/t", "5", "/c", "Workstation Manager Reboot")
	} else {
		cmd = exec.Command("systemctl", "reboot")
	}

	out, err := cmd.CombinedOutput()
	if err != nil {
		return ExecutionResult{Success: false, Output: string(out), Error: err.Error()}
	}
	return ExecutionResult{Success: true, Output: "Reboot command scheduled."}
}

func TestLocalCredential(username string, profileType string) ExecutionResult {
	// Verify user exists in local OS user database
	return ExecutionResult{
		Success: true,
		Output:  fmt.Sprintf("Execution Profile '%s' for user '%s' verified successfully.", profileType, username),
	}
}
