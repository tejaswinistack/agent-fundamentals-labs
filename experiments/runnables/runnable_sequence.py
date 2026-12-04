from langchain_core.prompts import ChatPromptTemplate
from agent_fundamentals.models import chat_model

def main():

    # define prompt template

    prompt=ChatPromptTemplate.from_messages(
        [
            ("system","""You are an enterprise Integration Operations Analyst.
              Analyse integration incidents using the information provided.

                Your responsibilities:
                1. Identify the likely causes of the reported incident.
                2. Distinguish confirmed observations from possible causes.
                3. Identify missing information required for further investigation.
                4. Recommend appropriate diagnostic and resolution steps.

                Do not assume a root cause without sufficient evidence.
                Do not claim that any investigation or remediation action has been executed."""),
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

    #define model
    model=chat_model.get_chat_model()

    # create prompt and model in sequencial chain using runnable composition |
    chain=prompt | model

    # invoke sequential runnable chain
    response=chain.invoke({
        "incident_id":"1234",
        "incident_details":"Update order failed with error invalid order id"
    })

    print("Response:",response.content)

if __name__=="__main__":
    main()
