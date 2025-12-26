import unittest
from unittest.mock import patch
from src import Sandbox, SandboxSession


class TestSandbox(unittest.TestCase):

    @patch('src.SandboxLogger.log_terminal_starts')
    @patch('src.SandboxLogger.log_terminal_exits')
    @patch('src.SandboxLogger.log_command_executed_successfully')
    @patch('builtins.input', side_effect=['echo test', 'exit'])
    @patch('subprocess.run')
    def test_sandbox_executes_command(self, mock_run, mock_input, mock_log_exec, mock_log_exit, mock_log_start):
        session = SandboxSession.create()
        sandbox = Sandbox(session)
        sandbox.start()

        mock_log_start.assert_called_once()
        mock_log_exec.assert_called_once_with('echo test', mock_run.return_value)
        mock_log_exit.assert_called_once()
        mock_run.assert_called_once()

    @patch('src.SandboxLogger.log_command_failed')
    @patch('builtins.input', side_effect=['bad command', 'exit'])
    @patch('subprocess.run', side_effect=Exception('Test error'))
    def test_sandbox_handles_failed_command(self, mock_run, mock_input, mock_log_failed):
        session = SandboxSession.create()
        sandbox = Sandbox(session)
        sandbox.start()

        mock_log_failed.assert_called_once()

    @patch('builtins.input', side_effect=['exit'])
    def test_sandbox_handles_exit(self, mock_input):
        session = SandboxSession.create()
        sandbox = Sandbox(session)
        sandbox.start()

        mock_input.assert_called_once()

    @patch('builtins.input', side_effect=['cmd1', 'cmd2', 'exit'])
    @patch('subprocess.run')
    def test_sandbox_continues_after_command(self, mock_run, mock_input):
        session = SandboxSession.create()
        sandbox = Sandbox(session)
        sandbox.start()

        self.assertEqual(mock_run.call_count, 2)


if __name__ == '__main__':
    unittest.main()
