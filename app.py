        ("LINEBEFORE", (0, 0), (0, 0), 2.5, blue),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.extend([
        Spacer(1, 8),
        Paragraph("03  |  SCIENTIFIC NOTE", section_style),
        note_box,
        Spacer(1, 12),
        Paragraph("PROJECT AUTHENTICATION", section_style),
        Paragraph("GMH Academic Project  •  Geologie Miniere et Hydrique Energetique", small_style),
        Spacer(1, 5),
        SignatureFlowable(),
    ])

    doc.build(story, onFirstPage=_draw_report_page, onLaterPages=_draw_report_page)
    return buffer.getvalue()


class SignatureFlowable(Flowable):
    """Two matching signatures with a GMH seal stamped across them."""

    def __init__(self):
        super().__init__()
        self.width = 16 * cm
        self.height = 125

    def draw(self):
        c = self.canv
        navy = colors.HexColor("#17243A")
        stamp_blue = colors.HexColor("#243F70")
        slot_width = self.width / 2

        # First draw both names and their matching signature flourishes.
        names = ["Abdeljalil Echiadmi", "Walid Et-tatta"]
        for index, name in enumerate(names):
            center = slot_width * (index + 0.5)
            c.saveState()
            c.setFillColor(navy)
            c.setFont("Times-Italic", 17)
            c.drawCentredString(center, 67, name)

            c.setStrokeColor(navy)
            c.setLineWidth(1.35)
