from pathlib import Path

import yaml
from databricks.bundles.core import Bundle, Resources
from databricks.bundles.jobs import Job


def get_cluster_config(target: str) -> dict:
    """Return cluster config sized for the target environment."""
    worker_counts = {"dev": 1, "stage": 2, "prod": 5}
    return {
        "spark_version": "15.4.x-scala2.12",
        "node_type_id": "Standard_D4s_v3",
        "num_workers": worker_counts.get(target, 1),
    }


def build_job(config: dict, bundle: Bundle) -> Job:
    """Build a Job from a parsed YAML config dict."""
    cluster_config = get_cluster_config(bundle.target)

    # Condition task: check if today is Monday
    tasks = [
        {
            "task_key": "check_is_monday",
            "condition_task": {
                "op": "EQUAL_TO",
                "left": "{{job.trigger.time.iso_weekday}}",
                "right": "1",
            },
        }
    ]

    # All pipeline tasks depend on the condition's true outcome
    for entry in config["tasks"]:
        task = {
            "task_key": entry["name"],
            "depends_on": [{"task_key": "check_is_monday", "outcome": "true"}],
            "notebook_task": {
                "notebook_path": entry["notebook"],
                "base_parameters": {
                    "task_name": entry["name"],
                    "environment": bundle.target,
                },
            },
            "new_cluster": cluster_config,
        }
        tasks.append(task)

    return Job.from_dict({"name": config.get("job_name", "unnamed_job"), "tasks": tasks})


def load_resources(bundle: Bundle) -> Resources:
    """Discover all YAML files in config/ and generate a job for each one."""
    config_dir = Path(__file__).parent.parent / "config"
    resources = Resources()

    for config_file in sorted(config_dir.glob("*.yaml")):
        with open(config_file) as f:
            config = yaml.safe_load(f)

        # Use job_name from YAML if set, otherwise derive from filename
        job_name = config.get("job_name", config_file.stem)
        config["job_name"] = job_name

        job = build_job(config, bundle)
        resources.add_job(job_name, job)

    return resources
