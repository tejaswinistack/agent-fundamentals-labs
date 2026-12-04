
from langchain_core.prompts import ChatPromptTemplate

from agent_fundamentals.models.chat_model import get_chat_model


def main():
    # Define the reusable prompt template
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are an experienced integration operations investigator.

                Analyse the incident details.
                Identify plausible causes and recommend investigation steps.

                Distinguish confirmed observations from hypotheses.
                Do not assume a cause without sufficient evidence.
                """,
            ),
            (
                "human",
                """
                Investigate the following incident:

                API: {api_name}
                HTTP Status: {http_status}
                Error Details: {error_details}
                """,
            ),
        ]
    )

    # Supply dynamic values
    prompt_value = prompt.invoke(
        {
            "api_name": "Payment API",
            "http_status": 502,
            "error_details": "Repeated upstream timeout errors.",
        }
    )

    # Inspect formatted messages
    print("\nFormatted messages:")

    for message in prompt_value.to_messages():
        print(f"\n{type(message).__name__}:")
        print(message.content)

    # Invoke the model
    model = get_chat_model()
    response = model.invoke(prompt_value)

    print("\nIncident Analysis:")
    print(response.content)


if __name__ == "__main__":
    main()
