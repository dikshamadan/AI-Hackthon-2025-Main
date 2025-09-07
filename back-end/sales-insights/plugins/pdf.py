from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
import io
import logging
import json
# from plugins.MetadataPlugin import MetadataPlugin
# from plugins.SqlQueryExecutionPlugin import SqlPlugin
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from prompts.comparison_prompt import comparison_prompt
import pandas as pd

def generate_pdf_from_rows(rows: str, clarified_query: str, message: str) -> bytes:
    print("Generating PDF from rows...", rows, clarified_query)
    """Generate PDF from comparison table rows and return as bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    title = Paragraph(f"Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    if rows:
        # Prepare data for the table
        headers = list(rows[0].keys())
        data = [headers] + [[str(row.get(col, "")) for col in headers] for row in rows]


        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.grey),
            ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0,0), (-1,0), 12),
            ("GRID", (0,0), (-1,-1), 1, colors.black),
        ]))
        elements.append(table)
    elif message:
    # Example: Add bold and line breaks if not already present
        formatted_message = message.replace('\n', '<br/>')
        elements.append(Paragraph(formatted_message, styles["Normal"]))
    else:
        elements.append(Paragraph("No data available.", styles["Normal"]))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
