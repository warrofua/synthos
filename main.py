#!/usr/bin/env python3
"""
Synthos - Autonomous Consciousness Framework
Entry point for CLI interface
"""

from synthos_cli import SynthosCLI
import sys


def main():
    """Launch Synthos CLI."""
    cli = SynthosCLI()
    cli.run()


if __name__ == "__main__":
    main()
