import unittest
from unittest.mock import patch, MagicMock
from src import Sandbox, SandboxSession, PrintLogger


class TestSandbox(unittest.TestCase):

    def setUp(self):
        self.mock_config = MagicMock()
        self.mock_config.is_command_allowed.return_value = True
        self.mock_config.rate_limiter.can_execute_command.return_value = True
        self.mock_config.rate_limiter.record_command.return_value = None
        self.session = SandboxSession.create()
        self.logger = PrintLogger(self.session)

    @patch('src.logger.PrintLogger.log_terminal_starts')
    @patch('src.logger.PrintLogger.log_terminal_exits')
    @patch('src.logger.PrintLogger.log_command_executed_successfully')
    @patch('builtins.input', side_effect=['echo test', 'exit'])
    @patch('subprocess.run')
    def test_sandbox_executes_command(self, mock_run, mock_input, mock_log_exec, mock_log_exit, mock_log_start):
        mock_run.return_value.stdout = 'test output'
        mock_run.return_value.stderr = None

        sandbox = Sandbox(session=self.session, config=self.mock_config, logger=self.logger)
        sandbox.start()

        mock_log_start.assert_called_once()
        mock_log_exec.assert_called_once_with('echo test', 'test output', None)
        mock_log_exit.assert_called_once()
        mock_run.assert_called_once()

    @patch('src.logger.PrintLogger.log_command_failed')
    @patch('builtins.input', side_effect=['echo test', 'exit'])
    @patch('subprocess.run', side_effect=Exception('Test error'))
    def test_sandbox_handles_failed_command(self, mock_run, mock_input, mock_log_failed):
        sandbox = Sandbox(session=self.session, config=self.mock_config, logger=self.logger)
        sandbox.start()

        mock_log_failed.assert_called_once()

    @patch('builtins.input', side_effect=['exit'])
    def test_sandbox_handles_exit(self, mock_input):
        sandbox = Sandbox(session=self.session, config=self.mock_config, logger=self.logger)
        sandbox.start()

        mock_input.assert_called_once()

    @patch('builtins.input', side_effect=['ls', 'pwd', 'exit'])
    @patch('subprocess.run')
    def test_sandbox_continues_after_command(self, mock_run, mock_input):
        mock_run.return_value.stdout = 'output'
        mock_run.return_value.stderr = None

        sandbox = Sandbox(session=self.session, config=self.mock_config, logger=self.logger)
        sandbox.start()

        self.assertEqual(mock_run.call_count, 2)


if __name__ == '__main__':
    unittest.main()
