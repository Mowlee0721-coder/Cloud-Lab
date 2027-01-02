import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


class Settings:

    AWS_REGION = os.getenv(
        "AWS_REGION", "ap-south-1"
    )

    LAB_AMI_ID = os.getenv("LAB_AMI_ID", "")

    LAB_INSTANCE_TYPE = os.getenv(
        "LAB_INSTANCE_TYPE", "t3.micro"
    )

    LAB_SUBNET_ID = os.getenv("LAB_SUBNET_ID", "")

    LAB_SECURITY_GROUP_ID = os.getenv(
        "LAB_SECURITY_GROUP_ID", ""
    )

    LAB_KEY_NAME = os.getenv("LAB_KEY_NAME", "")

    LAB_VOLUME_SIZE = int(
        os.getenv("LAB_VOLUME_SIZE", "8")
    )

    LAB_VOLUME_TYPE = os.getenv(
        "LAB_VOLUME_TYPE", "gp3"
    )

    LAB_DURATION_MINUTES = int(
        os.getenv("LAB_DURATION_MINUTES", "30")
    )

    LAB_MAX_DURATION_MINUTES = int(
        os.getenv("LAB_MAX_DURATION_MINUTES", "60")
    )

    PROJECT_NAME = os.getenv(
        "PROJECT_NAME", "Cloud-Lab"
    )


settings = Settings()