from langchain_core.prompts import ChatPromptTemplate
from langchain_core.prompts import MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from agent_fundamentals.models import chat_model

def main():

    # Create a sample conv history for this excersise purpose
    conversation_history = [
        HumanMessage(
            content="Investigate Payment API HTTP 502 errors."
        ),

        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "get_gateway_logs",
                    "args": {"api_name": "Payment API"},
                    "id": "call_001",
                    "type": "tool_call",
                }
            ],
        ),

        ToolMessage(
            content="Repeated upstream timeout errors found.",
            tool_call_id="call_001",
        ),

        AIMessage(
            content="Gateway logs indicate repeated upstream timeouts. "
                    "The backend may be experiencing latency."
        ),
    ]

#Define prompt templaate with messagesPlaceholder
    prompt=ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are an experienced integration operations investigator.

                Answer the User question regarding the incident.

                Distinguish confirmed observations from hypotheses.
                Do not assume a cause without sufficient evidence.
                """,
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            (
                "human",
                """
                Current User query : {current_question}
                """,
            )
        ]
    )

#invoke prompt with dynamic conv_history and current input
    messages=prompt.invoke({
        "chat_history":conversation_history,
        "current_question":"what is the next action to be taken for resolution"
    })

#get model object
    model=chat_model.get_chat_model()

#invoke model with prompt
    response=model.invoke(messages)

    print(response.content)

if __name__ == "__main__":
    main()


