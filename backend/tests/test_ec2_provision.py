import unittest
from unittest.mock import patch, MagicMock

from backend.services.ec2 import EC2Service


class TestEC2Provisioning(unittest.TestCase):

    @patch("backend.services.ec2.settings")
    @patch("backend.services.ec2.boto3.client")
    def test_launch_instance(self, mock_client, mock_settings):
        mock_settings.LAB_AMI_ID = "ami-test123"
        mock_settings.LAB_SUBNET_ID = "subnet-test123"
        mock_settings.LAB_SECURITY_GROUP_ID = "sg-test123"
        mock_settings.LAB_KEY_NAME = "test-key"
        mock_settings.LAB_INSTANCE_TYPE = "t3.micro"
        mock_settings.LAB_VOLUME_SIZE = 8
        mock_settings.LAB_VOLUME_TYPE = "gp3"
        mock_settings.PROJECT_NAME = "Cloud-Lab"

        mock_ec2 = MagicMock()
        mock_client.return_value = mock_ec2

        mock_ec2.run_instances.return_value = {
            "Instances": [{
                "InstanceId": "i-test123456789",
                "InstanceType": "t3.micro",
                "State": {"Name": "pending"}
            }]
        }

        service = EC2Service()
        result = service.launch_instance("test-session-001")

        self.assertEqual(result["instance_id"], "i-test123456789")
        self.assertEqual(result["state"], "pending")
        self.assertEqual(result["session_id"], "test-session-001")
        mock_ec2.run_instances.assert_called_once()

    @patch("backend.services.ec2.settings")
    def test_missing_configuration(self, mock_settings):
        mock_settings.LAB_AMI_ID = ""
        mock_settings.LAB_SUBNET_ID = ""
        mock_settings.LAB_SECURITY_GROUP_ID = ""
        mock_settings.LAB_KEY_NAME = ""

        service = EC2Service()

        with self.assertRaises(ValueError):
            service.launch_instance("test-session-002")


if __name__ == "__main__":
    unittest.main()
