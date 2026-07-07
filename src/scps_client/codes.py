"""SCPS Communication 2.0 - Return codes (Appendice A)."""

SUCCESS = {
    "00": "Successful",
    "01": "Authentication Successful",
    "02": "Push Successful",
    "03": "Request-Response Successful",
    "08": "Delete Successful",
    "09": "Logout Successful",
}

FAILURE_COMMUNICATION = {
    "10": "Failure",
    "11": "Authentication Failure",
    "12": "Invalid Token",
    "13": "Bad Request",
    "14": "System Error",
}

FAILURE_COLLABORATION = {
    "20": "Unknown Resource",
    "21": "No Permit to produce this UrbanDataset",
    "22": "No Permit to access to this UrbanDataset",
    "23": "UrbanDataset Inconsistency Error",
    "24": "Collaboration Not Respected",
    "28": "No Permit to delete this UrbanDataset",
}

FAILURE_INFORMATION = {
    "30": "Unknown UrbanDataset",
    "31": "Invalid UrbanDataset against JSON Schema",
    "32": "Invalid UrbanDataset against XML Schema",
    "33": "Invalid UrbanDataset against Schematron",
    "34": "UrbanDataset not found",
    "35": "UrbanDataset file size too big",
}

ALL_CODES = {
    **SUCCESS,
    **FAILURE_COMMUNICATION,
    **FAILURE_COLLABORATION,
    **FAILURE_INFORMATION,
}


def is_success(code: str) -> bool:
    return code in SUCCESS
