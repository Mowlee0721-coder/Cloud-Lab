import unittest
from unittest.mock import patch, MagicMock

from botocore.exceptions import ClientError
from backend.services.ec2 import EC2Service
from backend.config import settings


class TestEC2Termination(unittest.TestCase):

    def setUp(self):
        self.service = EC2Service()
        self.instance_id = "i-0123456789abcdef0"
        self.client = MagicMock()

        self.client.describe_instances.return_value = {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": self.instance_id,
                            "Tags": [
                                {
                                    "Key": "Project",
                                    "Value": settings.PROJECT_NAME
                                },
                                {
                                    "Key": "Component",
                                    "Value": "Lab"
                                }
                            ]
                        }
                    ]
                }
            ]
        }

    def test_terminate_valid_instance(self):

        self.client.terminate_instances.return_value = {
            "TerminatingInstances": [
                {
                    "InstanceId": self.instance_id,
                    "PreviousState": {"Name": "running"},
                    "CurrentState": {"Name": "shutting-down"}
                }
            ]
        }

        with patch.object(
            self.service,
            "get_client",
            return_value=self.client
        ):
            result = self.service.terminate_instance(
                self.instance_id
            )

        self.assertEqual(
            result["instance_id"],
            self.instance_id
        )

        self.assertEqual(
            result["current_state"],
            "shutting-down"
        )

        self.client.terminate_instances.assert_called_once_with(
            InstanceIds=[self.instance_id]
        )

    def test_reject_non_cloudlab_instance(self):

        instance = self.client.describe_instances.return_value[
            "Reservations"
        ][0]["Instances"][0]

        instance["Tags"][0]["Value"] = "Other-Project"

        with patch.object(
            self.service,
            "get_client",
            return_value=self.client
        ):
            with self.assertRaises(PermissionError):
                self.service.terminate_instance(
                    self.instance_id
                )

        self.client.terminate_instances.assert_not_called()

    def test_reject_application_server(self):

        instance = self.client.describe_instances.return_value[
            "Reservations"
        ][0]["Instances"][0]

        instance["Tags"][1]["Value"] = "Application"

        with patch.object(
            self.service,
            "get_client",
            return_value=self.client
        ):
            with self.assertRaises(PermissionError):
                self.service.terminate_instance(
                    self.instance_id
                )

        self.client.terminate_instances.assert_not_called()

    def test_invalid_instance_id(self):

        with patch.object(
            self.service,
            "get_client"
        ) as mock_client:

            with self.assertRaises(ValueError):
                self.service.terminate_instance("invalid-id")

            mock_client.assert_not_called()

    def test_instance_not_found(self):

        self.client.describe_instances.return_value = {
            "Reservations": []
        }

        with patch.object(
            self.service,
            "get_client",
            return_value=self.client
        ):
            with self.assertRaises(ValueError):
                self.service.terminate_instance(
                    self.instance_id
                )

        self.client.terminate_instances.assert_not_called()

    def test_aws_api_failure(self):

        self.client.terminate_instances.side_effect = ClientError(
            {
                "Error": {
                    "Code": "UnauthorizedOperation",
                    "Message": "Access denied"
                }
            },
            "TerminateInstances"
        )

        with patch.object(
            self.service,
            "get_client",
            return_value=self.client
        ):
            with self.assertRaises(RuntimeError):
                self.service.terminate_instance(
                    self.instance_id
                )


if __name__ == "__main__":
    unittest.main()
