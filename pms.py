import os
import json
import requests

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("PMS_URL", "").rstrip("/")
API_KEY = os.getenv("PMS_API_KEY")

AUTH = ("apikey", API_KEY)

TIMEOUT = 30
PAGE_SIZE = 100


# ----------------------------------
# COMMON API REQUEST FUNCTION
# ----------------------------------

def pms_request(endpoint, params=None):

    if not BASE_URL or not API_KEY:
        raise ValueError("PMS_URL or PMS_API_KEY is missing.")

    url = f"{BASE_URL}{endpoint}"

    try:
        response = requests.get(
            url,
            auth=AUTH,
            params=params,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:
        raise Exception("PMS API request timed out.")

    except requests.exceptions.HTTPError as e:
        raise Exception(f"PMS API HTTP error: {e}")

    except requests.exceptions.RequestException as e:
        raise Exception(f"PMS API connection error: {e}")

    except ValueError:
        raise Exception("PMS API returned invalid JSON.")


# ----------------------------------
# PAGINATION
# ----------------------------------

def get_all_pages(endpoint, params=None):

    all_items = []
    offset = 1

    while True:

        query_params = {
            "pageSize": PAGE_SIZE,
            "offset": offset
        }

        if params:
            query_params.update(params)

        data = pms_request(
            endpoint,
            params=query_params
        )

        items = data.get("_embedded", {}).get("elements", [])

        if not items:
            break

        all_items.extend(items)

        if len(items) < PAGE_SIZE:
            break

        offset += PAGE_SIZE

    return all_items


# ----------------------------------
# PROJECT FUNCTIONS
# ----------------------------------

def get_projects():

    return get_all_pages("/api/v3/projects")


def get_projects_count():

    projects = get_projects()

    return {
        "total_projects": len(projects)
    }


def get_active_projects_count():

    filters = json.dumps([
        {
            "active": {
                "operator": "=",
                "values": ["t"]
            }
        }
    ])

    data = pms_request(
        "/api/v3/projects",
        params={
            "pageSize": 1,
            "filters": filters
        }
    )

    return {
        "active_projects": data.get("total", 0)
    }


def get_project_details(project_id):

    return pms_request(
        f"/api/v3/projects/{project_id}"
    )


# ----------------------------------
# WORK PACKAGE FUNCTIONS
# ----------------------------------

def get_work_packages():

    return get_all_pages(
        "/api/v3/work_packages"
    )


def get_project_tasks(project_id):

    return get_all_pages(
        f"/api/v3/projects/{project_id}/work_packages"
    )


def get_work_packages_count():

    data = pms_request(
        "/api/v3/work_packages",
        params={"pageSize": 1}
    )

    return {
        "total_work_packages": data.get("total", 0)
    }


# ----------------------------------
# MILESTONE FUNCTIONS
# ----------------------------------

def get_milestones():

    filters = json.dumps([
        {
            "is_milestone": {
                "operator": "=",
                "values": ["t"]
            }
        }
    ])

    return get_all_pages(
        "/api/v3/work_packages",
        params={"filters": filters}
    )


def get_overdue_milestones():

    filters = json.dumps([
        {
            "is_milestone": {
                "operator": "=",
                "values": ["t"]
            }
        },
        {
            "status": {
                "operator": "o",
                "values": []
            }
        },
        {
            "due_date": {
                "operator": "<t-",
                "values": ["0"]
            }
        }
    ])

    milestones = get_all_pages(
        "/api/v3/work_packages",
        params={"filters": filters}
    )

    results = []

    for milestone in milestones:

        results.append({
            "id": milestone.get("id"),
            "subject": milestone.get("subject"),
            "due_date": milestone.get("dueDate"),
            "status": milestone.get("_links", {})
                                  .get("status", {})
                                  .get("title"),
            "project": milestone.get("_links", {})
                                 .get("project", {})
                                 .get("title")
        })

    return {
        "total_overdue_milestones": len(results),
        "milestones": results
    }


# ----------------------------------
# USER FUNCTIONS
# ----------------------------------

def get_users():

    return get_all_pages(
        "/api/v3/users"
    )


def get_users_count():

    users = get_users()

    return {
        "total_users": len(users)
    }


# ----------------------------------
# TIME ENTRY FUNCTIONS
# ----------------------------------

def get_time_entries():

    return get_all_pages(
        "/api/v3/time_entries"
    )


def get_employee_time_entries(user_id):

    filters = json.dumps([
        {
            "user": {
                "operator": "=",
                "values": [str(user_id)]
            }
        }
    ])

    entries = get_all_pages(
        "/api/v3/time_entries",
        params={"filters": filters}
    )

    results = []

    total_hours = 0

    for entry in entries:

        hours = entry.get("hours", {}).get("raw", 0)

        try:
            hours = float(hours or 0)
        except (ValueError, TypeError):
            hours = 0

        total_hours += hours

        results.append({
            "id": entry.get("id"),
            "hours": hours,
            "spent_on": entry.get("spentOn"),
            "comment": entry.get("comment", {}).get("raw"),
            "project": entry.get("_links", {})
                           .get("project", {})
                           .get("title")
        })

    return {
        "user_id": user_id,
        "total_hours": round(total_hours, 2),
        "total_entries": len(results),
        "entries": results
    }


# ----------------------------------
# PROJECT SUMMARY
# ----------------------------------

def get_project_summary(project_id):

    project = get_project_details(project_id)

    return {
        "project_id": project_id,
        "project_name": project.get("name"),
        "description": project.get("description", {}).get("raw"),
        "status": project.get("status"),
        "created_at": project.get("createdAt"),
        "updated_at": project.get("updatedAt")
    }
