# validators.py


def validate_status(actual, expected):
    """
    Checks that actual status code equals expected.
    """
    if actual == expected:
        return True, None
    else:
        reason = f"Status mismatch: expected status {expected}, got {actual}"
        return False, reason


def validate_schema(data, schema):
    """
    Validates response JSON structure and value types against schema.

    """
    reasons = []
    valid = True

    for key, expected_type in schema.items():
        if key not in data:
            valid = False
            reason = f"Missing key '{key}'"
            reasons.append(reason)
        else:
            if not isinstance(data[key], expected_type):
                valid = False
                reason = f"Key '{key}' — expected {expected_type.__name__}, got {type(data[key]).__name__}"
                reasons.append(reason)
            
    return valid, reasons