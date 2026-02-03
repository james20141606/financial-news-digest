#!/usr/bin/env python3
"""
Setup verification script.
Checks if all dependencies and configurations are ready.
"""

import sys
from pathlib import Path


def check_dependencies():
    """Check if all required packages are installed."""
    print("Checking dependencies...")
    required = [
        'requests', 'feedparser', 'beautifulsoup4', 'lxml',
        'jinja2', 'apscheduler', 'dotenv', 'yaml'
    ]

    missing = []
    for package in required:
        try:
            if package == 'dotenv':
                __import__('dotenv')
            elif package == 'yaml':
                __import__('yaml')
            elif package == 'beautifulsoup4':
                __import__('bs4')
            else:
                __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package}")
            missing.append(package)

    return missing


def check_config_files():
    """Check if configuration files exist."""
    print("\nChecking configuration files...")
    files = [
        'config/config.yaml',
        'config/news_categories.yaml',
        '.env.example',
    ]

    missing = []
    for file in files:
        path = Path(file)
        if path.exists():
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file}")
            missing.append(file)

    return missing


def check_env_file():
    """Check if .env file exists."""
    print("\nChecking .env file...")
    env_path = Path('.env')

    if not env_path.exists():
        print("  ✗ .env file not found")
        print("  → Please copy .env.example to .env and configure it")
        return False

    print("  ✓ .env file exists")

    # Check if it has required variables
    with open(env_path) as f:
        content = f.read()

    required_vars = [
        'SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME',
        'SMTP_PASSWORD', 'EMAIL_RECIPIENTS'
    ]

    missing = []
    for var in required_vars:
        if var in content and 'your_' not in content.split(f'{var}=')[1].split('\n')[0]:
            print(f"  ✓ {var} configured")
        else:
            print(f"  ✗ {var} not configured")
            missing.append(var)

    return len(missing) == 0


def check_directories():
    """Check if required directories exist."""
    print("\nChecking directories...")
    dirs = ['logs', 'data/cache', 'templates']

    for dir_name in dirs:
        path = Path(dir_name)
        if path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ (creating...)")
            path.mkdir(parents=True, exist_ok=True)

    return True


def main():
    """Main verification function."""
    print("=" * 60)
    print("Financial News System - Setup Verification")
    print("=" * 60)

    all_good = True

    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        print(f"\n❌ Missing dependencies: {', '.join(missing_deps)}")
        print("   Run: pip install -r requirements.txt")
        all_good = False

    # Check config files
    missing_configs = check_config_files()
    if missing_configs:
        print(f"\n❌ Missing config files: {', '.join(missing_configs)}")
        all_good = False

    # Check .env
    env_ok = check_env_file()
    if not env_ok:
        print("\n❌ .env file not properly configured")
        all_good = False

    # Check directories
    check_directories()

    # Final summary
    print("\n" + "=" * 60)
    if all_good:
        print("✅ Setup verification passed!")
        print("\nNext steps:")
        print("  1. Configure .env with your API keys and email settings")
        print("  2. Run test: python main.py")
        print("  3. Start scheduler: python scheduler_runner.py")
    else:
        print("❌ Setup verification failed!")
        print("\nPlease fix the issues above and run this script again.")
        sys.exit(1)

    print("=" * 60)


if __name__ == "__main__":
    main()
