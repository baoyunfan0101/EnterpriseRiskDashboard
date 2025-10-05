"""
Module Name: Backend - Html2pdf
Project Name: The model for Assessing Risks in Enterprise Digital Transformation
Author: Bao Yunfan
Institution: Tongji University
Illustration: This module is to translate from HTML to PDF.
"""

import pdfkit
pdfkit.from_url('http://www.baidu.com/', 'out.pdf')

def html2pdf():
    return