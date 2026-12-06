# Demonstrates middleware tool call limit


from agent_fundamentals.models import chat_model
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.agents.middleware import ToolCallLimitMiddleware

#define global tool call limit

tool_call_limit_global=ToolCallLimitMiddleware(
    run_limit=1,
    exit_behavior="continue"
)

# define tool specific tool call limit : limit applies to a specific field. here i have just defined for 
#understanding purpose but not used while creating agent.

tool_call_limit_specific=ToolCallLimitMiddleware(
    run_limit=1,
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

# define tool registry for investigation | note restart_backend is excluded to maintain tool boundry for the agent
investigation_tool_registry=[
    get_gateway_logs,
    get_backend_health
    ]

# defin model

investigation_model=chat_model.get_chat_model()

# create investigator agent

investigator_agent=create_agent(
    model=investigation_model,
    tools=investigation_tool_registry,
    system_prompt=INVESTIGATION_SYSTEM_PROMPT,
    middleware=[tool_call_limit_global]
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
        }
    )

    # print agent response
    for message in agent_response["messages"]:
        message.pretty_print()

if __name__ == "__main__":
    main()