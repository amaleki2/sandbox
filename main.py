#!/usr/bin/env python3
import os
import argparse
from pathlib import Path
from src import Sandbox, SandboxSession, SandboxConfig, PrintLogger, SandboxBaseLogger


def find_config_file(config_arg=None):
    if config_arg:
        return config_arg

    config_path = os.getenv('SANDBOX_CONFIG_PATH')
    if config_path:
        return config_path

    current = Path.cwd() / 'sandbox.yaml'
    if current.exists():
        return str(current)

    parent = Path.cwd().parent / 'sandbox.yaml'
    if parent.exists():
        return str(parent)

    raise FileNotFoundError("sandbox.yaml not found. Set SANDBOX_CONFIG_PATH env variable, use --config argument, or place sandbox.yaml in current/parent directory")


def get_logger(logger_type: str, session: SandboxSession) -> SandboxBaseLogger:
    if logger_type == 'print':
        return PrintLogger(session)
    else:
        raise ValueError(f"Unknown logger type: {logger_type}")


def main():
    parser = argparse.ArgumentParser(description='Run sandboxed terminal')
    parser.add_argument(
        '--session-id',
        type=str,
        help='Optional session ID to resume or create a specific session'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to sandbox config YAML file'
    )
    parser.add_argument(
        '--logger',
        type=str,
        default='print',
        choices=['print'],
        help='Logger type to use (default: print)'
    )

    args = parser.parse_args()

    config_path = find_config_file(args.config)
    config = SandboxConfig(config_path)

    if args.session_id:
        session = SandboxSession(session_id=args.session_id)
    else:
        session = SandboxSession.create()

    logger = get_logger(args.logger, session)

    sandbox = Sandbox(session=session, config=config, logger=logger)
    sandbox.start()


if __name__ == '__main__':
    main()