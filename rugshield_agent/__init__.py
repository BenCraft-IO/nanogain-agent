"""rugshield-agent: paper-first memecoin research/decision engine."""
from .engine import Config, Decision, PaperPortfolio, Position, evaluate_exit, execution_intent, position_size, score_token

__all__ = ["Config", "Decision", "PaperPortfolio", "Position", "evaluate_exit",
           "execution_intent", "position_size", "score_token"]
__version__ = "0.1.0"
