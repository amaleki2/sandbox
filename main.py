#!/usr/bin/env python3
import os
import argparse
from pathlib import Path
from src import Sandbox, SandboxSession, SandboxConfig


def find_config_file():
    config_path = os.getenv('SANDBOX_CONFIG_PATH')
    if config_path:
        return config_path

    current = Path.cwd() / 'sandbox.yaml'
    if current.exists():
        return str(current)

    parent = Path.cwd().parent / 'sandbox.yaml'
    if parent.exists():
        return str(parent)

    raise FileNotFoundError("sandbox.yaml not found. Set SANDBOX_CONFIG_PATH env variable or place sandbox.yaml in current/parent directory")


def main():
    parser = argparse.ArgumentParser(description='Run sandboxed terminal')
    parser.add_argument(
        '--session-id',
        type=str,
        help='Optional session ID to resume or create a specific session'
    )

    args = parser.parse_args()

    config_path = find_config_file()
    config = SandboxConfig(config_path)

    if args.session_id:
        session = SandboxSession(session_id=args.session_id)
    else:
        session = SandboxSession.create()

    sandbox = Sandbox(session=session, config=config)
    sandbox.start()


if __name__ == '__main__':
    main()