import boto3
from botocore.exceptions import BotoCoreError, ClientError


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