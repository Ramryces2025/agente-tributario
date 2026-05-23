from enum import StrEnum


class AgentAction(StrEnum):
    PLAN = "PLAN"
    RETRIEVE = "RETRIEVE"
    SUMMARIZE = "SUMMARIZE"
    REASON = "REASON"
    REFINE = "REFINE"
    FINAL_ANSWER = "FINAL_ANSWER"
    STOP = "STOP"
