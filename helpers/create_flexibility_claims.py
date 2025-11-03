from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Frame, KeepInFrame
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch

class FlexibilityClaimsPDFGenerator:
    def __init__(self, facility_name, accreditation_no, address, date=None):
        self.facility_name = facility_name
        self.accreditation_no = accreditation_no
        self.address = address
        self.date = date or "SEPT 02 2025"

    def _get_styles(self):
        """Define and return PDF styles"""
        style_title = ParagraphStyle(
            "title",
            fontName="Helvetica-Bold",
            fontSize=14,
            alignment=1,  # center
            leading=16,
            spaceAfter=12
        )
        style_header = ParagraphStyle(
            "header",
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            spaceAfter=4
        )
        style_subheader = ParagraphStyle(
            "subheader",
            fontName="Helvetica-Bold",
            fontSize=11,
            alignment=1,  # center
            spaceBefore=8,
            spaceAfter=6
        )
        style_footer = ParagraphStyle(
            "footer",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            spaceBefore=20
        )
        return style_title, style_header, style_subheader, style_footer

    def _build_header(self, style_title, style_header, style_subheader):
        """Build the PDF header elements"""
        elements = []
        elements.append(Paragraph(f"FLEXIBILITY CLAIMS TRANS. {self.date}", style_title))
        elements.append(Paragraph(
            f"<b>HEALTHCARE FACILITY NAME:</b> {self.facility_name}", style_header))
        elements.append(Paragraph(f"<b>ACCREDITATION NO.:</b> {self.accreditation_no}", style_header))
        elements.append(Paragraph(f"<b>Address :</b> {self.address}", style_header))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("FLEXIBILITY CLAIMS TRANSMITTAL LIST", style_subheader))
        elements.append(Spacer(1, 4))
        return elements

    def _build_table(self, claims_data):
        """Build the claims table from data"""
        col_widths = [
            0.50*inch,  # Item No.
            1.2*inch,   # Claim Series
            1.05*inch,  # Member's PIN
            1.15*inch,  # Date of Admission
            1.15*inch,  # Date of Discharged
            1.15*inch   # Date Initially Filed
        ]

        header = [
            ["Item\nNo.",
             "Claims\nSeries Number",
             "Member's PIN",
             "Date of Admission\n(MM/DD/YYYY)",
             "Date of Discharged\n(MM/DD/YYYY)",
             "Date Initially\nFiled (MM/DD/YYYY)"]
        ]

        # Convert claims data to table rows
        rows = []
        for claim in claims_data:
            row = [
                claim.get('item_no', ''),
                claim.get('claim_series', ''),
                claim.get('member_pin', ''),
                claim.get('admission_date', ''),
                claim.get('discharge_date', ''),
                claim.get('filed_date', '')
            ]
            rows.append(row)

        table_data = header + rows
        table = Table(table_data, colWidths=col_widths, repeatRows=1)

        table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONT', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 8.5),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.black),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
            ('TOPPADDING', (0, 0), (-1, 0), 5),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 3),
            ('TOPPADDING', (0, 1), (-1, -1), 3),
        ]))

        return table

    def _build_footer(self, style_footer):
        """Build the PDF footer"""
        footer_text = """Certified Complete and Accurate by:<br/><br/>
    <b>MARIA MERCEDITAS A. SERIÑA, M.D.</b><br/>
    Medical Director / Chief of Hospital
    """
        return Paragraph(footer_text, style_footer)

    def generate_pdf(self, claims_data, filename="FLEXIBILITY_CLAIMS_TRANS.pdf"):
        # Create PDF document
        pdf = SimpleDocTemplate(
            filename,
            pagesize=letter,
            rightMargin=40, leftMargin=40,
            topMargin=40, bottomMargin=50
        )

        elements = []

        # Get styles
        style_title, style_header, style_subheader, style_footer = self._get_styles()

        # Build PDF sections
        elements.extend(self._build_header(style_title, style_header, style_subheader))
        elements.append(self._build_table(claims_data))
        elements.append(Spacer(1, 30))
        elements.append(self._build_footer(style_footer))

        # Generate PDF
        pdf.build(elements)
        print(f"PDF successfully generated: {filename}")



def generate_flexibility_claims_from_csv(csv_path, output_pdf="FLEXIBILITY_CLAIMS_TRANS.pdf"):
    import pandas as pd
    
    # Read the merged CSV file
    df = pd.read_csv(csv_path)
    
    # Transform data to match PDF generator format
    claims_data = []
    for idx, row in df.iterrows():
        claim = {
            'item_no': idx + 1,
            'claim_series': str(row['claim_no']),
            'member_pin': str(row['member_pin']),
            'admission_date': str(row['confinement_from']),
            'discharge_date': str(row['confinement_to']),
            'filed_date': str(row['date_claim']) if pd.notna(row['date_claim']) else ''
        }
        claims_data.append(claim)
    
    # Create generator with facility info
    generator = FlexibilityClaimsPDFGenerator(
        facility_name="CAGAYAN DE ORO MEDICAL CENTER, INC.",
        accreditation_no="H10015452",
        address="Tiano-Nacalaban Sts., Cagayan de Oro City"
    )
    
    # Generate PDF
    generator.generate_pdf(claims_data, output_pdf)
    print(f"Flexibility claims PDF generated from CSV: {output_pdf}")
    print(f"Total claims processed: {len(claims_data)}")
