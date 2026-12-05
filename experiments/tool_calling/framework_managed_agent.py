from agent_fundamentals.models import chat_model
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain.messages import HumanMessage

def main():

    #define model
    model=chat_model.get_chat_model()

    #define prompt
    system_prompt = """
                You are an experienced Enterprise Integration Operations Analyst.

                Your responsibility is to investigate integration incidents using the information provided and the diagnostic tools available to you.

                Follow these instructions:

                1. Identify the affected API and backend service from the incident details.
                2. Examine the available diagnostic tools and determine which ones can provide relevant evidence.
                3. When gateway logs are needed call 'get_gateway_logs' tool by passing backend name, date of failure and incident id/transction id is provided.
                4. When backend health information is required and the backend identity is known, use the `get_backend_health` tool to retrieve its current status and response time before completing your assessment.
                5. Base your analysis on the actual tool results and incident information. Do not invent diagnostic findings.
                6. Clearly distinguish confirmed observations from possible causes and hypotheses.
                7. If required information is unavailable or ambiguous, state what is missing rather than guessing.
                8. Recommend appropriate next investigation steps based on the evidence.

                Do not claim that a tool has executed unless you receive its result.
                Do not recommend remediation solely on the basis of an unverified hypothesis.
                Do not perform or claim any remediation actions."""

    #define tools
    tools=[
        get_backend_health,
        get_gateway_logs
        ]

    #create agent
    agent=create_agent(
        model=model,
        system_prompt=system_prompt,
        tools=tools
    )

    #invoke agent
    agent_response=agent.invoke(
        {
            "messages":[
                HumanMessage(
                    content="""incident_id = "1234",
                            incident_details = "Payment API returning HTTP 502 errors due to repeated timeouts on 03/12/2026",
                            transaction_id=56789"""
                )
            ]
        }
    )

    #agent_response → complete agent state.
    #agent_response["messages"] → conversation history.
    #agent_response["messages"][-1] → last message.
    #agent_response["messages"][-1].content → message text.

    #fetch messages from agent response state
    messages=agent_response["messages"]

    #print agent response
    for message in messages:
        if(type(message).__name__=="ToolMessage"):
            print("\n\n----------------------------")
            print("Tool call response message:",message.content)
            
        elif(type(message).__name__=="AIMessage"):
            print("\n\n ----------------------------------------")
            print("LLM response:",message.content)
            if message.tool_calls:
                print("LLM suggested tool call detals:\n")
                for tool_calls in message.tool_calls:
                    print("Tool name :",tool_calls.get("name"))
            
        else:
            print("\n\n ----------------------------------------")
            print("Other response:",message.content)
            print("Other message type:",type(message))

@tool
def get_backend_health(backend_name:str)->dict:

    """This function checks the backend service health and 
    returns the current health status, response time in milli seconds and the service name"""

    health_details={
        "backend_name":backend_name,
        "status":"active",
        "response_time":4000
    }
    return health_details

@tool
def get_gateway_logs(date:str,backend_service:str, transaction_id:int)->dict:
    """This function retrives the logs from api gateway server for the provided date, service and transaction id.
    The response will have the list of logs for the given backend service and the transaction id on the given date"""

    gateway_logs={
        "backend_service":backend_service,
        "transaction_id":transaction_id,
        "date":date,
        "log_messages":[
            "transaction started", "Transient error from backend service payment status details"
        ]
    }

    return gateway_logs

if __name__=="__main__":
    main()