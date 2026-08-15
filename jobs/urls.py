from django.urls import path

from .views import (
    home,
    matching_jobs,
    skill_network,
    dashboard_stats,
)


urlpatterns = [

    path(
        "",
        home,
        name="home"
    ),

    path(
        "api/matching-jobs/",
        matching_jobs,
        name="matching_jobs"
    ),

    path(
        "api/skill-network/",
        skill_network,
        name="skill_network"
    ),

    path(
        "api/dashboard-stats/",
        dashboard_stats,
        name="dashboard_stats"
    ),

]