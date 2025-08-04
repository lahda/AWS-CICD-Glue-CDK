from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_iam as iam,
    RemovalPolicy,
    CfnOutput
)
from aws_cdk.aws_glue_alpha import (
    Job,
    Code,
    GlueVersion,
    PythonVersion,
    JobExecutable 
)
from constructs import Construct

class GlueStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # 1. Bucket S3
        self.bucket = s3.Bucket(
            self, "GlueBucket",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # 2. Rôle IAM
        self.role = iam.Role(
            self, "GlueRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSGlueServiceRole")
            ]
        )
        self.bucket.grant_read_write(self.role)

        # 3. Job Glue (nouvelle syntaxe)
        Job(
            self, "ETLJob",
            executable=JobExecutable.python_etl(
                glue_version=GlueVersion.V4_0,
                python_version=PythonVersion.THREE,
                script=Code.from_asset("scripts/etl_auto_data.py")
            ),
            role=self.role,
            job_name="etl_auto_data"  # Nom explicite requis
        )

        CfnOutput(self, "BucketName", value=self.bucket.bucket_name)