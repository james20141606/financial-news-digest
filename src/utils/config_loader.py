import os
from pathlib import Path
from typing import Any, Dict

import yaml
from dotenv import load_dotenv


class ConfigLoader:
    """Configuration loader for the application."""

    def __init__(self, config_dir: str = "config"):
        """
        Initialize configuration loader.

        Args:
            config_dir: Path to configuration directory
        """
        self.config_dir = Path(config_dir)
        self._config_cache: Dict[str, Any] = {}

        # Load environment variables
        load_dotenv()

    def load_yaml(self, filename: str) -> Dict[str, Any]:
        """
        Load a YAML configuration file.

        Args:
            filename: Name of the YAML file

        Returns:
            Configuration dictionary
        """
        if filename in self._config_cache:
            return self._config_cache[filename]

        file_path = self.config_dir / filename
        if not file_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        self._config_cache[filename] = config
        return config

    def get_env(self, key: str, default: Any = None) -> Any:
        """
        Get environment variable.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value
        """
        return os.getenv(key, default)

    def get_email_config(self) -> Dict[str, Any]:
        """Get email configuration from environment variables."""
        return {
            'smtp_server': self.get_env('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(self.get_env('SMTP_PORT', '587')),
            'smtp_username': self.get_env('SMTP_USERNAME'),
            'smtp_password': self.get_env('SMTP_PASSWORD'),
            'recipients': [
                email.strip()
                for email in self.get_env('EMAIL_RECIPIENTS', '').split(',')
                if email.strip()
            ],
        }

    def get_api_keys(self) -> Dict[str, str]:
        """Get API keys from environment variables."""
        return {
            'newsapi': self.get_env('NEWSAPI_KEY'),
            'finnhub': self.get_env('FINNHUB_API_KEY'),
        }

    def get_schedule_cron(self) -> str:
        """Get schedule cron expression."""
        return self.get_env('SCHEDULE_CRON', '0 8 * * *')

    @property
    def main_config(self) -> Dict[str, Any]:
        """Get main configuration."""
        return self.load_yaml('config.yaml')

    @property
    def categories_config(self) -> Dict[str, Any]:
        """Get categories configuration."""
        return self.load_yaml('news_categories.yaml')


# Global config instance
config = ConfigLoader()
