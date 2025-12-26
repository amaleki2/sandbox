import yaml
import re
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass
from collections import deque
from datetime import datetime, timedelta


@dataclass
class RateLimitConfig:
    max_commands_per_minute: int
    max_network_requests_per_minute: int
    max_file_operations_per_minute: int


class RateLimiter:
    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.command_timestamps = deque()
        self.network_timestamps = deque()
        self.file_op_timestamps = deque()

    def _clean_old_timestamps(self, timestamps: deque):
        cutoff = datetime.now() - timedelta(minutes=1)
        while timestamps and timestamps[0] < cutoff:
            timestamps.popleft()

    def can_execute_command(self) -> bool:
        self._clean_old_timestamps(self.command_timestamps)
        return len(self.command_timestamps) < self.config.max_commands_per_minute

    def record_command(self):
        self.command_timestamps.append(datetime.now())

    def can_make_network_request(self) -> bool:
        self._clean_old_timestamps(self.network_timestamps)
        return len(self.network_timestamps) < self.config.max_network_requests_per_minute

    def record_network_request(self):
        self.network_timestamps.append(datetime.now())

    def can_perform_file_operation(self) -> bool:
        self._clean_old_timestamps(self.file_op_timestamps)
        return len(self.file_op_timestamps) < self.config.max_file_operations_per_minute

    def record_file_operation(self):
        self.file_op_timestamps.append(datetime.now())


class SandboxConfig:
    def __init__(self, config_path: str = "sandbox.yaml"):
        self.config_path = config_path
        self._load_config()
        self._compile_patterns()
        self.rate_limiter = RateLimiter(self.rate_limit_config)

    def _load_config(self):
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        self.blocked_commands = config.get('commands', {}).get('blocked', [])
        self.allowed_commands = config.get('commands', {}).get('allowed', [])

        fs_config = config.get('filesystem', {})
        self.allow_read_patterns = fs_config.get('allow_read', [])
        self.deny_read_patterns = fs_config.get('deny_read', [])
        self.allow_write_patterns = fs_config.get('allow_write', [])
        self.deny_write_patterns = fs_config.get('deny_write', [])

        net_config = config.get('network', {})
        self.allow_domain_patterns = net_config.get('allow_domains', [])
        self.deny_domain_patterns = net_config.get('deny_domains', [])

        rate_config = config.get('rate_limiting', {})
        self.rate_limit_config = RateLimitConfig(
            max_commands_per_minute=rate_config.get('max_commands_per_minute', 60),
            max_network_requests_per_minute=rate_config.get('max_network_requests_per_minute', 30),
            max_file_operations_per_minute=rate_config.get('max_file_operations_per_minute', 100)
        )

    def _compile_patterns(self):
        self.allow_read_regex = [re.compile(p) for p in self.allow_read_patterns]
        self.deny_read_regex = [re.compile(p) for p in self.deny_read_patterns]
        self.allow_write_regex = [re.compile(p) for p in self.allow_write_patterns]
        self.deny_write_regex = [re.compile(p) for p in self.deny_write_patterns]
        self.allow_domain_regex = [re.compile(p) for p in self.allow_domain_patterns]
        self.deny_domain_regex = [re.compile(p) for p in self.deny_domain_patterns]

    def is_command_allowed(self, command: str) -> bool:
        cmd_name = command.strip().split()[0] if command.strip() else ""

        if cmd_name in self.blocked_commands:
            return False

        if self.allowed_commands and cmd_name not in self.allowed_commands:
            return False

        return True

    def can_read_path(self, path: str) -> bool:
        for pattern in self.deny_read_regex:
            if pattern.match(path):
                return False

        if not self.allow_read_regex:
            return True

        for pattern in self.allow_read_regex:
            if pattern.match(path):
                return True

        return False

    def can_write_path(self, path: str) -> bool:
        for pattern in self.deny_write_regex:
            if pattern.match(path):
                return False

        if not self.allow_write_regex:
            return True

        for pattern in self.allow_write_regex:
            if pattern.match(path):
                return True

        return False

    def can_access_domain(self, domain: str) -> bool:
        for pattern in self.deny_domain_regex:
            if pattern.match(domain):
                return False

        if not self.allow_domain_regex:
            return True

        for pattern in self.allow_domain_regex:
            if pattern.match(domain):
                return True

        return False