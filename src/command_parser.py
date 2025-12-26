import re
import shlex
from typing import List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class ParsedCommand:
    command: str
    file_paths: List[str]
    domains: List[str]
    is_read_operation: bool
    is_write_operation: bool
    is_network_operation: bool


class CommandParser:
    READ_COMMANDS = {'cat', 'less', 'more', 'head', 'tail', 'grep', 'find', 'ls', 'stat', 'file', 'diff'}
    WRITE_COMMANDS = {'touch', 'echo', 'tee', 'dd', 'cp', 'mv', 'rm', 'mkdir', 'rmdir', 'write'}
    NETWORK_COMMANDS = {'curl', 'wget', 'nc', 'netcat', 'ssh', 'scp', 'ftp', 'telnet', 'ping', 'nslookup', 'dig'}

    URL_PATTERN = re.compile(
        r'(?:https?://)?(?:www\.)?([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+)',
        re.IGNORECASE
    )

    @staticmethod
    def parse(command: str) -> ParsedCommand:
        try:
            tokens = shlex.split(command)
        except ValueError:
            tokens = command.split()

        if not tokens:
            return ParsedCommand(
                command=command,
                file_paths=[],
                domains=[],
                is_read_operation=False,
                is_write_operation=False,
                is_network_operation=False
            )

        cmd_name = tokens[0]
        args = tokens[1:]

        is_read = cmd_name in CommandParser.READ_COMMANDS
        is_write = cmd_name in CommandParser.WRITE_COMMANDS
        is_network = cmd_name in CommandParser.NETWORK_COMMANDS

        file_paths = CommandParser._extract_file_paths(cmd_name, args)
        domains = CommandParser._extract_domains(command)

        return ParsedCommand(
            command=command,
            file_paths=file_paths,
            domains=domains,
            is_read_operation=is_read,
            is_write_operation=is_write,
            is_network_operation=is_network
        )

    @staticmethod
    def _extract_file_paths(cmd_name: str, args: List[str]) -> List[str]:
        paths = []

        skip_next = False
        for i, arg in enumerate(args):
            if skip_next:
                skip_next = False
                continue

            if arg.startswith('-'):
                if arg in {'-o', '-f', '-d', '--output', '--file', '-i', '--input'}:
                    skip_next = True
                continue

            if arg.startswith('http://') or arg.startswith('https://'):
                continue

            if arg.startswith('/') or './' in arg or '../' in arg or '\\' in arg:
                paths.append(arg)
            elif '.' in arg and not arg.startswith('.'):
                paths.append(arg)
            elif cmd_name in CommandParser.READ_COMMANDS or cmd_name in CommandParser.WRITE_COMMANDS:
                paths.append(arg)

        return paths

    @staticmethod
    def _extract_domains(command: str) -> List[str]:
        matches = CommandParser.URL_PATTERN.findall(command)
        return list(set(matches))