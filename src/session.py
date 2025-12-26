import uuid
from dataclasses import dataclass


@dataclass
class SandboxSession:
    session_id: str

    @classmethod
    def create(cls) -> 'SandboxSession':
        session_id = uuid.uuid4().hex
        return cls(session_id=session_id)
