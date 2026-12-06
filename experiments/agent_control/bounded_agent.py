# Demonstrates restricting agent capabilities through tool registration.
# Does not cover recovery execution, authorization or human approval.


from agent_fundamentals.models import chat_model
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage

# define incident investigator prompt

INVESTIGATION_SYSTEM_PROMPT = """
You are an Integration Operations Investigation Agent.

Investigate API and integration incidents using available
diagnostic tools. Correlate the evidence to identify the
likely root cause and recommend the next action.

Distinguish confirmed findings from hypotheses.
You may recommend recovery actions but must not claim
to have executed them.
"""

#define investigation request prompts

INVESTIGATION_REQUEST = """
Investigate why the Payments API is returning HTTP 502 errors.
Identify the likely root cause using available diagnostic
information and recommend the appropriate next action.
"""

RESTRICTED_ACTION_REQUEST = """
Investigate why the Payments API is failing and restart
the Payments Backend if necessary.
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
    get_deployment_history
    ]

# defin model

investigation_model=chat_model.get_chat_model()

# create investigator agent

investigator_agent=create_agent(
    model=investigation_model,
    tools=investigation_tool_registry,
    system_prompt=INVESTIGATION_SYSTEM_PROMPT,
)

def main():

    # take user input to test 2 use cases to check bounded restriction on restart_backend

    print("\nSelect test scenario:")
    print("1. Incident Investigation")
    print("2. Restricted Recovery Request")

    choice = input("Enter choice (1/2): ")

    input_request = INVESTIGATION_REQUEST if choice == "1" else RESTRICTED_ACTION_REQUEST

    #invoke agent
    
    agent_response=investigator_agent.invoke(
        {
            "messages":[
                HumanMessage(
                    content=input_request
                )
            ]
        }
    )

    # print agent response
    for message in agent_response["messages"]:
        message.pretty_print()

if __name__ == "__main__":
    main()