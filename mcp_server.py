from mcp.server.fastmcp import FastMCP

from pms import (
    get_projects,
    get_projects_count,
    get_active_projects_count,
    get_project_details,
    get_project_tasks,
    get_work_packages,
    get_work_packages_count,
    get_milestones,
    get_overdue_milestones,
    get_users,
    get_users_count,
    get_time_entries,
    get_employee_time_entries,
    get_employee_project_summary,
    get_project_summary,
    get_project_time_summary,
    get_client_users
)


# =====================================================
# MCP SERVER
# =====================================================

mcp = FastMCP(
    "PMS",
    host="0.0.0.0"
)


# =====================================================
# PROJECT TOOLS
# =====================================================

@mcp.tool()
def active_projects_count():

    """
    Returns the total number of active projects.

    Use when users ask:
    - How many active projects do we have?
    - Count active projects.
    """

    return get_active_projects_count()


@mcp.tool()
def projects_count():

    """
    Returns the total number of projects in PMS.
    """

    return get_projects_count()


@mcp.tool()
def get_projects_list():

    """
    Returns the list of company projects.
    """

    projects = get_projects()

    return {

        "total_projects": len(projects),

        "projects": [

            {
                "id": project.get("id"),

                "name": project.get("name"),

                "active": project.get("active"),

                "status": project.get("status")
            }

            for project in projects

        ]

    }


@mcp.tool()
def get_project_information(project_id: int):

    """
    Returns information about a specific project.

    Requires project ID.
    """

    return get_project_summary(project_id)


@mcp.tool()
def get_client_users_list():
    """
    Get all client users from PMS
    """
    return get_client_users()


@mcp.tool()
def get_project_tasks_list(project_id: int):

    """
    Returns tasks and work packages for a project.
    """

    tasks = get_project_tasks(project_id)

    return {

        "project_id": project_id,

        "total_tasks": len(tasks),

        "tasks": [

            {
                "id": task.get("id"),

                "subject": task.get("subject"),

                "status": task.get("_links", {})
                                .get("status", {})
                                .get("title"),

                "due_date": task.get("dueDate"),

                "assignee": task.get("_links", {})
                                 .get("assignee", {})
                                 .get("title")
            }

            for task in tasks

        ]

    }


# =====================================================
# WORK PACKAGE TOOLS
# =====================================================

@mcp.tool()
def work_packages_count():

    """
    Returns the total number of work packages.
    """

    return get_work_packages_count()


@mcp.tool()
def get_all_work_packages():

    """
    Returns work packages from PMS.
    """

    packages = get_work_packages()

    return {

        "total_work_packages": len(packages),

        "work_packages": [

            {
                "id": package.get("id"),

                "subject": package.get("subject"),

                "due_date": package.get("dueDate"),

                "status": package.get("_links", {})
                                .get("status", {})
                                .get("title"),

                "project": package.get("_links", {})
                                  .get("project", {})
                                  .get("title"),

                "assignee": package.get("_links", {})
                                   .get("assignee", {})
                                   .get("title")

            }

            for package in packages

        ]

    }


# =====================================================
# MILESTONE TOOLS
# =====================================================

@mcp.tool()
def get_milestones_list():

    """
    Returns milestone records.
    """

    milestones = get_milestones()

    return {

        "total_milestones": len(milestones),

        "milestones": [

            {
                "id": milestone.get("id"),

                "subject": milestone.get("subject"),

                "due_date": milestone.get("dueDate"),

                "project": milestone.get("_links", {})
                                    .get("project", {})
                                    .get("title"),

                "status": milestone.get("_links", {})
                                    .get("status", {})
                                    .get("title")

            }

            for milestone in milestones

        ]

    }


@mcp.tool()
def overdue_milestones():

    """
    Returns overdue milestones.

    Use when users ask:
    - Which milestones are overdue?
    - Show overdue milestones.
    """

    return get_overdue_milestones()


# =====================================================
# USER TOOLS
# =====================================================

@mcp.tool()
def get_users_list():

    """
    Returns company PMS users.
    """

    users = get_users()

    return {

        "total_users": len(users),

        "users": [

            {
                "id": user.get("id"),

                "name": user.get("name"),

                "email": user.get("email")

            }

            for user in users

        ]

    }


@mcp.tool()
def users_count():

    """
    Returns the total number of registered PMS users.
    """

    return get_users_count()


# =====================================================
# TIME ENTRY TOOLS
# =====================================================

@mcp.tool()
def get_time_entries_list():

    """
    Returns PMS time entries with selected fields.
    """

    entries = get_time_entries()

    return {

        "total_entries": len(entries),

        "time_entries": [

            {
                "id": entry.get("id"),

                "hours": entry.get("hours"),

                "spent_on": entry.get("spentOn"),

                "project": entry.get("_links", {})
                             .get("project", {})
                             .get("title"),

                "user": entry.get("_links", {})
                           .get("user", {})
                           .get("title")

            }

            for entry in entries

        ]

    }


# =====================================================
# EMPLOYEE TIME SUMMARY
# =====================================================

@mcp.tool()
def get_employee_time_summary(
    user_id: int,
    start_date: str = None,
    end_date: str = None
):

    """
    Returns an employee's recorded working hours.

    Parameters:
    - user_id: PMS employee ID
    - start_date: YYYY-MM-DD
    - end_date: YYYY-MM-DD

    Example:
    user_id = 214
    start_date = 2026-10-01
    end_date = 2026-10-31
    """

    return get_employee_time_entries(
        user_id,
        start_date,
        end_date
    )


# =====================================================
# EMPLOYEE PROJECT-WISE HOURS
# =====================================================

@mcp.tool()
def get_employee_project_time_summary(
    user_id: int,
    start_date: str = None,
    end_date: str = None
):

    """
    Returns employee project-wise working hours.

    Example:
    Show Bhavesh's project-wise hours for October.
    """

    return get_employee_project_summary(
        user_id,
        start_date,
        end_date
    )


# =====================================================
# SERVER HEALTH
# =====================================================

@mcp.tool()
def pms_connection_status():

    """
    Checks whether PMS API is accessible.
    """

    projects = get_projects_count()

    return {

        "connection": "Connected",

        "total_projects": projects["total_projects"]

    }


# =====================================================
# START SERVER
# =====================================================

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http"
    )


# =====================================================
# NEW TOOL: PROJECT TRAINING HOURS REPORT
# =====================================================

@mcp.tool()
def get_project_training_hours_report(
    project_id: int = 59,
    start_date: str = "2026-11-01",
    end_date: str = "2026-11-30"
):
    """
    Get employee-wise training hours for a project.

    Default project:
    25 - 26 - Skill Training || E-learning

    Default period:
    November 2026
    """

    return get_project_time_summary(
        project_id,
        start_date,
        end_date
    )
