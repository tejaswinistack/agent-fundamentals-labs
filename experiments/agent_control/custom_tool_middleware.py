# Demonstrates custom middleware interception of tool execution.
# Logs tool requests and results before returning control to the agent.


from agent_fundamentals.models import chat_model
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.agents.middleware import wrap_tool_call

# Custom middleware for tool execution logging

@wrap_tool_call
def tool_logging_middleware(request, handler):

    # Inspect tool request before execution
    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    print(f"\n[TOOL STARTED] {tool_name}")
    print(f"Arguments: {tool_args}")

    # Continue execution and capture tool result
    result = handler(request)

    # Inspect result after execution
    print(f"[TOOL COMPLETED] {tool_name}")
    print(f"Result: {result.content}")

    return result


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
    middleware=[tool_logging_middleware]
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

if __name__ == "__main__":
    main()