# Databricks notebook source

# COMMAND ----------

# MAGIC %md
# MAGIC # Sample Pipeline Task
# MAGIC This notebook is parameterized via `task_name` and `environment`.
# MAGIC In a real pipeline, each task would be its own notebook.

# COMMAND ----------

dbutils.widgets.text("task_name", "unknown_task")
dbutils.widgets.text("environment", "dev")

task_name = dbutils.widgets.get("task_name")
environment = dbutils.widgets.get("environment")

# COMMAND ----------

print("=" * 60)
print(f"  Task:        {task_name}")
print(f"  Environment: {environment}")
print("=" * 60)

# COMMAND ----------

# Simulate task-specific logic
if task_name == "ingest_raw_data":
    print("Reading from source systems into bronze layer...")
elif task_name == "transform_silver":
    print("Applying cleaning and transformations to silver layer...")
elif task_name == "aggregate_gold":
    print("Building gold-layer aggregates and business metrics...")
elif task_name == "update_dashboard":
    print("Refreshing dashboard data sources...")
elif task_name == "send_notifications":
    print("Sending pipeline completion notifications...")
else:
    print(f"Running generic logic for task: {task_name}")

print(f"Task '{task_name}' completed successfully in {environment}.")

# COMMAND ----------

dbutils.notebook.exit(f"{task_name} completed in {environment}")
