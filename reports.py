import os
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import boto3
from dotenv import load_dotenv
from database import get_daily_transactions

load_dotenv()

s3 = boto3.client("s3", region_name=os.getenv("AWS_REGION", "us-east-1"))
BUCKET_NAME = os.getenv("S3_REPORT_BUCKET")
REPORTS_DIR = os.getenv("REPORTS_DIR", "reports/")


def generate_daily_report() -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    today_str = datetime.now().strftime("%Y-%m-%d")
    file_name = f"daily_sales_{today_str}.xlsx"
    file_path = os.path.join(REPORTS_DIR, file_name)

    records = get_daily_transactions()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Daily Sales"

    # Setup Headers
    headers = ["Order ID", "Timestamp", "Product Name", "Quantity", "Unit Price", "Subtotal", "Order Total"]
    ws.append(headers)

    # Styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    
    for col_num, _ in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    total_sales = 0.0
    for row in records:
        ws.append([
            row["order_id"],
            row["created_at"],
            row["product_name"],
            row["quantity"],
            row["unit_price"],
            row["subtotal"],
            row["total_amount"]
        ])
        total_sales += row["subtotal"]

    # Total Row
    last_row = ws.max_row + 2
    ws.cell(row=last_row, column=5, value="Grand Total:").font = Font(bold=True)
    total_cell = ws.cell(row=last_row, column=6, value=total_sales)
    total_cell.font = Font(bold=True)

    # Auto-adjust column widths
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(file_path)
    print(f"[Report Generated]: {file_path}")
    return file_path


def upload_report_to_s3(file_path: str) -> bool:
    try:
        file_name = os.path.basename(file_path)
        s3_key = f"reports/{file_name}"
        s3.upload_file(file_path, BUCKET_NAME, s3_key)
        print(f"[Report Uploaded]: s3://{BUCKET_NAME}/{s3_key}")
        return True
    except Exception as e:
        print(f"S3 Upload Error: {e}")
        return False
