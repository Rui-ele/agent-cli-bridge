import os
from pathlib import Path
import tempfile
from unittest.mock import patch

# The local CC setup turns the brief check on; fixtures use short synthetic tasks.
os.environ.pop("CC_DELEGATE_BRIEF_CHECK", None)


def temp_workspace(case):
    # Keep all writes inside the checkout, including when the outer sandbox excludes
    # system temp. Seatbelt also allows system temp independently of the workspace.
    parent = Path(__file__).resolve().parents[1] / ".test-tmp"
    parent.mkdir(exist_ok=True)
    temp = tempfile.TemporaryDirectory(dir=parent)
    case.addCleanup(temp.cleanup)
    env = patch.dict(os.environ, CC_DELEGATE_RULES_DIR=str(Path(temp.name) / "rules"))
    env.start()
    case.addCleanup(env.stop)
    return Path(temp.name)
