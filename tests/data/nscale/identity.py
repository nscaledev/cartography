ORGANIZATIONS = [
    {"id": "org-1", "name": "My Org"},
]

PROJECTS = [
    {"id": "proj-1", "name": "Project One"},
]

USERS = [
    {"id": "user-1", "name": "Alice"},
]

GROUPS = [
    {"id": "group-1", "name": "Platform"},
]

ROLES = [
    {"id": "role-1", "name": "Owner"},
]

SERVICE_ACCOUNTS = [
    {"id": "sa-1", "name": "svc-ci"},
]

OAUTH2_PROVIDERS = [
    {"id": "oauth-1", "name": "Google"},
]

QUOTAS = [
    {"id": "quota-1", "name": "Default"},
]

ACLS = [
    {
        "id": "acl-1",
        "name": "Default ACL",
        "project_id": "proj-1",
        "users": ["user-1"],
        "groups": ["group-1"],
        "roles": ["role-1"],
    },
]

ALLOCATIONS = [
    {"id": "alloc-1", "name": "Allocation One", "project_id": "proj-1"},
]

PROJECT_IDENTITIES = [
    {"id": "proj-ident-1", "name": "Project Identity"},
]
