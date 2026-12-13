from app.database import Base
from app.models import User, Job, SavedJob
for constraint in SavedJob.__table__.constraints:
    print(type(constraint).__name__, constraint.name)

    if hasattr(constraint, "columns"):
        print([column.name for column in constraint.columns])