from abc import ABC, abstractmethod
from typing import Optional
from .session import SandboxSession


class SandboxBaseLogger(ABC):
    def __init__(self, session: SandboxSession):
        self.session = session

    def log_terminal_starts(self):
        self._log("Terminal started")

    def log_terminal_exits(self):
        self._log("Terminal exited")

    def log_command_executed_successfully(self, command: str, stdout: Optional[str], stderr: Optional[str]):
        message = f"Command: {command}"
        if stdout:
            message += f"\nStdout: {stdout}"
        if stderr:
            message += f"\nStderr: {stderr}"
        self._log(message)

    def log_command_failed(self, command: str, e: Exception):
        self._log(f"Failed to execute command: {command}\nError: {e}")

    def log_command_blocked(self, command: str, reason: str):
        self._log(f"Blocked command: {command}\nReason: {reason}")

    def log_rate_limit_exceeded(self, command: str):
        self._log(f"Rate limit exceeded for command: {command}")

    @abstractmethod
    def _log(self, message: str):
        pass


class PrintLogger(SandboxBaseLogger):
    def _log(self, message: str):
        print(f"[Session {self.session.session_id}] {message}")


class SandboxLogger(PrintLogger):
    pass