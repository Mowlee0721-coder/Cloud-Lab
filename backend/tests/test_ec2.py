import unittest
from unittest.mock import patch, MagicMock

from backend.services.ec2 import EC2Service


class TestEC2Service(unittest.TestCase):

    @patch("backend.services.ec2.boto3.client")
    def test_describe_instances(self, mock_client):

        mock_ec2 = MagicMock()
        mock_client.return_value = mock_ec2

        mock_paginator = MagicMock()
        mock_ec2.get_paginator.return_value = mock_paginator

        mock_paginator.paginate.return_value = [
            {
                "Reservations": [
                    {
                        "Instances": [
                            {
                                "InstanceId": "i-0123456789abcdef0",
                                "InstanceType": "t3.micro",
                                "State": {
                                    "Name": "running"
                                },
                                "PrivateIpAddress": "10.20.2.10"
                            }
                        ]
                    }
                ]
            }
        ]

        service = EC2Service()
        instances = service.describe_instances()

        self.assertEqual(len(instances), 1)
        self.assertEqual(
            instances[0]["instance_id"],
            "i-0123456789abcdef0"
        )
        self.assertEqual(instances[0]["state"], "running")
        self.assertEqual(
            instances[0]["private_ip"],
            "10.20.2.10"
        )

        mock_client.assert_called_once_with(
            "ec2",
            region_name="ap-south-1"
        )

        mock_paginator.paginate.assert_called_once_with(
            Filters=[
                {
                    "Name": "tag:Project",
                    "Values": ["Cloud-Lab"]
                }
            ]
        )


if __name__ == "__main__":
    unittest.main()