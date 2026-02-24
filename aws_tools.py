import boto3
import json
from datetime import datetime

MEMORY_FILE = "memory.json"

def load_memory():
    with open(MEMORY_FILE) as f:
        return json.load(f)

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

def create_instance(name, instance_type, region):

    ec2 = boto3.client("ec2", region_name=region)

    response = ec2.run_instances(
        ImageId="ami-0e35ddab05955cf57",
        InstanceType=instance_type,
        MinCount=1,
        MaxCount=1
    )

    instance_id = response["Instances"][0]["InstanceId"]

    memory = load_memory()
    memory[name] = {
        "instance_id": instance_id,
        "region": region,
        "created": str(datetime.now())
    }

    save_memory(memory)

    return f"{name} created with ID {instance_id}"


def stop_instance(name):

    memory = load_memory()
    instance_id = memory[name]["instance_id"]
    region = memory[name]["region"]

    ec2 = boto3.client("ec2", region_name=region)
    ec2.stop_instances(InstanceIds=[instance_id])

    return f"{name} stopped"

def terminate_instance(name):

    memory = load_memory()
    instance_id = memory[name]["instance_id"]
    region = memory[name]["region"]

    ec2 = boto3.client("ec2", region_name=region)
    ec2.terminate_instances(InstanceIds=[instance_id])

    del memory[name]
    save_memory(memory)

    return f"{name} terminated"
