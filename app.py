import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image
from google import genai
from google.genai import types
import io
import re
import csv
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as PDFImage,
    Flowable
)


# ==========================================
# TWO MATCHING SIGNATURES
# ==========================================

class SignatureFlowable(Flowable):
    """Two matching decorative signature-style marks, side by side."""

    def __init__(self):
