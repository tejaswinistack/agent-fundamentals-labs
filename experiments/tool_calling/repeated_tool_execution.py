##reusable execution controller that manages multiple rounds of model–tool interactions 
# until the model produces a final response or an execution boundary is reached.

from agent_fundamentals.models import chat_model
from langchain.messages import ToolMessage, HumanMessage
import json
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate

def run_agent(conversation_history,model,model_with_tools,max_iterations,tool_registry):

    iterations = 0
    execute_llm_loop = True
    final_response = None
    status = "failed"

    while execute_llm_loop and iterations < max_iterations:

        model_response = model_with_tools.invoke(conversation_history)

        conversation_history.append(model_response)
        final_response = model_response

        if model_response.tool_calls:
            tool_exec_resp = execute_tools(model_response, tool_registry)
            conversation_history.extend(tool_exec_resp)
            iterations += 1
        else:
            status = "completed"
            execute_llm_loop = False
    if status != "completed" and iterations >= max_iterations:

        conversation_history.append(
            HumanMessage(
                content=(
                    "The investigation iteration limit has been reached. "
                    "Provide your final assessment using the evidence "
                    "already available. Do not request further tools. "
                    "Clearly identify missing information and uncertainty."
                )
            )
        )

        final_response = model.invoke(conversation_history)
        conversation_history.append(final_response)

        status = "completed_with_limit"

    return {
        "status":status,
        "final_response":final_response,
        "conversation_history":conversation_history,
        "iterations":iterations
    }


def execute_tools(llm_response,tool_registry):

    # check if any tools recommended by llm for tool execution
    
    tool_message_list=[]
    for tool_call in llm_response.tool_calls:

        tool_name = tool_call.get("name")
        tool_id = tool_call.get("id")
        tool_args = tool_call.get("args")

        if tool_name not in tool_registry:
            tool_message_list.append(
                ToolMessage(
                    content=f"Unknown tool requested: {tool_name}",
                    tool_call_id=tool_id
                )
            )
            continue

        try:
            function = tool_registry[tool_name]
            function_response = function.invoke(tool_args)

            tool_message_list.append(
                ToolMessage(
                    content=json.dumps(function_response),
                    tool_call_id=tool_id
                )
            )

        except Exception as exc:
            tool_message_list.append(
                ToolMessage(
                    content=f"Tool execution failed: {str(exc)}",
                    tool_call_id=tool_id
                )
            )

    return tool_message_list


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

def main():

    #initialization
    max_iterations=3

    #initialize conversation history
    conversation_history=[]

    # register available tools using python dict
    tool_registry = {
    "get_backend_health": get_backend_health,
    "get_gateway_logs": get_gateway_logs
    }

    #define chat model
    model=chat_model.get_chat_model()

    #define prompt template
    prompt=ChatPromptTemplate.from_messages(
        [
            ("system", """You are an experienced Enterprise Integration Operations Analyst.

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
                Do not perform or claim any remediation actions."""),
            ("human","""Analyse the following integration incident:

                Incident ID: {incident_id}
                Incident Details: {incident_details}
                Transaction ID: {transaction_id}

                Provide:
                1. Initial assessment
                2. Possible causes
                3. Recommended investigation steps
                4. Suggested next action""")
        ]
    )

    #update prompt template with user message to add to conversation history
    initial_messages=prompt.format_messages(
        incident_id = "1234",
        incident_details = "Payment API returning HTTP 502 errors due"
        " to repeated timeouts on 03/12/2026",
        transaction_id=56789
    )
    conversation_history.extend(initial_messages)

    #bind tool to model
    model_with_tools=model.bind_tools(
        [
            get_backend_health, get_gateway_logs
        ]
    )
    # call agent loop executor
    execution_result=run_agent(conversation_history,model,model_with_tools,max_iterations,tool_registry)

    print("Status:", execution_result["status"])
    print("Iterations:", execution_result["iterations"])
    print("Final response:", execution_result["final_response"].content)

if __name__ == "__main__":
    
    main()
