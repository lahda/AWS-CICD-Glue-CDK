from aws_cdk import (
    Stack,
    aws_codepipeline as cp,
    aws_codepipeline_actions as cpa,
    SecretValue
)
from constructs import Construct

class PipelineStack(Stack):
    def __init__(
        self, 
        scope: Construct, 
        id: str,
        repo_owner: str,
        repo_name: str,
        branch: str,
        **kwargs
    ):
        super().__init__(scope, id, **kwargs)

        # Configuration GitHub
        source_output = cp.Artifact("SourceArtifact")
        source_action = cpa.GitHubSourceAction(
            action_name="GitHub_Source",
            owner=repo_owner,
            repo=repo_name,
            branch=branch,
            oauth_token=SecretValue.secrets_manager("github-token"),
            output=source_output,
            trigger=cpa.GitHubTrigger.WEBHOOK
        )

        # Création du pipeline
        pipeline = cp.Pipeline(
            self, "GlueCICDPipeline",
            stages=[
                cp.StageProps(
                    stage_name="Source",
                    actions=[source_action]
                ),
                cp.StageProps(
                    stage_name="Deploy",
                    actions=[
                        cpa.CloudFormationCreateUpdateStackAction(
                            action_name="Deploy_Glue_Stack",
                            template_path=source_output.at_path("infra/template.json"),
                            stack_name="GlueAutoDataStack",
                            admin_permissions=True
                        )
                    ]
                )
            ]
        )