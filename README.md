# Sandbox

A secure terminal sandbox with command filtering, filesystem permissions, network controls, and rate limiting.

## Quick Start

### Build
```bash
docker build -t sandbox .
```

### Run
```bash
docker run -it sandbox
```

### Run with custom config
```bash
docker run -it -v /path/to/sandbox.yaml:/sandbox/sandbox.yaml sandbox
```

### Run locally (without Docker)
```bash
python main.py --config sandbox.yaml
```

## Examples

```bash
Enter a command (type 'exit' to quit): ls
main.py  README.md  sandbox.yaml  src  test

Enter a command (type 'exit' to quit): python -c "print('hello world')"
hello world

Enter a command (type 'exit' to quit): pwd
/sandbox

Enter a command (type 'exit' to quit): rm -rf /
[Session abc123] Blocked command: rm -rf /
Reason: Command not in allowed list or is blocked

Enter a command (type 'exit' to quit): cat /etc/shadow
[Session abc123] Blocked command: cat /etc/shadow
Reason: Read access denied for path: /etc/shadow
```

## Configuration

Edit `sandbox.yaml` to control:
- Allowed/blocked commands
- Filesystem read/write permissions (regex-based)
- Network domain access
- Rate limits

## TODO

- [ ] Improve command parser to handle shell constructs (loops, brace expansion, command substitution)
- [ ] Add OS-level sandboxing support to prevent escape via shell tricks
- [ ] Add process wrapping mode to sandbox arbitrary commands (not just interactive terminal)