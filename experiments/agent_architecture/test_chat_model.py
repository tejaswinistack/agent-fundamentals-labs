from agent_fundamentals.models import chat_model

def main():

    try:
        model = chat_model.get_chat_model()
        response = model.invoke(
            input = "Explain why an API Gateway returning HTTP 502 does not necessarily mean the gateway itself is faulty."
        )
        print("\nResponse:",response.content)
        print("\nResponse type:",response.type)
        print("\nResponse metadata:",response.usage_metadata)
        print("Response python type:",type(response))
        print("\nResponse to python dict:",response.model_dump())
    except Exception as e:
        print("Error details:",e)

if __name__ == "__main__":
    main()