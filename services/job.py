from queue import Empty, Queue
from typing import TYPE_CHECKING, TypedDict

if TYPE_CHECKING:
    from services.storage import SaveOutcome


class AgentState(TypedDict):
    status: str
    message: str


class JobEvent(AgentState):
    agent: int


class Job:
    def __init__(
        self, query: str, public_phrase: str = "", pdf: tuple[str, bytes] | None = None
    ) -> None:
        self.query = query
        self.public_phrase = public_phrase
        self.pdf = pdf
        self.events: Queue[JobEvent] = Queue()
        self.running = True
        self.active_agent = 0
        self.agents: list[AgentState] = [
            {"status": "waiting", "message": ""} for _ in range(3)
        ]
        self.policy_answer = ""
        self.web_answer = ""
        self.record: SaveOutcome | None = None
        self.error: str | None = None

    def emit(self, agent: int, status: str, message: str) -> None:
        if status == "running":
            self.active_agent = agent
        self.events.put({"agent": agent, "status": status, "message": message})

    def drain(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except Empty:
                return

            agent = event["agent"]
            if agent == -1:
                self.running = False
            else:
                self.agents[agent] = {
                    "status": event["status"],
                    "message": event["message"],
                }
