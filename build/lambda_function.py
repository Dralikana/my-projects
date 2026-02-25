import json
from openai import OpenAI
import os
import aws_tools

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL")  # optional if using Groq
)

def run_agent(user_input):

    prompt = f"""
    You are an AWS DevOps agent.
    Convert user request into JSON:
    {{
      "action": "",
      "name": "",
      "instance_type": "",
      "region": ""
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",  # if using Groq
        messages=[{"role": "user", "content": user_input}]
    )

    decision = json.loads(response.choices[0].message.content)

    if decision["action"] == "create_instance":
        return aws_tools.create_instance(
            decision["name"],
            decision["instance_type"],
            decision["region"]
        )

    elif decision["action"] == "stop_instance":
        return aws_tools.stop_instance(decision["name"])

    elif decision["action"] == "terminate_instance":
        return aws_tools.terminate_instance(decision["name"])


def lambda_handler(event, context):

    body = json.loads(event["body"])
    user_input = body["query"]

    result = run_agent(user_input)

    return {
        "statusCode": 200,
        "body": json.dumps({"response": result})
    }
