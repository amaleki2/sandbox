
from typing import Optional
import subprocess
from .session import SandboxSession
from .logger import SandboxBaseLogger
from .config import SandboxConfig
from .command_parser import CommandParser


class Sandbox:
    def __init__(
            self,
            session: Optional[SandboxSession] = None,
            config: Optional[SandboxConfig] = None,
            logger: Optional[SandboxBaseLogger] = None
        ):
        if session is None:
            session = SandboxSession.create()
        if config is None:
            raise ValueError("Config must be provided to Sandbox")
        if logger is None:
            raise ValueError("Logger must be provided to Sandbox")

        self.session = session
        self.logger = logger
        self.config = config


    def start(self):
        self.logger.log_terminal_starts()
        while True:
            command = input("Enter a command (type 'exit' to quit): ")
            if command.lower() == 'exit':
                self.logger.log_terminal_exits()
                break

            if not self.config.rate_limiter.can_execute_command():
                self.logger.log_rate_limit_exceeded(command)
                continue

            if not self.config.is_command_allowed(command):
                self.logger.log_command_blocked(command, "Command not in allowed list or is blocked")
                continue

            parsed = CommandParser.parse(command)

            if parsed.is_read_operation:
                for path in parsed.file_paths:
                    if not self.config.can_read_path(path):
                        self.logger.log_command_blocked(command, f"Read access denied for path: {path}")
                        continue

            if parsed.is_write_operation:
                for path in parsed.file_paths:
                    if not self.config.can_write_path(path):
                        self.logger.log_command_blocked(command, f"Write access denied for path: {path}")
                        continue

            if parsed.is_network_operation:
                if not self.config.rate_limiter.can_make_network_request():
                    self.logger.log_rate_limit_exceeded(command)
                    continue

                for domain in parsed.domains:
                    if not self.config.can_access_domain(domain):
                        self.logger.log_command_blocked(command, f"Network access denied for domain: {domain}")
                        continue

                self.config.rate_limiter.record_network_request()

            try:
                self.config.rate_limiter.record_command()
                answer = subprocess.run(command, shell=True, capture_output=True, text=True)
                logger_answer = ""
                if answer.stdout:
                    logger_answer += answer.stdout
                if answer.stderr:
                    logger_answer += " Error: " + answer.stderr

                self.logger.log_command_executed_successfully(command, logger_answer)
            except Exception as e:
                self.logger.log_command_failed(command, e)
