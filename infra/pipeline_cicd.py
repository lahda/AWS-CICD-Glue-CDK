from aws_cdk import (
    Stack,
    aws_codepipeline as cp,
    aws_codepipeline_actions as cpa,
    SecretValue,
    aws_iam as iam
)
from constructs import Construct

class PipelineStack(Stack):
    def __init__(
        self,
        scope: Construct,
        id: str,
        github_owner: str,
        github_repo: str,
        github_branch: str,
        **kwargs
    ):
        super().__init__(scope, id, **kwargs)

        # 1. Configuration du secret GitHub
        github_token = SecretValue.secrets_manager(
            "github-token-glue",
            json_field="secret-string"
        )

        # 2. Action source avec authentification
        source_output = cp.Artifact("SourceArtifact")
        source_action = cpa.GitHubSourceAction(
            action_name="GitHub_Source",
            owner=github_owner,
            repo=github_repo,
            branch=github_branch,
            oauth_token=github_token,
            output=source_output,
            trigger=cpa.GitHubTrigger.POLL  # Mode polling plus fiable
        )

        # 3. Création du pipeline
        pipeline = cp.Pipeline(
            self, "GluePipeline",
            pipeline_name="GlueETLPipeline",
            stages=[
                cp.StageProps(
                    stage_name="Source",
                    actions=[source_action]
                ),
                cp.StageProps(
                    stage_name="Deploy",
                    actions=[
                        cpa.CloudFormationCreateUpdateStackAction(
                            action_name="Deploy_Stack",
                            template_path=source_output.at_path("infra/template.json"),
                            stack_name="GlueDemoStack",
                            admin_permissions=True,
                            run_order=1
                        )
                    ]
                )
            ]
        )

        # 4. Permissions supplémentaires
        pipeline.role.add_to_policy(
            iam.PolicyStatement(
                actions=["secretsmanager:GetSecretValue"],
                resources=[
                    f"arn:aws:secretsmanager:{self.region}:{self.account}:secret:github-token-glue*"
                ]
            )
        )