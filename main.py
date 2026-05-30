from config import (
    INPUT_FILE,
    OUTPUT_FOLDER,
    COUNTRY_CODE,
    DIGIT_NUMBER,
    NUMBER_FORMAT,
    WHATSAPP_ACCOUNT,
    TELEGRAM_ACCOUNT,
    WHATSAPP_API_ACCOUNT,
    EMAIL_ACCOUNT,
    TAGS,
    CATEGORIES,
    CUSTOMER_SERVICE,
    ROW_NUMBER_EMAIL,
    ROW_NUMBER_WHATSAPP
)

from processors import CSVProcessor


if __name__ == '__main__':

    processor = CSVProcessor(
        input_file=INPUT_FILE,
        output_folder=OUTPUT_FOLDER,
        digit_number=DIGIT_NUMBER,
        number_format=NUMBER_FORMAT,
        country_code=COUNTRY_CODE,
        whatsapp_account=WHATSAPP_ACCOUNT,
        telegram_account=TELEGRAM_ACCOUNT,
        whatsapp_api_account=WHATSAPP_API_ACCOUNT,
        email_account=EMAIL_ACCOUNT,
        tags=TAGS,
        categories=CATEGORIES,
        customer_service=CUSTOMER_SERVICE,
        row_number_email=ROW_NUMBER_EMAIL,
        row_number_whatsapp=ROW_NUMBER_WHATSAPP
    )

    processor.process()