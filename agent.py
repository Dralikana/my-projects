from groq import Groq
from dotenv import load_dotenv
import os
import aws_tools

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

tools = {
    "create_instance": aws_tools.create_instance,
    "stop_instance": aws_tools.stop_instance,
    "terminate_instance": aws_tools.terminate_instance
}

def run_agent(user_input):

    prompt = f"""
You are a DevOps AWS Agent.

Convert user request into JSON:

Actions:
- create_instance
- stop_instance
- terminate_instance

Format:
{{
 "action": "",
 "name": "",
 "instance_type": "",
 "region": ""
}}

User Request:
{user_input}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}], temperature=0
    )

    decision = eval(response.choices[0].message.content)

    if decision["action"] == "terminate_instance":
        confirm = input("Are you sure? yes/no: ")
        if confirm != "yes":
            return "Cancelled"

    if decision["action"] == "create_instance":
        return tools["create_instance"](
            decision["name"],
            decision["instance_type"],
            decision["region"]
        )

    elif decision["action"] == "stop_instance":
        return tools["stop_instance"](
            decision["name"]
        )

    elif decision["action"] == "terminate_instance":
        return tools["terminate_instance"](
            decision["name"]
        )

while True:
    user_input = input("AWS-Agent > ")
    print(run_agent(user_input))
