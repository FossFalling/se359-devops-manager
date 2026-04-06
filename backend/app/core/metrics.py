from prometheus_client import Gauge
from sqlmodel import Session, select, func
from app.core.db import engine
from app.models import Incident, Bug, IncidentStatus, BugStatus, DeploymentInfo

# Custom Prometheus Gauges
open_incidents_gauge = Gauge(
    "se359_open_incidents_count",
    "Current number of open/active incidents"
)

open_bugs_gauge = Gauge(
    "se359_open_bugs_count",
    "Current number of open/active bugs"
)

mttr_gauge = Gauge(
    "se359_mttr_seconds",
    "Mean Time to Recovery in seconds for resolved incidents"
)

total_deployments_gauge = Gauge(
    "se359_deployments_count",
    "Total number of deployments"
)

def update_metrics() -> None:
    """Query the database to update the custom Prometheus Gauges."""
    try:
        with Session(engine) as session:
            # 1. Open Incidents Count
            open_incidents = session.exec(
                select(func.count()).select_from(Incident).where(Incident.status != IncidentStatus.resolved)
            ).one()
            open_incidents_gauge.set(open_incidents)

            # 2. Open Bugs Count (not fixed and not closed)
            open_bugs = session.exec(
                select(func.count()).select_from(Bug).where(
                    Bug.status != BugStatus.fixed
                ).where(
                    Bug.status != BugStatus.closed
                )
            ).one()
            open_bugs_gauge.set(open_bugs)

            # 3. Mean Time To Recovery (MTTR)
            resolved_incidents = session.exec(
                select(Incident).where(Incident.status == IncidentStatus.resolved)
            ).all()
            
            total_seconds = 0.0
            count = 0
            for inc in resolved_incidents:
                if inc.resolved_at and inc.opened_at:
                    delta = inc.resolved_at - inc.opened_at
                    total_seconds += delta.total_seconds()
                    count += 1
            
            if count > 0:
                mttr_gauge.set(total_seconds / count)
            else:
                mttr_gauge.set(0.0)

            # 4. Total Deployments Count
            deployments_count = session.exec(
                select(func.count()).select_from(DeploymentInfo)
            ).one()
            total_deployments_gauge.set(deployments_count)
            
    except Exception:
        # Prevent app startup failure if DB tables are not created yet
        pass
