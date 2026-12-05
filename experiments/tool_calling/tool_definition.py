from langchain.tools import tool

@tool
def get_backend_health(backend_name:str)->dict:

    """This API gets the health details of backend api.
    This tool returns the backend name, status and response time in milliseconds"""

    return {
        "backend_name":backend_name,
        "status":"active",
        "response_time":3800
    }

def main():

    # testing direct tool calling from python. no LLM involvement.
    result=get_backend_health.invoke({"backend_name": "Payment API"})
    print("Tool response:", result)
    print(get_backend_health.name)
    print(get_backend_health.description)
    print(get_backend_health.args_schema.model_json_schema())

    # testing a tool call for different backend api
    result_2=get_backend_health.invoke({"backend_name": "Order API"})
    print("Tool calling of order api:",result_2)

if __name__ == "__main__":
    main()




