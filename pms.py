import os
import re
import json
import requests

from urllib.parse import urljoin
from datetime import date
from requests.auth import HTTPBasicAuth


# =====================================================
# CONFIGURATION
# =====================================================

BASE_URL = os.getenv("PMS_URL", "https://pms.ditinteractive.com").rstrip("/")
API_KEY = os.getenv("PMS_API_KEY")

PAGE_SIZE = 100

if not API_KEY:
    raise ValueError("PMS_API_KEY environment variable is missing")


AUTH = HTTPBasicAuth("apikey", API_KEY)

HEADERS = {
    "Accept": "application/hal+json",
    "Content-Type": "application/json"
}


# =====================================================
# COMMON API REQUEST FUNCTION
# =====================================================

def pms_request(endpoint, params=None):

    url = urljoin(BASE_URL + "/", endpoint.lstrip("/"))

    response = requests.get(
        url,
        auth=AUTH,
        headers=HEADERS,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# PAGINATION FUNCTION
# =====================================================

def get_all_pages(endpoint, params=None, max_pages=None):

    results = []

    current_endpoint = endpoint
    current_params = params.copy() if params else None

    page_count = 0

    while current_endpoint:

        data = pms_request(
            current_endpoint,
            current_params
        )

        elements = data.get("_embedded", {}).get("elements", [])

        results.extend(elements)

        page_count += 1

        if max_pages and page_count >= max_pages:
            break

        next_link = data.get("_links", {}).get("nextByOffset", {})

        next_href = next_link.get("href")

        if not next_href:
            break

        current_endpoint = next_href
        current_params = None

    return results


# =====================================================
# SAFE DATA HELPERS
# =====================================================

def safe_dict(value):

    if isinstance(value, dict):
        return value

    return {}


def get_link_title(data, link_name):

    links = safe_dict(data.get("_links"))

    link = safe_dict(links.get(link_name))

    return link.get("title")


def get_link_id(data, link_name):

    links = safe_dict(data.get("_links"))

    link = safe_dict(links.get(link_name))

    href = link.get("href", "")

    if href:
        return href.rstrip("/").split("/")[-1]

    return None


# =====================================================
# ISO DURATION TO HOURS
# =====================================================

def duration_to_hours(duration):

    if not duration:
        return 0.0

    if isinstance(duration, (int, float)):
        return float(duration)

    if not isinstance(duration, str):
        return 0.0

    pattern = (
        r"^(-)?P"
        r"(?:(\d+(?:\.\d+)?)D)?"
        r"(?:T"
        r"(?:(\d+(?:\.\d+)?)H)?"
        r"(?:(\d+(?:\.\d+)?)M)?"
        r"(?:(\d+(?:\.\d+)?)S)?"
        r")?$"
    )

    match = re.match(pattern, duration)

    if not match:
        return 0.0

    negative, days, hours, minutes, seconds = match.groups()

    total = (
        float(days or 0) * 24
        + float(hours or 0)
        + float(minutes or 0) / 60
        + float(seconds or 0) / 3600
    )

    if negative:
        total *= -1

    return round(total, 4)


# =====================================================
# PROJECT FUNCTIONS
# =====================================================

def get_projects():

    return get_all_pages(
        "/api/v3/projects",
        {"pageSize": PAGE_SIZE}
    )


def get_projects_count():

    data = pms_request(
        "/api/v3/projects",
        {"pageSize": 1}
    )

    return {
        "total_projects": data.get("total", 0)
    }


def get_active_projects_count():

    projects = get_projects()

    active_projects = [
        project for project in projects
        if project.get("active") is True
    ]

    return {
        "active_projects": len(active_projects)
    }


def get_project_details(project_id):

    return pms_request(
        f"/api/v3/projects/{project_id}"
    )


def get_project_summary(project_id):

    project = get_project_details(project_id)

    return {
        "id": project.get("id"),
        "name": project.get("name"),
        "description": project.get("description"),
        "active": project.get("active"),
        "status": project.get("status"),
        "created_at": project.get("createdAt"),
        "updated_at": project.get("updatedAt")
    }


# =====================================================
# WORK PACKAGE FUNCTIONS
# =====================================================

def get_work_packages():

    return get_all_pages(
        "/api/v3/work_packages",
        {"pageSize": PAGE_SIZE}
    )

def get_client_users():
    data = pms_request("/api/v3/client_users")

    return {
        "raw_response": data
    }


def get_work_packages_count():

    data = pms_request(
        "/api/v3/work_packages",
        {"pageSize": 1}
    )

    return {
        "total_work_packages": data.get("total", 0)
    }


def get_project_tasks(project_id):

    filters = [
        {
            "project": {
                "operator": "=",
                "values": [str(project_id)]
            }
        }
    ]

    params = {
        "filters": json.dumps(filters),
        "pageSize": PAGE_SIZE
    }

    return get_all_pages(
        "/api/v3/work_packages",
        params
    )


# =====================================================
# MILESTONE FUNCTIONS
# =====================================================

def get_milestones():

    work_packages = get_work_packages()

    milestones = []

    for package in work_packages:

        package_type = get_link_title(package, "type")

        if package_type and package_type.lower() == "milestone":
            milestones.append(package)

    return milestones


def get_overdue_milestones():

    today = date.today().isoformat()

    milestones = get_milestones()

    overdue = []

    for milestone in milestones:

        due_date = milestone.get("dueDate")

        if due_date and due_date < today:

            status = get_link_title(milestone, "status")

            overdue.append({
                "id": milestone.get("id"),
                "subject": milestone.get("subject"),
                "due_date": due_date,
                "project": get_link_title(milestone, "project"),
                "status": status
            })

    return {
        "total_overdue_milestones": len(overdue),
        "overdue_milestones": overdue
    }


# =====================================================
# USER FUNCTIONS
# =====================================================

def get_users():

    return get_all_pages(
        "/api/v3/users",
        {"pageSize": PAGE_SIZE}
    )


def get_users_count():

    data = pms_request(
        "/api/v3/users",
        {"pageSize": 1}
    )

    return {
        "total_users": data.get("total", 0)
    }


# =====================================================
# TIME ENTRY FUNCTIONS
# =====================================================

def get_time_entries():

    return get_all_pages(
        "/api/v3/time_entries",
        {"pageSize": PAGE_SIZE}
    )


# =====================================================
# EMPLOYEE TIME ENTRIES
# =====================================================

def get_employee_time_entries(
    user_id,
    start_date=None,
    end_date=None
):

    filters = [
        {
            "user": {
                "operator": "=",
                "values": [str(user_id)]
            }
        }
    ]

    params = {
        "filters": json.dumps(filters),
        "pageSize": PAGE_SIZE
    }

    entries = get_all_pages(
        "/api/v3/time_entries",
        params
    )

    # Filter by start date

    if start_date:

        entries = [
            entry for entry in entries
            if entry.get("spentOn", "") >= start_date
        ]

    # Filter by end date

    if end_date:

        entries = [
            entry for entry in entries
            if entry.get("spentOn", "") <= end_date
        ]

    total_hours = 0.0

    project_hours = {}

    daily_hours = {}

    formatted_entries = []

    for entry in entries:

        hours = duration_to_hours(
            entry.get("hours")
        )

        total_hours += hours

        spent_on = entry.get("spentOn")

        project_name = get_link_title(
            entry,
            "project"
        ) or "Unknown Project"

        user_name = get_link_title(
            entry,
            "user"
        )

        work_package = get_link_title(
            entry,
            "workPackage"
        )

        comment_data = entry.get("comment")

        if isinstance(comment_data, dict):
            comment = comment_data.get("raw")
        else:
            comment = comment_data

        # Project-wise hours

        if project_name not in project_hours:
            project_hours[project_name] = 0.0

        project_hours[project_name] += hours

        # Daily hours

        if spent_on:

            if spent_on not in daily_hours:
                daily_hours[spent_on] = 0.0

            daily_hours[spent_on] += hours

        formatted_entries.append({

            "id": entry.get("id"),

            "employee": user_name,

            "date": spent_on,

            "hours": round(hours, 2),

            "duration": entry.get("hours"),

            "project": project_name,

            "work_package": work_package,

            "comment": comment

        })

    # Format project summary

    project_summary = []

    for project, hours in project_hours.items():

        project_summary.append({

            "project": project,

            "total_hours": round(hours, 2)

        })

    # Format daily summary

    daily_summary = []

    for day, hours in sorted(daily_hours.items()):

        daily_summary.append({

            "date": day,

            "total_hours": round(hours, 2)

        })

    return {

        "user_id": user_id,

        "start_date": start_date,

        "end_date": end_date,

        "total_entries": len(entries),

        "total_hours": round(total_hours, 2),

        "project_wise_hours": project_summary,

        "daily_hours": daily_summary,

        "time_entries": formatted_entries

    }


# =====================================================
# EMPLOYEE PROJECT SUMMARY
# =====================================================

def get_employee_project_summary(
    user_id,
    start_date=None,
    end_date=None
):

    result = get_employee_time_entries(
        user_id,
        start_date,
        end_date
    )

    return {

        "user_id": user_id,

        "start_date": start_date,

        "end_date": end_date,

        "total_hours": result["total_hours"],

        "project_wise_hours": result["project_wise_hours"]

    }


# =====================================================
# NEW: PROJECT-WISE EMPLOYEE TRAINING HOURS
# =====================================================

def get_project_time_summary(
    project_id=59,
    start_date="2026-11-01",
    end_date="2026-11-30"
):

    # Filter time entries by project ID

    filters = [
        {
            "project": {
                "operator": "=",
                "values": [str(project_id)]
            }
        }
    ]

    params = {
        "filters": json.dumps(filters),
        "pageSize": PAGE_SIZE
    }

    # Fetch all entries for this project

    entries = get_all_pages(
        "/api/v3/time_entries",
        params
    )

    # Filter entries by date

    matching_entries = []

    for entry in entries:

        spent_on = entry.get("spentOn", "")

        if start_date and spent_on < start_date:
            continue

        if end_date and spent_on > end_date:
            continue

        matching_entries.append(entry)

    # Group entries employee-wise

    employees = {}

    total_hours = 0.0

    for entry in matching_entries:

        user_id = get_link_id(entry, "user")

        employee_name = (
            get_link_title(entry, "user")
            or "Unknown Employee"
        )

        hours = duration_to_hours(
            entry.get("hours")
        )

        spent_on = entry.get("spentOn")

        total_hours += hours

        employee_key = str(user_id or employee_name)

        if employee_key not in employees:

            employees[employee_key] = {
                "user_id": user_id,
                "employee": employee_name,
                "total_hours": 0.0,
                "entry_count": 0,
                "daily_hours": {},
                "time_entries": []
            }

        employee = employees[employee_key]

        employee["total_hours"] += hours

        employee["entry_count"] += 1

        # Daily hours

        if spent_on:

            employee["daily_hours"][spent_on] = (
                employee["daily_hours"].get(spent_on, 0.0)
                + hours
            )

        # Comment

        comment_data = entry.get("comment")

        if isinstance(comment_data, dict):
            comment = comment_data.get("raw")
        else:
            comment = comment_data

        # Individual time entry

        employee["time_entries"].append({

            "time_entry_id": entry.get("id"),

            "date": spent_on,

            "hours": round(hours, 2),

            "duration": entry.get("hours"),

            "work_package": get_link_title(
                entry,
                "workPackage"
            ),

            "comment": comment

        })

    # Format employee results

    employee_list = []

    for employee in employees.values():

        employee["total_hours"] = round(
            employee["total_hours"], 2
        )

        employee["daily_hours"] = [

            {
                "date": day,
                "total_hours": round(hours, 2)
            }

            for day, hours in sorted(
                employee["daily_hours"].items()
            )

        ]

        employee_list.append(employee)

    # Sort employees alphabetically

    employee_list.sort(
        key=lambda x: x["employee"].lower()
    )

    return {

        "project_id": project_id,

        "project_name": "25 - 26 - Skill Training || E-learning",

        "start_date": start_date,

        "end_date": end_date,

        "total_time_entries": len(matching_entries),

        "total_employees_with_entries": len(employee_list),

        "total_hours": round(total_hours, 2),

        "employees": employee_list,

        "note": "Only employees who recorded time entries are included."

    }
