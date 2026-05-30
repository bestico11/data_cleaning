import os
import pandas as pd

from validators import (
    normalize_phone,
    is_valid_number,
    is_valid_email
)

from helpers import (
    safe_string,
    random_two_digits,
    build_remark,
    build_labels,
    generate_date_string,
    generate_date_label,
    sanitize_csv_value,
    ensure_output_folder
)


REQUIRED_COLUMNS = [
    'title',
    'domain',
    'categoryName',
    'phoneUnformatted',
    'imagesCount',
    'reviewsCount',
    'countryCode'
]


class CSVProcessor:

    def __init__(
        self,
        input_file,
        output_folder,
        digit_number,
        number_format,
        country_code,
        whatsapp_account,
        telegram_account,
        whatsapp_api_account,
        email_account,
        tags,
        categories,
        customer_service,
        row_number_email,
        row_number_whatsapp
    ):

        self.input_file = input_file
        self.output_folder = output_folder

        self.digit_number = digit_number
        self.number_format = number_format
        self.country_code = country_code
        self.whatsapp_account = whatsapp_account
        self.telegram_account = telegram_account
        self.whatsapp_api_account = whatsapp_api_account
        self.email_account = email_account

        self.tags = tags
        self.categories = categories
        self.customer_service = customer_service

        self.row_number_email = row_number_email
        self.row_number_whatsapp = row_number_whatsapp

        self.df = None

        self.whatsapp_rows = []
        self.telegram_rows = []
        self.whatsapp_api_rows = []
        self.email_rows = []

        self.whatsapp_seen = set()
        self.whatsapp_api_seen = set()
        self.email_seen = set()
        self.telegram_seen = set()


    def load_excel(self):

        print("Loading Excel file...")

        self.df = pd.read_excel(self.input_file, engine='openpyxl')

        missing_columns = []

        for col in REQUIRED_COLUMNS:
            if col not in self.df.columns:
                missing_columns.append(col)

        if missing_columns:
            raise Exception(
                f"Missing required columns: {missing_columns}"
            )

        print(f"Loaded {len(self.df)} rows.")

    def get_email_columns(self):
        return [col for col in self.df.columns if col.startswith('emails/')]

    def get_phone_columns(self):

        phone_columns = []

        for col in self.df.columns:
            if col.startswith('phones/'):
                phone_columns.append(col)

        return phone_columns

    def get_uncertain_phone_columns(self):

        phone_columns = []

        for col in self.df.columns:
            if col.startswith('phonesUncertain/'):
                phone_columns.append(col)

        return phone_columns

    def get_telegram_columns(self):

        telegram_columns = []

        for col in self.df.columns:
            if 'telegram' in col.lower():
                telegram_columns.append(col)

        if not telegram_columns:
            print("WARNING: No telegram columns found.")

        return telegram_columns

    def category_allowed(self, category_name):

        if not self.categories:
            return True

        category_name = safe_string(category_name)

        return category_name in self.categories

    def collect_phones(self, row):

        phones = []

        main_phone = safe_string(row.get('phoneUnformatted'))

        if main_phone:
            phones.append(main_phone)

        for col in self.get_phone_columns():
            value = safe_string(row.get(col))

            if value:
                phones.append(value)

        for col in self.get_uncertain_phone_columns():
            value = safe_string(row.get(col))

            if value:
                phones.append(value)

        normalized_unique = []
        seen = set()

        for phone in phones:
            normalized = normalize_phone(phone)

            if normalized and normalized not in seen:
                seen.add(normalized)
                normalized_unique.append(normalized)

        return normalized_unique

    def get_best_phone_for_email(self, row):
        """
        Priority:
        1. First valid phone number.
        2. If none are valid, first available phone number.
        3. Otherwise empty string.
        """

        phones = self.collect_phones(row)
        for phone in phones:
            if is_valid_number(phone, self.digit_number, self.number_format, self.country_code):
                    if len(str(phone).replace("+", "")) < self.digit_number and not str(phone).replace("+", "").startswith(self.country_code):
                        phone = str(phone).replace("+", "")
                        phone = '+' + self.country_code + phone
                    return phone

        if phones:
            phone = phones[0]
            if len(str(phone).replace("+", "")) < self.digit_number and not str(phone).replace("+", "").startswith(self.country_code):
                    phone = str(phone).replace("+", "")
                    phone = '+' + self.country_code + phone
            return phone

        return ""

    def collect_emails(self, row):

        emails = []

        for col in self.get_email_columns():
            value = safe_string(row.get(col))

            if value and is_valid_email(value):
                emails.append(value)

        unique_emails = []
        seen = set()

        for email in emails:
            email_lower = email.lower()

            if email_lower not in seen:
                seen.add(email_lower)
                unique_emails.append(email)

        return unique_emails

    def collect_telegram_usernames(self, row):

        usernames = []

        telegram_columns = self.get_telegram_columns()

        for col in telegram_columns:

            value = safe_string(row.get(col))

            if not value:
                continue

            value = value.strip()

            if value.startswith('@'):
                usernames.append(value)

            elif 't.me/' in value:
                username = value.split('t.me/')[-1]
                username = username.strip('/')

                if username:
                    usernames.append(f'@{username}')

        unique_usernames = []
        seen = set()

        for username in usernames:
            username_lower = username.lower()

            if username_lower not in seen:
                seen.add(username_lower)
                unique_usernames.append(username)

        return unique_usernames

    def process(self):

        ensure_output_folder(self.output_folder)

        self.load_excel()

        for index, row in self.df.iterrows():

            category_name = safe_string(row.get('categoryName'))
            countryCode = safe_string(row.get('countryCode'))
            date_label = generate_date_label()

            if not self.category_allowed(category_name):
                continue

            title = sanitize_csv_value(row.get('title'))
            domain = sanitize_csv_value(row.get('domain'))

            first_email = ""

            emails = self.collect_emails(row)

            if emails:
                first_email = sanitize_csv_value(emails[0])

            labels = build_labels(self.tags, category_name, countryCode, date_label)
            labels = sanitize_csv_value(labels)

            remark = build_remark(
                row.get('imagesCount'),
                row.get('reviewsCount'),
                row.get('domain')
            )

            remark = sanitize_csv_value(remark)

            remark_name = sanitize_csv_value(
                f"{title}"
            )

            api_name = sanitize_csv_value(
                f"{title} : {category_name}"
            )

            # ======================================
            # PHONE BASED OUTPUTS
            # ======================================

            phones = self.collect_phones(row)

            for phone in phones:

                if not is_valid_number(
                    phone,
                    self.digit_number,
                    self.number_format,
                    self.country_code
                ):
                    continue
                if len(str(phone).replace("+", "")) < self.digit_number and not str(phone).replace("+", "").startswith(self.country_code):
                    phone = str(phone).replace("+", "")
                    phone = '+' + self.country_code + phone
                if not is_valid_number(
                    phone,
                    self.digit_number,
                    self.number_format,
                    self.country_code
                ):
                    continue
                # =========================
                # WHATSAPP CSV
                # =========================

                if phone not in self.whatsapp_seen:

                    self.whatsapp_seen.add(phone)

                    self.whatsapp_rows.append({
                        'remark_name': remark_name,
                        'phone': phone,
                        'whatsapp_account': self.whatsapp_account,
                        'email': first_email,
                        'labels': labels+"{{whatsapp}}",
                        'remark': remark,
                        'Customer_service_officer': self.customer_service
                    })

                # =========================
                # WHATSAPP API CSV
                # =========================

                if phone not in self.whatsapp_api_seen:

                    self.whatsapp_api_seen.add(phone)

                    self.whatsapp_api_rows.append({
                        'name': f"{self.row_number_whatsapp} - "+api_name,
                        'remark_name': remark_name,
                        'phone': phone,
                        'whatsapp_account': self.whatsapp_api_account,
                        'email': first_email,
                        'labels': labels+"{{whatsapp_api}}",
                        'remark': remark,
                        'Customer_service_officer': self.customer_service
                    })
                    self.row_number_whatsapp += 1

            # ======================================
            # TELEGRAM OUTPUT
            # ======================================

            telegram_usernames = self.collect_telegram_usernames(row)

            for username in telegram_usernames:

                username_key = username.lower()

                if username_key in self.telegram_seen:
                    continue

                self.telegram_seen.add(username_key)

                self.telegram_rows.append({
                    'remark_name': remark_name,
                    'telegram_username': username,
                    'telegram_account': self.telegram_account,
                    'email': first_email,
                    'labels': labels+"{{telegram}}",
                    'remark': remark,
                    'customer_service_officer': self.customer_service
                })

            # ======================================
            # EMAIL OUTPUT
            # ======================================

            for email in emails:

                email_key = email.lower()

                if email_key in self.email_seen:
                    continue

                self.email_seen.add(email_key)
                self.email_rows.append({
                    'email': sanitize_csv_value(email),
                    'name': f"{self.row_number_email} - "+api_name,
                    'remark_name': remark_name,
                    'phone': sanitize_csv_value(
                        self.get_best_phone_for_email(row)),
                    'country': countryCode,
                    'labels': labels+"{{email}}",
                    'remark': remark,
                    'email_account': self.email_account,
                    'Customer_service_officer': self.customer_service
                })
                self.row_number_email += 1

        self.export_csvs()

    def export_csvs(self):

        date_str = generate_date_string()

        tags_string = "_".join(self.tags) if self.tags else "all"

        whatsapp_file = os.path.join(
            self.output_folder,
            f"whatsapp_{tags_string}_{date_str}.csv"
        )

        telegram_file = os.path.join(
            self.output_folder,
            f"telegram_{tags_string}_{date_str}.csv"
        )

        whatsapp_api_file = os.path.join(
            self.output_folder,
            f"whatsapp_API_{tags_string}_{date_str}.csv"
        )

        email_file = os.path.join(
            self.output_folder,
            f"email_{tags_string}_{date_str}.csv"
        )

        pd.DataFrame(self.whatsapp_rows).to_csv(
            whatsapp_file,
            index=False,
            encoding='utf-8-sig'
        )

        pd.DataFrame(self.telegram_rows).to_csv(
            telegram_file,
            index=False,
            encoding='utf-8-sig'
        )

        pd.DataFrame(self.whatsapp_api_rows).to_csv(
            whatsapp_api_file,
            index=False,
            encoding='utf-8-sig'
        )

        pd.DataFrame(self.email_rows).to_csv(
            email_file,
            index=False,
            encoding='utf-8-sig'
        )

        whatsapp_xlsx = whatsapp_file.replace(".csv", ".xlsx")
        telegram_xlsx = telegram_file.replace(".csv", ".xlsx")
        whatsapp_api_xlsx = whatsapp_api_file.replace(".csv", ".xlsx")
        email_xlsx = email_file.replace(".csv", ".xlsx")

        with pd.ExcelWriter(whatsapp_xlsx, engine="openpyxl") as writer:
            pd.DataFrame(self.whatsapp_rows).to_excel(
                writer,
                sheet_name="Sheet1",
                index=False
            )

        with pd.ExcelWriter(telegram_xlsx, engine="openpyxl") as writer:
            pd.DataFrame(self.telegram_rows).to_excel(
                writer,
                sheet_name="Sheet1",
                index=False
            )

        with pd.ExcelWriter(whatsapp_api_xlsx, engine="openpyxl") as writer:
            pd.DataFrame(self.whatsapp_api_rows).to_excel(
                writer,
                sheet_name="Sheet1",
                index=False
            )

        with pd.ExcelWriter(email_xlsx, engine="openpyxl") as writer:
            pd.DataFrame(self.email_rows).to_excel(
                writer,
                sheet_name="Sheet1",
                index=False
            )

        print("\n============================")
        print("EXPORT COMPLETED")
        print("============================")

        print(f"WhatsApp rows: {len(self.whatsapp_rows)}")
        print(f"Telegram rows: {len(self.telegram_rows)}")
        print(f"WhatsApp API rows: {len(self.whatsapp_api_rows)}")
        print(f"Email rows: {len(self.email_rows)}")

        print("\nFiles generated:")
        print(whatsapp_file)
        print(whatsapp_xlsx)
        print(telegram_file)
        print(telegram_xlsx)
        print(whatsapp_api_file)
        print(whatsapp_api_xlsx)
        print(email_file)
        print(email_xlsx)
