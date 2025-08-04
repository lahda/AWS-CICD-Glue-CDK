#!/usr/bin/env python3
from aws_cdk import App
from infra.glue_stack import GlueStack
from infra.pipeline_stack import PipelineStack

# Initialise l'application CDK
app = App()

# Déploie les ressources Glue + S3
glue_stack = GlueStack(app, "GlueAutoDataStack")

# Déploie le pipeline CI/CD connecté à GitHub
PipelineStack(
    app, "GluePipelineStack",
    repo_owner="lahda",
    repo_name="votre-repo-github",
    branch="main"
)

# Génère le template CloudFormation
app.synth()