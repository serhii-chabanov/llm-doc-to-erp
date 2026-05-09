# LLM-Automated Doc-to-ERP Processor

Python-based automation system for processing supplier invoices from SharePoint, extracting structured accounting data with OCR and LLMs, validating totals and VAT, and synchronizing results with a 1C ERP system.

The project automates the full invoice workflow: document retrieval, parsing, validation, ERP upload, notifications, and archiving.


# Features

- Monitor SharePoint for new PDF invoices
- Extract text and detect invoice metadata
- Identify carriers and operation types
- Generate structured JSON using OpenAI models
- Validate VAT, totals, and rounding consistency
- Upload processed documents to 1C ERP via REST API
- Send HTML email notifications
- Archive processed files and maintain logs


# Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| AI Processing | OpenAI API |
| Cloud | Microsoft Graph API |
| PDF Processing | PyPDF2 |
| Authentication | MSAL |
| ERP Integration | REST API |
| Notifications | SMTP |


# Project Structure

```text
main.py                 # Main workflow orchestration
check-puller.py         # Periodic processing trigger
sharepoint_crawler.py   # SharePoint integration
pdf_to_text.py          # PDF text extraction
ai_processor.py         # LLM processing
json_postprocessor.py   # Financial validation
uploader_1c.py          # ERP upload
email_sender.py         # Notifications
log_writer.py           # Logging
```


# Workflow

```text
SharePoint PDF
    ↓
PDF Text Extraction
    ↓
Carrier Detection
    ↓
LLM JSON Extraction
    ↓
VAT & Total Validation
    ↓
1C ERP Upload
    ↓
Email Notification & Archive
```

# Configuration

Required `.env` variables:

```env
TENANT_ID
CLIENT_ID
CLIENT_SECRET
OPENAI_API_KEY

SMTP_HOST
SMTP_USER
SMTP_PASSWORD
```

# Purpose

The project focuses on:
- backend automation
- API integrations
- document processing
- financial data validation
- workflow orchestration