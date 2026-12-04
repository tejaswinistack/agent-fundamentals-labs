from agent_fundamentals.models import chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnableLambda

def main():

    #define consolidation prompt
    consolidate_prompt=ChatPromptTemplate.from_messages(
        [
            ("system", """You are an experienced Enterprise Integration Operations Analyst.

            Consolidate the final incident response for user with given info
                 
            1. Incident analysis
            2. Incident severity
                     
            Do not invent impact information that has not been provided.
            If insufficient information is available, explicitly state the assumptions
            and additional information required.""" ),
            ("human","""Generate an end-user incident report in no more than 10 lines.

                Use the following information:

                Technical analysis:
                {analysis_output}

                Severity assessment:
                {severity_output}

                Include the confirmed observations, assessed severity,
                potential business impact and recommended next action.
                Clearly identify any information that remains unverified.
            """)
        ]
    )

    # define incident analysis prompy template
    analysis_prompt=ChatPromptTemplate.from_messages(
        [
            ("system","""You are an experienced Enterprise Integration Operations Analyst.

                Analyse integration incidents based on the information provided.

                Your responsibilities:
                1. Identify possible technical causes.
                2. Distinguish confirmed observations from hypotheses.
                3. Recommend diagnostic steps to investigate the incident.
                4. Suggest the next appropriate action.

                Do not assume a root cause without sufficient evidence.
                Do not claim that any investigation or remediation has been executed."""),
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

    # define severity assessment prompt template
    severity_prompt=ChatPromptTemplate.from_messages([
        ("system","""You are an Enterprise IT Incident Severity Analyst.

        Assess the severity of integration incidents based on the information provided.

        Classify each incident into one of these categories:
        - Critical
        - High
        - Medium
        - Low

        Consider the potential service impact, business criticality,
        availability and scope of the reported incident.

        Do not invent impact information that has not been provided.
        If insufficient information is available, explicitly state the assumptions
        and additional information required."""),
        ("human","""Assess the severity of the following integration incident:

        Incident ID: {incident_id}
        Incident Details: {incident_details}

        Provide:
        1. Assigned severity
        2. Reason for classification
        3. Potential business impact
        4. Additional information required to confirm severity""")
    ])
    
    #define model
    model=chat_model.get_chat_model()

    #define incident analysis chain
    analysis_chain = analysis_prompt | model

    #define incident severity check chain
    severity_chain = severity_prompt | model

    # define runnable parralel
    parallel_chain=RunnableParallel(
        {
            "analysis_output":analysis_chain,
            "severity_output": severity_chain
        }
    )

    #define prompt chain
    consolidated_chain = parallel_chain | RunnableLambda(extract_outputs) | consolidate_prompt | model

    response=consolidated_chain.invoke(
        {
        "incident_id" : "1234",
        "incident_details" : "Payment API returning HTTP 502 errors due to repeated upstream timeouts."
        }
    )

    print("Consolidated response:",response.content)

def extract_outputs(ai_message):
    ai_message_dict={
        "analysis_output":ai_message["analysis_output"].content,
        "severity_output": ai_message["severity_output"].content
    }
    return ai_message_dict



if __name__=="__main__":
    main()