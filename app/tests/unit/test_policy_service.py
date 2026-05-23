from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.application.use_cases.submit_feedback import PolicyService
from app.core.config import Settings
from app.infrastructure.db.base import Base


def test_policy_service_honors_requested_policy() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    service = PolicyService(session, Settings(DATABASE_URL="sqlite:///:memory:", RL_ENABLED=True))

    policy = service.choose_policy("balanced")

    assert policy["policy_name"] == "balanced"
    assert policy["rag_top_k"] == 6
    session.close()
