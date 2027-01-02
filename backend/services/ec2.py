import re

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from backend.config import settings


AWS_REGION = "ap-south-1"


class EC2Service:

    def __init__(self):
        self.region = AWS_REGION

    def get_client(self):
        return boto3.client(
            "ec2",
            region_name=self.region
        )

    def describe_instances(self):
        try:
            client = self.get_client()

            paginator = client.get_paginator(
                "describe_instances"
            )

            instances = []

            for page in paginator.paginate(
                Filters=[
                    {
                        "Name": "tag:Project",
                        "Values": ["Cloud-Lab"]
                    }
                ]
            ):
                for reservation in page["Reservations"]:
                    for instance in reservation["Instances"]:
                        instances.append({
                            "instance_id": instance["InstanceId"],
                            "instance_type": instance["InstanceType"],
                            "state": instance["State"]["Name"],
                            "private_ip": instance.get(
                                "PrivateIpAddress"
                            ),
                            "public_ip": instance.get(
                                "PublicIpAddress"
                            )
                        })

            return instances

        except (BotoCoreError, ClientError) as error:
            raise RuntimeError(
                "Unable to retrieve Cloud-Lab EC2 instances"
            ) from error

    def launch_instance(self, session_id, user_data=""):

        required_settings = {
            "LAB_AMI_ID": settings.LAB_AMI_ID,
            "LAB_SUBNET_ID": settings.LAB_SUBNET_ID,
            "LAB_SECURITY_GROUP_ID": settings.LAB_SECURITY_GROUP_ID,
            "LAB_KEY_NAME": settings.LAB_KEY_NAME
        }

        missing = [
            name for name, value in required_settings.items()
            if not value
        ]

        if missing:
            raise ValueError(
                "Missing configuration: " + ", ".join(missing)
            )

        if not session_id or len(session_id) > 64:
            raise ValueError("Invalid session ID")

        try:
            client = self.get_client()

            tags = [
                {
                    "Key": "Name",
                    "Value": f"CloudLab-Lab-{session_id}"
                },
                {
                    "Key": "Project",
                    "Value": settings.PROJECT_NAME
                },
                {
                    "Key": "Component",
                    "Value": "Lab"
                },
                {
                    "Key": "SessionId",
                    "Value": session_id
                },
                {
                    "Key": "Environment",
                    "Value": "Development"
                }
            ]

            response = client.run_instances(
                ImageId=settings.LAB_AMI_ID,
                InstanceType=settings.LAB_INSTANCE_TYPE,
                MinCount=1,
                MaxCount=1,
                KeyName=settings.LAB_KEY_NAME,
                ClientToken=session_id,
                NetworkInterfaces=[
                    {
                        "DeviceIndex": 0,
                        "SubnetId": settings.LAB_SUBNET_ID,
                        "Groups": [
                            settings.LAB_SECURITY_GROUP_ID
                        ],
                        "AssociatePublicIpAddress": True,
                        "DeleteOnTermination": True
                    }
                ],
                BlockDeviceMappings=[
                    {
                        "DeviceName": "/dev/sda1",
                        "Ebs": {
                            "VolumeSize": settings.LAB_VOLUME_SIZE,
                            "VolumeType": settings.LAB_VOLUME_TYPE,
                            "DeleteOnTermination": True,
                            "Encrypted": True
                        }
                    }
                ],
                MetadataOptions={
                    "HttpTokens": "required",
                    "HttpEndpoint": "enabled"
                },
                InstanceInitiatedShutdownBehavior="terminate",
                TagSpecifications=[
                    {
                        "ResourceType": "instance",
                        "Tags": tags
                    },
                    {
                        "ResourceType": "volume",
                        "Tags": tags
                    }
                ],
                UserData=user_data
            )

            instance = response["Instances"][0]

            return {
                "instance_id": instance["InstanceId"],
                "instance_type": instance["InstanceType"],
                "state": instance["State"]["Name"],
                "session_id": session_id
            }

        except (BotoCoreError, ClientError) as error:
            raise RuntimeError(
                "Unable to launch Cloud-Lab EC2 instance"
            ) from error

    def terminate_instance(self, instance_id):

        if not isinstance(instance_id, str) or not re.fullmatch(
            r"i-(?:[0-9a-f]{8}|[0-9a-f]{17})",
            instance_id
        ):
            raise ValueError("Invalid EC2 instance ID")

        try:
            client = self.get_client()

            response = client.describe_instances(
                InstanceIds=[instance_id]
            )

            instances = [
                instance
                for reservation in response.get("Reservations", [])
                for instance in reservation.get("Instances", [])
            ]

            if not instances:
                raise ValueError("EC2 instance not found")

            instance = instances[0]

            if instance.get("InstanceId") != instance_id:
                raise ValueError("EC2 instance ID mismatch")

            tags = {
                tag["Key"]: tag["Value"]
                for tag in instance.get("Tags", [])
            }

            if (
                tags.get("Project") != settings.PROJECT_NAME
                or tags.get("Component") != "Lab"
            ):
                raise PermissionError(
                    "Termination denied: Not a Cloud-Lab lab instance"
                )

            result = client.terminate_instances(
                InstanceIds=[instance_id]
            )

            terminated_instance = result["TerminatingInstances"][0]

            return {
                "instance_id": instance_id,
                "previous_state": terminated_instance[
                    "PreviousState"
                ]["Name"],
                "current_state": terminated_instance[
                    "CurrentState"
                ]["Name"]
            }

        except (BotoCoreError, ClientError) as error:
            raise RuntimeError(
                "Unable to terminate Cloud-Lab EC2 instance"
            ) from error
