import uuid
from dataclasses import dataclass
from typing import Any, Optional
import subprocess


@dataclass
class SandboxSession:
    session_id: str

    @classmethod
    def create(cls) -> 'SandboxSession':
        session_id = uuid.uuid4().hex
        return cls(session_id=session_id)


class SandboxLogger:
    def __init__(self, session: SandboxSession):
        self.session = session
    
    def log_terminal_starts(self):
        self._log("Terminal started")
    
    def log_terminal_exits(self):
        self._log("Terminal exited")
    
    def log_command_executed_successfully(self, command: str, output: Any): 
        self._log(f"command {command} gave this: {output}")
    
    def log_command_failed(self, command: str, e: Exception):
        self._log(f"Failed to execute command: {command}\nError: {e}")

    def _log(self, message: str):
        print(f"[Session {self.session.session_id}] {message}")


class Sandbox:
    def __init__(self, session: Optional[SandboxSession] = None):
        if session is None:
            session = SandboxSession.create()
        self.session = session
        self.logger = SandboxLogger(session)

    def start(self):
        self.logger.log_terminal_starts()
        while True:
            command = input("Enter a command (type 'exit' to quit): ")
            if command.lower() == 'exit':
                self.logger.log_terminal_exits()
                break
            
            try:
                answer = subprocess.run(command, shell=True)
                self.logger.log_command_executed_successfully(command, answer)
            except Exception as e:
                self.logger.log_command_failed(command, e)
