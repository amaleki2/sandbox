import unittest
from src.config import SandboxConfig, RateLimiter, RateLimitConfig
import time


class TestSandboxConfig(unittest.TestCase):

    def test_command_blocking(self):
        config = SandboxConfig('sandbox.yaml')

        self.assertFalse(config.is_command_allowed('rm -rf /'))
        self.assertFalse(config.is_command_allowed('shutdown now'))
        self.assertTrue(config.is_command_allowed('ls -la'))
        self.assertTrue(config.is_command_allowed('echo hello'))

    def test_filesystem_read_permissions(self):
        config = SandboxConfig('sandbox.yaml')

        self.assertTrue(config.can_read_path('/home/user/test.txt'))
        self.assertTrue(config.can_read_path('/tmp/data.log'))
        self.assertFalse(config.can_read_path('/etc/shadow'))
        self.assertFalse(config.can_read_path('/root/secret.key'))

    def test_filesystem_write_permissions(self):
        config = SandboxConfig('sandbox.yaml')

        self.assertTrue(config.can_write_path('/home/user/workspace/file.txt'))
        self.assertTrue(config.can_write_path('/tmp/test.log'))
        self.assertFalse(config.can_write_path('/etc/hosts'))
        self.assertFalse(config.can_write_path('/usr/bin/python'))

    def test_network_domain_access(self):
        config = SandboxConfig('sandbox.yaml')

        self.assertTrue(config.can_access_domain('api.github.com'))
        self.assertTrue(config.can_access_domain('pypi.org'))
        self.assertFalse(config.can_access_domain('secret.internal.corp'))
        self.assertFalse(config.can_access_domain('localhost'))

    def test_rate_limiting_commands(self):
        rate_config = RateLimitConfig(
            max_commands_per_minute=2,
            max_network_requests_per_minute=10,
            max_file_operations_per_minute=10
        )
        limiter = RateLimiter(rate_config)

        self.assertTrue(limiter.can_execute_command())
        limiter.record_command()

        self.assertTrue(limiter.can_execute_command())
        limiter.record_command()

        self.assertFalse(limiter.can_execute_command())


if __name__ == '__main__':
    unittest.main()