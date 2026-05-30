import os
import random
from datetime import datetime



def safe_string(value):
    """
    Convert NaN/None to empty string.
    """

    if value is None:
        return ""

    value = str(value).strip()

    if value.lower() == "nan":
        return ""

    return value



def random_two_digits():
    return str(random.randint(10, 99))



def build_remark(images_count, reviews_count, domain):
    images = safe_string(images_count)
    reviews = safe_string(reviews_count)
    domain = safe_string(domain)
    return f"images: {int(images)} reviews: {int(float(reviews)) if reviews.strip() else 0} - {domain}"



def build_labels(tags, category_name, countryCode, date_label):
    label_items = []

    for tag in tags:
        tag = safe_string(tag)
        if tag:
            label_items.append(f"{{{{{tag}}}}}")

    category_name = safe_string(category_name)

    if category_name:
        label_items.append(f"{{{{{category_name}}}}}")

    if countryCode:
        label_items.append(f"{{{{{countryCode}}}}}")

    if date_label:
        label_items.append(f"{{{{{date_label}}}}}")

    return "".join(label_items)



def generate_date_string():
    return datetime.now().strftime("%Y-%m-%d")

def generate_date_label():
    return datetime.now().strftime("%Y/%V")


def sanitize_csv_value(value):
    """
    Remove commas and line breaks from values.
    """

    value = safe_string(value)

    value = value.replace(",", " ")
    value = value.replace("\n", " ")
    value = value.replace("\r", " ")

    return value.strip()



def ensure_output_folder(folder_path):
    os.makedirs(folder_path, exist_ok=True)