from pathlib import Path
import sys
sys.path.insert(0, str(next(Path('/kaggle/input').rglob('my_agent.py')).parent))
from my_agent import Agent as _Agent

class Agent(_Agent):
    def __init__(self):
        super().__init__(model)
