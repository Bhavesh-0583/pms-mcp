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
    get_project_summary
)


mcp = FastMCP(
    "PMS",
    host="0.0.0.0"
)


# ----------------------------------
# PROJECT TOOLS
# ----------------------------------

@mcp.tool()
def active_projects_count():

    """
    Returns the exact total number of active projects
    in the company PMS.

    Use this tool whenever someone asks:
    - How many active projects do we have?
    - Count active projects.
    """

    return get_active_projects_count()


@mcp.tool()
def projects_count():

    """
    Returns the total number of projects
    available in PMS.
    """

    return get_projects_count()


@mcp.tool()
def get_projects_list():

    """
    Returns the list of company projects.

    Use this tool when someone requests
    project names or project details.
    """

    projects = get_projects()

    return {
        "total_projects": len(projects),
        "projects": [
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "active": p.get("active"),
                "status": p.get("status")
            }
            for p in projects
        ]
    }


@mcp.tool()
def get_project_information(project_id: int):

    """
    Get information about a specific PMS project.

    Requires project ID.
    """

    return get_project_summary(project_id)


@mcp.tool()
def get_project_tasks_list(project_id: int):

    """
    Get tasks and work packages for a specific project.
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


# ----------------------------------
# WORK PACKAGE TOOLS
# ----------------------------------

@mcp.tool()
def work_packages_count():

    """
    Returns total number of work packages.
    """

    return get_work_packages_count()


@mcp.tool()
def get_all_work_packages():

    """
    Get work packages from PMS.
    Returns selected fields instead of complete raw records.
    """

    packages = get_work_packages()

    return {
        "total_work_packages": len(packages),
        "work_packages": [
            {
                "id": p.get("id"),
                "subject": p.get("subject"),
                "due_date": p.get("dueDate"),
                "status": p.get("_links", {})
                            .get("status", {})
                            .get("title"),
                "project": p.get("_links", {})
                             .get("project", {})
                             .get("title"),
                "assignee": p.get("_links", {})
                              .get("assignee", {})
                              .get("title")
            }
            for p in packages
        ]
    }


# ----------------------------------
# MILESTONE TOOLS
# ----------------------------------

@mcp.tool()
def get_milestones_list():

    """
    Returns only milestone records.

    Use this tool when users ask about milestones.
    """

    milestones = get_milestones()

    return {
        "total_milestones": len(milestones),
        "milestones": [
            {
                "id": m.get("id"),
                "subject": m.get("subject"),
                "due_date": m.get("dueDate"),
                "project": m.get("_links", {})
                            .get("project", {})
                            .get("title"),
                "status": m.get("_links", {})
                            .get("status", {})
                            .get("title")
            }
            for m in milestones
        ]
    }


@mcp.tool()
def overdue_milestones():

    """
    Returns overdue milestones only.

    Use this tool when users ask:
    - Which milestones are overdue?
    - Show overdue milestones.
    """

    return get_overdue_milestones()


# ----------------------------------
# USER TOOLS
# ----------------------------------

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
                "id": u.get("id"),
                "name": u.get("name"),
                "email": u.get("email")
            }
            for u in users
        ]
    }


@mcp.tool()
def users_count():

    """
    Returns total registered PMS users.
    """

    return get_users_count()


# ----------------------------------
# TIME ENTRY TOOLS
# ----------------------------------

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
                "id": e.get("id"),
                "hours": e.get("hours", {}).get("raw"),
                "spent_on": e.get("spentOn"),
                "project": e.get("_links", {})
                            .get("project", {})
                            .get("title"),
                "user": e.get("_links", {})
                          .get("user", {})
                          .get("title")
            }
            for e in entries
        ]
    }


@mcp.tool()
def get_employee_time_summary(user_id: int):

    """
    Returns total recorded working hours for a PMS user.

    Requires the user's PMS ID.
    """

    return get_employee_time_entries(user_id)


# ----------------------------------
# SERVER HEALTH
# ----------------------------------

@mcp.tool()
def pms_connection_status():

    """
    Check whether the PMS API is accessible.
    """

    projects = get_projects_count()

    return {
        "connection": "Connected",
        "total_projects": projects["total_projects"]
    }


if __name__ == "__main__":

    mcp.run(transport="streamable-http")
