import sys
from subprocess import CalledProcessError

from .av import cli


def main():
    try:
        cli()
    except KeyboardInterrupt:
        sys.exit(0)
    except CalledProcessError:
        sys.exit(1)
