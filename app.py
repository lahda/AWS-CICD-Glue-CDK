from aws_cdk import App
from infra.glue_stack import GlueStack
from infra.pipeline_cicd import PipelineStack

app = App()

# Stack Glue
GlueStack(app, "GlueDemoStack")

# Stack Pipeline - AVEC LES PARAMÈTRES CORRECTS
PipelineStack(
    app, "GluePipelineStack",
    github_owner="lahda",  # ex: "john-doe"
    github_repo="AWS-CICD-Glue-CDK",       # ex: "mon-projet-glue"
    github_branch="main"                   # ex: "main" ou "dev"
)

app.synth()