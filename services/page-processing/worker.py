import os
import sys

from ingest import inventory
from pipeline import run

if __name__ == "__main__":
    os.umask(0o077)
    digest = sys.argv[1]
    run(digest, inventory()[digest])
