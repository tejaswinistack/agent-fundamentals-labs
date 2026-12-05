from agent_fundamentals.models import chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool

def main():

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
                3. When backend health information is required and the backend identity is known, use the `get_backend_health` tool to retrieve its current status and response time before completing your assessment.
                4. Base your analysis on the actual tool results and incident information. Do not invent diagnostic findings.
                5. Clearly distinguish confirmed observations from possible causes and hypotheses.
                6. If required information is unavailable or ambiguous, state what is missing rather than guessing.
                7. Recommend appropriate next investigation steps based on the evidence.

                Do not claim that a tool has executed unless you receive its result.
                Do not recommend remediation solely on the basis of an unverified hypothesis.
                Do not perform or claim any remediation actions."""),
            ("human","""Analyse the following integration incident:

                Incident ID: {incident_id}
                Incident Details: {incident_details}

                Provide:
                1. Initial assessment
                2. Possible causes
                3. Recommended investigation steps
                4. Suggested next action""")
        ]
    )

    #bind tool to model
    model_with_tools=model.bind_tools(
        [
            get_backend_health
        ]
    )

    #define chain
    chain= prompt | model_with_tools

    #invoke chain
    response=chain.invoke(
        {
            "incident_id" : "1234",
            "incident_details" : "Payment API returning HTTP 502 errors due"
            " to repeated upstream timeouts."
        }
    )

    print("Response details:", response.content)
    print("Response Tool details:",response.tool_calls)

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

if __name__=="__main__":
    main()

