from aws_cdk import (
    Stack,
    aws_s3 as s3,
    aws_iam as iam,
    CfnOutput,
    RemovalPolicy
)
from aws_cdk.aws_glue_alpha import (
    Job,
    JobExecutable,
    PythonVersion
)
from constructs import Construct

class GlueStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # Bucket S3 (auto-suppression avec les données)
        self.output_bucket = s3.Bucket(
            self, "GlueOutputBucket",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )

        # Rôle IAM pour Glue (permissions minimales)
        self.glue_role = iam.Role(
            self, "GlueRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSGlueServiceRole")
            ]
        )
        self.output_bucket.grant_read_write(self.glue_role)

        # Job Glue avec paramètre OUTPUT_BUCKET
        self.glue_job = Job(
            self, "AutoDataJob",
            executable=JobExecutable.python_shell(
                python_version=PythonVersion.THREE,
                script=JobExecutable.python_script_from_asset("scripts/etl_auto_data.py")
            ),
            role=self.glue_role,
            default_arguments={
                "--OUTPUT_BUCKET": self.output_bucket.bucket_name,
                "--enable-metrics": "true"
            }
        )

        # Output utile pour le débogage
        CfnOutput(
            self, "OutputPath",
            value=f"s3://{self.output_bucket.bucket_name}/output/"
        )