# topo do src/init_db.py
import os, sys
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from sqlalchemy import text
from src.database import engine, Base
from src.models.user_model import User
from src.models.job_model import Job
from src.models.candidate_model import Candidate
from src.models.score_model import Score
