from celery.schedules import crontab

CELERYBEAT_SCHEDULE = {
    "retrain-matching-models": {
        "task": "apps.matching.tasks.retrain_org_models",
        "schedule": crontab(hour=2, minute=0, day_of_week=0),
    },
    "detect-anomalies": {
        "task": "apps.intelligence.tasks.detect_anomalies_all_orgs",
        "schedule": crontab(hour=6, minute=0),
    },
}
