# Evaluates whether all mandatory diagnostic tools executed successfully.
# Inspects actual tool execution results rather than relying on the agent's final response.
# Marks the investigation complete only when all required diagnostic steps succeed.
# This verifies investigation completeness, not root-cause confirmation or incident resolution.

#---control at application runtime without give full atonomy to llm---


from agent_fundamentals.models import chat_model
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage, ToolMessage
from langchain.agents.middleware import ToolCallLimitMiddleware

# define specific tool call limit

tool_call_limit_specific=ToolCallLimitMiddleware(
    run_limit=0,
    tool_name="get_backend_health",
    exit_behavior="continue"
)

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
    middleware=[tool_call_limit_specific]
)

def evaluate_investigation_completion(agent_result):

    # Check whether all required diagnostic steps were completed.
    required_tools = {
        "get_gateway_logs",
        "get_backend_health",
        "get_deployment_history",
    }

    # Identify successfully executed diagnostic tools.
    successful_tools = {
        message.name
        for message in agent_result["messages"]
        if isinstance(message, ToolMessage)
        and message.status == "success"
    }

    missing_tools = required_tools - successful_tools

    investigation_status = (
        "completed" if not missing_tools else "incomplete"
    )

    return investigation_status, missing_tools


def main():

    #invoke agent
    
    agent_response=investigator_agent.invoke(
        {
            "messages":[
                HumanMessage(
                    content=INVESTIGATION_REQUEST
                )
            ]
        }
    )

    # verify if stopping condition are satisfied : application runtime level execution checks

    investigation_status, missing_tools = evaluate_investigation_completion(agent_response)

    print("Investigation status:", investigation_status)
    print("Missing tools:", missing_tools)

if __name__ == "__main__":
    main()