import re


def normalize_phone(phone: str) -> str:
    """
    Normalize phone number.
    Always return phone with leading +.
    """

    if not phone:
        return ""

    # Handle Excel/pandas float values
    if isinstance(phone, float):
        if phone.is_integer():
            phone = str(int(phone))
        else:
            phone = str(phone)

    phone = str(phone).strip()

    # Remove trailing .0
    if phone.endswith(".0"):
        phone = phone[:-2]

    # Keep digits only
    digits = re.sub(r"\D", "", phone)

    if not digits:
        return ""

    # ALWAYS add +
    return f"+{digits}"



def is_valid_number(phone: str, digit_number: int, number_format: list, country_code: str) -> bool:
    """
    Validate phone number.
    """

    if not phone:
        return False

    normalized = normalize_phone(phone)

    digits = normalized.replace("+", "")

    if len(digits) < digit_number and not digits.startswith(country_code):
        digits = country_code + digits
        if len(digits) < digit_number:
            return False
    elif len(digits) < digit_number and digits.startswith(country_code):
        return False

    for prefix in number_format:
        if digits.startswith(prefix):
            return True

    return False



def is_valid_email(email: str) -> bool:
    """
    Basic email validation.
    """

    if not email:
        return False

    email = str(email).strip()

    pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

    return bool(re.match(pattern, email))