# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC %md
# MAGIC # Databricks Coding Challenge - Spark Optimization
# MAGIC
# MAGIC **Dataset:** 
# MAGIC
# MAGIC We have 2 datasets:
# MAGIC * **Dataset 1** is for us states and counties along with total covid cases reported in the area
# MAGIC * **Dataset 2** contains state codes for different states.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Optimize Me
# MAGIC
# MAGIC **Optimize the query below:**
# MAGIC * The final **DataFrame** should be assigned to **resultDF**
# MAGIC * The final dataset, on disk, should be partitioned by **state_shortcut** and written to **destination** in a **efficient format**.
# MAGIC * The use of temporary files / datasets is prohibited for this exercise
# MAGIC * Caching can be used during development, but not in the final solution
# MAGIC * Final dataframe's count should be : **3235**
# MAGIC * Total number of Spark Jobs while reading CSV should be equal to 1
# MAGIC * Make it execute as fast as possible.<br/>
# MAGIC
# MAGIC ##### **Note:** The below code is functional but takes >20 mins to run. Identify the parts which are degrading the performance and provide a solution for the same
# MAGIC
# MAGIC **Hint:** There are atleast 6 optimisations that can be done in the code (Spark Physical plan can be leveraged to find out optimisations). 

# COMMAND ----------

# MAGIC %md
# MAGIC ### Question (100 points):  4 required

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import *
import time

finalPath = "/tmp/output"

@udf
def get_state_codes(state):
  return state[0:3].strip().replace(" ","")

counties = (spark.read.csv("/databricks-datasets/COVID/covid-19-data/us-counties.csv",header=True))

states_df = counties.select('state','county').withColumn("state_shortcut",get_state_codes(F.col('state'))).drop('state')

states_df = states_df.withColumn("id", F.concat('state_shortcut','county'))

result = counties.join(states_df, on=["county"], how="left").dropDuplicates(['id'])

resultDF = result

resultDF.explain()

(resultDF.repartition(10000).write.mode("overwrite").json(finalPath))

# COMMAND ----------

# MAGIC %md
# MAGIC ##Solution below

# COMMAND ----------

# MAGIC %md
# MAGIC **Solution:**

# COMMAND ----------

# Optimisations that can be performed:
from pyspark.sql import functions as F
from pyspark.sql.types import *
import time

finalPath = "/tmp/output"

# 1 Remove UDF instead use built in functions
def get_state_codes(col):
    return F.expr("substring(trim(regexp_replace({}, ' ', '')), 1, 3)".format(col))

# 2. Provide schema while reading in CSV, Understanding from candidate is enough but don’t expect the candidate to actually do this in the time constraints.
counties_schema = StructType([
    StructField("date", DateType(), True),
    StructField("county", StringType(), True),
    StructField("state", StringType(), True),
    StructField("fips", StringType(), True),
    StructField("cases", IntegerType(), True),
    StructField("deaths", IntegerType(), True)
])
counties = (spark.read.format('csv').schema(counties_schema).option('header',True).load("/databricks-datasets/COVID/covid-19-data/us-counties.csv"))

states_df = counties.select('state','county').withColumn("state_shortcut",get_state_codes('state')).withColumn("id", F.concat('state_shortcut','county')).drop('state').dropDuplicates(['id'])

# 3. Add dropDuplicates from state column in states_df
result = counties.join(states_df, on=["county"], how="left").dropDuplicates(['id'])

# 4. Do a repartition with defaultParaellism for max parallelism or avoid repartition (just understanding from candidate about logical partitions should be enough)
try:
    resultDF = result.repartition(spark.sparkContext.defaultParallelism) #NOTE In serverless spark.sparkContext.defaultParallelism does not work, So we can skip this step 
except:
    resultDF = result

# 5. partition by state_shorcut
# 6. Write to Delta table/delta format/Parquet format
(resultDF.write.mode("overwrite")
  .partitionBy("state_shortcut")
  .parquet(finalPath))