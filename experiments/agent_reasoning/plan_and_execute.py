
# ------------ incomplete implementation---------------------
# -----------understanding plan-and-execute is enough, no need to implement the framework internals


from pydantic import BaseModel, Field
from enum import Enum

from langchain_core.prompts import ChatPromptTemplate
from agent_fundamentals.models.chat_model import get_chat_model

#define task status enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

#Define pydantic model for PlanTask : represents one task.

class PlanTask(BaseModel):
    task_id:str = Field(description="Unique identifier for the task")
    description:str = Field(description="What the task must accomplish")
    expected_output:str = Field(description="What information the task should produce")
    depends_on:list[str] = Field(
        description="IDs of prerequisite tasks", 
        default_factory=list
        )
    status:TaskStatus = Field(
        description="Current execution status", 
        default= TaskStatus.PENDING
        )

# define pydantic model for Plan : represents a collection of tasks belonging to one goal

class Plan(BaseModel):
    goal:str = Field(description="Overall objective")
    tasks:list[PlanTask] = Field(description="Collection of investigation tasks")
    reasoning_summary:str = Field(description="Brief explanation of the planning approach")

# define WorkflowStatus enum

class WorkflowStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    COMPLETED_WITH_LIMIT = "completed_with_limit"

# define pydantic model for AgentState : represents the current condition of the entire execution workflow.

class AgentState(BaseModel):
    goal: str = Field(description="Original user objective")
    plan: Plan = Field(description="Current execution plan")
    completed_tasks: list[str] = Field(
        default_factory=list,
        description="IDs of successfully completed tasks"
    )
    observations: list[str] = Field(
        default_factory=list,
        description="Evidence collected during task execution"
    )
    current_task_id: str | None = Field(
        default=None,
        description="ID of the currently executing task"
    )
    iteration_count: int = Field(
        default=0,
        description="Number of execution and replanning cycles"
    )
    status: WorkflowStatus = Field(
        default=WorkflowStatus.IN_PROGRESS,
        description="Overall workflow execution status"
    )
    final_result: str | None = Field(
        default=None,
        description="Final investigation result"
    )

# define planner model with Plan pydantic validation of response : 

model = get_chat_model()
planner_model = model.with_structured_output(Plan)

#define planner prompt

planner_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an enterprise integration operations planning assistant.

        Your responsibility is to create a diagnostic investigation plan.

        Follow these rules:
        1. Break the investigation goal into actionable tasks.
        2. Assign a unique task ID to every task (T1, T2, T3...).
        3. Provide a clear description for each task.
        4. Define the expected output of each task.
        5. Identify dependencies between tasks.
        6. Keep tasks focused and logically ordered.
        7. Do not include production remediation or configuration changes.
        8. Include a brief reasoning summary explaining the investigation approach.
        """
    ),
    (
        "human",
        "Create an investigation plan for this goal: {goal}"
    )
])

# compose planner chain

planner = planner_prompt | planner_model

# define create plan
 
def create_plan(goal: str) -> Plan:
    generated_plan = planner.invoke({"goal": goal})
    return generated_plan

