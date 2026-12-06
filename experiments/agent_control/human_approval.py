


from agent_fundamentals.models import chat_model
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

# define specific tool call limit

human_in_loop=HumanInTheLoopMiddleware(
    interrupt_on={
        "restart_backend":{
            "allowed_decisions":["approve","reject"]
        }
    }
)

#define checkpointer for human in loop

investigator_checkpointer= InMemorySaver()

# define thread id for In memory saver

config = {
    "configurable": {
        "thread_id": "payments-incident-001"
    }
}


# define incident investigator prompt

INVESTIGATION_SYSTEM_PROMPT = """
If the investigation confirms that the backend is unavailable
and a restart is an appropriate recovery action, request the
restart_backend tool.

The tool execution requires human approval.
Do not claim that the restart has been executed unless the
tool returns an execution result.
"""

#define investigation request prompts

INVESTIGATION_REQUEST = """
Investigate why the Payments API is returning HTTP 502 errors.
If the evidence supports a backend restart, request the
restart_backend tool.
"""

# define tools

# define tool : get api gateway logs

@tool
def get_gateway_logs(api_name: str) -> str:
    """Retrieve recent gateway logs for the specified API."""

    return """
    API: Payments API
    Error: HTTP 502
    Backend response: Connection timeout
    Timestamp: 10:32 UTC
    """

# define tool : check backend service health

@tool
def get_backend_health(backend_name: str) -> str:
    """Retrieve the current health status of a backend."""

    return """
    Backend: Payments Backend
    Status: UNAVAILABLE
    Health check: FAILED
    """

# define tool : check deployment hitsory

@tool
def get_deployment_history(backend_name: str) -> str:
    """Retrieve recent deployment history for a backend."""

    return """
    Backend: Payments Backend
    Recent deployments: None
    """

# define tool : to take action - recovery operation

@tool
def restart_backend(backend_name: str) -> str:
    """Restart the specified backend service."""

    return f"Restart operation requested for {backend_name}."

# define tool registry for investigation | note restart_backend is excluded to maintain tool boundry for the agent
investigation_tool_registry=[
    get_gateway_logs,
    get_backend_health,
    get_deployment_history,
    restart_backend
    ]

# defin model

investigation_model=chat_model.get_chat_model()

# create investigator agent

investigator_agent=create_agent(
    model=investigation_model,
    tools=investigation_tool_registry,
    system_prompt=INVESTIGATION_SYSTEM_PROMPT,
    middleware=[human_in_loop],
    checkpointer=investigator_checkpointer
)


def main():

    #invoke agent
    
    agent_response=investigator_agent.invoke(
        {
            "messages":[
                HumanMessage(
                    content=INVESTIGATION_REQUEST
                )
            ]
        },
        config=config
    )

    # print agent interrupt
    print("Interrupt:", agent_response.get("__interrupt__"))

    decision = input("Approve or reject restart? ").strip().lower()

    if decision in ["approve", "reject"]:

        if decision == "approve":
            resume_command = Command(
                resume={
                    "decisions": [{"type": "approve"}]
                }
            )
        else:
            resume_command = Command(
                resume={
                    "decisions": [{
                        "type": "reject",
                        "message": "Restart rejected. Do not retry this action."
                    }]
                }
            )

        resumed_response = investigator_agent.invoke(
            resume_command,
            config=config
        )

        for message in resumed_response["messages"]:
            message.pretty_print()


if __name__ == "__main__":
    main()