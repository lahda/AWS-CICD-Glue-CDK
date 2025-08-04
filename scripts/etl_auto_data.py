import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from pyspark.sql import functions as F

# Initialisation
args = getResolvedOptions(sys.argv, ["JOB_NAME", "OUTPUT_BUCKET"])
sc = SparkContext()
glue_context = GlueContext(sc)
logger = glue_context.get_logger()

# Génération de données (exemple : ventes e-commerce)
data = [
    (1, "2023-01-01", "T-shirt", 29.99, "Paris"),
    (2, "2023-01-02", "Chaussures", 89.99, "Lyon"),
    (3, "2023-01-03", "Casquette", 19.99, "Marseille")
]
columns = ["order_id", "order_date", "product", "price", "city"]

# Transformation
df = glue_context.createDataFrame(data, columns)
df = df.withColumn("category",
    F.when(F.isin("product", ["T-shirt", "Casquette"]), "Fashion")
     .otherwise("Footwear")
)

# Écriture des résultats
output_path = f"s3://{args['OUTPUT_BUCKET']}/output/"
df.write.mode("overwrite").parquet(output_path)

logger.info(f"Données générées et sauvegardées dans {output_path}")