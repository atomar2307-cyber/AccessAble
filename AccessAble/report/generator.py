
import io
from datetime import datetime
from typing import Dict, List
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
)


# ============================================================
# ACCESSABLE REPORT DESIGN
# ============================================================

NAVY = colors.HexColor("#142B46")
DARK_NAVY = colors.HexColor("#0B1D32")
TEAL = colors.HexColor("#159E91")
LIGHT_TEAL = colors.HexColor("#E6F5F3")
LIGHT_BLUE = colors.HexColor("#EFF4F9")
GREY = colors.HexColor("#64748B")
LIGHT_GREY = colors.HexColor("#F3F6F9")
WHITE = colors.white
GREEN = colors.HexColor("#16865B")
LIGHT_GREEN = colors.HexColor("#E8F5EE")
RED = colors.HexColor("#C74646")
LIGHT_RED = colors.HexColor("#FCEEEE")
AMBER = colors.HexColor("#B7791F")
LIGHT_AMBER = colors.HexColor("#FFF5DF")

DOMAINS = [
    "mobility",
    "visual",
    "hearing",
    "cognitive",
    "emergency",
    "digital",
]

DOMAIN_NAMES = {
    "mobility": "Mobility",
    "visual": "Visual",
    "hearing": "Hearing",
    "cognitive": "Cognitive",
    "emergency": "Emergency",
    "digital": "Digital",
}

DOMAIN_RECOMMENDATIONS = {
    "mobility": [
        "Provide ramps where needed.",
        "Ensure elevators are available and operational.",
    ],
    "visual": [
        "Improve text and background contrast.",
        "Provide sufficient lighting in important areas.",
    ],
    "hearing": [
        "Provide sound amplification where required.",
        "Offer sign-language interpretation where needed.",
    ],
    "cognitive": [
        "Use clear and understandable signage.",
        "Keep instructions simple and consistent.",
    ],
    "emergency": [
        "Clearly identify emergency shelter locations.",
        "Ensure emergency exit signs are illuminated.",
    ],
    "digital": [
        "Improve website accessibility and navigation.",
        "Add meaningful alternative text to images.",
    ],
}


# ============================================================
# HELPERS
# ============================================================

def _clean(value):
    return escape(str(value))


def _label(key):
    """Convert technical fact keys into readable labels."""
    labels = {
        "ramp_available": "Ramp available",
        "elevator_missing": "Elevator missing",
        "contrast_good": "Good visual contrast",
        "lighting_insufficient": "Lighting insufficient",
        "sound_amplification": "Sound amplification",
        "sign_language_interpreter": "Sign-language interpreter",
        "signs_clear": "Clear signage",
        "instructions_simple": "Simple instructions",
        "shelter_provided": "Emergency shelter provided",
        "exit_sign_lit": "Illuminated exit signs",
        "web_accessible": "Website accessible",
        "alternative_text": "Alternative text available",
        "accessible": "Accessibility",
        "overall": "Overall accessibility",
    }

    short_key = key.split(".")[-1]
    return labels.get(
        short_key,
        short_key.replace("_", " ").capitalize()
    )


def _normalise(value):
    if hasattr(value, "value"):
        value = value.value

    text = str(value).strip().lower()

    if text in ("true", "yes", "1"):
        return "True"
    if text in ("false", "no", "0"):
        return "False"

    return "Unknown"


def _status_style(status):
    if status == "True":
        return "Accessible", GREEN, LIGHT_GREEN

    if status == "False":
        return "Gap identified", RED, LIGHT_RED

    return "Unknown", AMBER, LIGHT_AMBER


def _paragraph(text, style):
    return Paragraph(str(text), style)


def _make_table(rows, widths, header=True):
    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1 if header else 0,
        hAlign="LEFT",
    )

    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#DCE4EC")),
    ]

    if header:
        commands.extend([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ])

    table.setStyle(TableStyle(commands))
    return table


def _get_domain_statuses(result_dict):
    statuses = {}

    for domain in DOMAINS:
        key = f"{domain}.accessible"
        statuses[domain] = _normalise(
            result_dict.get(key, "Unknown")
        )

    return statuses


def _overall_status(statuses):
    values = list(statuses.values())

    if "False" in values:
        return "Accessibility Gaps Identified"

    if "Unknown" in values:
        return "Assessment Requires Review"

    if values and all(value == "True" for value in values):
        return "All Assessed Domains Accessible"

    return "Assessment Requires Review"


# ============================================================
# MAIN PDF GENERATOR
# ============================================================

def generate_pdf_report(
    timestamp: str,
    inputs: Dict[str, str],
    results,
    fired_rules: List[Dict]
) -> bytes:

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title="AccessAble Accessibility Assessment Report",
        author="AccessAble",
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="Brand",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=TEAL,
        alignment=TA_CENTER,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=25,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=19,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=9,
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="SmallCustom",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=GREY,
    ))

    styles.add(ParagraphStyle(
        name="CardTitle",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=NAVY,
    ))

    styles.add(ParagraphStyle(
        name="WhiteText",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=WHITE,
    ))

    styles.add(ParagraphStyle(
        name="RuleHeading",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=NAVY,
    ))

    # Convert FactBase into a dictionary if required.
    if hasattr(results, "to_dict"):
        result_dict = results.to_dict()
    else:
        result_dict = dict(results)

    statuses = _get_domain_statuses(result_dict)

    accessible_count = sum(
        value == "True" for value in statuses.values()
    )
    gap_count = sum(
        value == "False" for value in statuses.values()
    )
    unknown_count = sum(
        value == "Unknown" for value in statuses.values()
    )

    overall = _overall_status(statuses)

    elements = []

    # --------------------------------------------------------
    # PAGE 1: COVER AND EXECUTIVE SUMMARY
    # --------------------------------------------------------

    elements.append(Spacer(1, 20 * mm))
    elements.append(_paragraph("AccessAble", styles["Brand"]))

    elements.append(_paragraph(
        "ACCESSIBILITY ASSESSMENT REPORT",
        styles["ReportTitle"]
    ))

    elements.append(_paragraph(
        "Intelligent Accessibility Evaluation",
        ParagraphStyle(
            "Subtitle",
            parent=styles["BodyCustom"],
            alignment=TA_CENTER,
            textColor=TEAL,
            fontSize=11,
        )
    ))

    elements.append(Spacer(1, 12 * mm))
    elements.append(HRFlowable(
        width="100%",
        thickness=2,
        color=TEAL,
        spaceAfter=12,
    ))

    elements.append(_paragraph(
        "EXECUTIVE SUMMARY",
        styles["Section"]
    ))

    status_color = RED if gap_count else (
        AMBER if unknown_count else GREEN
    )

    summary = Table(
        [[_paragraph(
            _clean(overall),
            ParagraphStyle(
                "Overall",
                parent=styles["WhiteText"],
                fontSize=14,
                alignment=TA_CENTER,
            )
        )]],
        colWidths=[174 * mm],
    )

    summary.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), status_color),
        ("BOX", (0, 0), (-1, -1), 0, status_color),
        ("TOPPADDING", (0, 0), (-1, -1), 15),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 15),
    ]))

    elements.append(summary)
    elements.append(Spacer(1, 9 * mm))

    metrics = [[
        _paragraph(
            f"<b>{accessible_count}</b><br/>Accessible",
            styles["BodyCustom"]
        ),
        _paragraph(
            f"<b>{gap_count}</b><br/>Gaps identified",
            styles["BodyCustom"]
        ),
        _paragraph(
            f"<b>{unknown_count}</b><br/>Unknown",
            styles["BodyCustom"]
        ),
    ]]

    metric_table = Table(metrics, colWidths=[58 * mm] * 3)

    metric_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), LIGHT_GREEN),
        ("BACKGROUND", (1, 0), (1, 0), LIGHT_RED),
        ("BACKGROUND", (2, 0), (2, 0), LIGHT_AMBER),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE4EC")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, WHITE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 15),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 15),
    ]))

    elements.append(metric_table)
    elements.append(Spacer(1, 12 * mm))

    elements.append(_paragraph(
        "<b>Report timestamp:</b> " + _clean(timestamp),
        styles["BodyCustom"]
    ))

    elements.append(Spacer(1, 5 * mm))

    elements.append(_paragraph(
        "This report summarises the assessment inputs, "
        "inference engine conclusions, activated rules and "
        "recommended accessibility improvements.",
        styles["BodyCustom"]
    ))

    elements.append(Spacer(1, 8 * mm))

    elements.append(_paragraph(
        "Prepared by AccessAble – Intelligent Accessibility "
        "Assessment and Accommodation Planning Expert System.",
        styles["SmallCustom"]
    ))

    elements.append(PageBreak())

    # --------------------------------------------------------
    # PAGE 2: DOMAIN-WISE RESULTS
    # --------------------------------------------------------

    elements.append(_paragraph(
        "01 | DOMAIN-WISE ASSESSMENT",
        styles["Section"]
    ))

    elements.append(_paragraph(
        "The following results represent the conclusions "
        "generated for the six accessibility domains.",
        styles["BodyCustom"]
    ))

    domain_rows = [[
        _paragraph("Domain", styles["WhiteText"]),
        _paragraph("Status", styles["WhiteText"]),
        _paragraph("Interpretation", styles["WhiteText"]),
    ]]

    for domain in DOMAINS:
        status = statuses[domain]
        label, _, _ = _status_style(status)

        domain_rows.append([
            _paragraph(DOMAIN_NAMES[domain], styles["CardTitle"]),
            _paragraph(_clean(label), styles["BodyCustom"]),
            _paragraph(
                {
                    "True": "Accessibility conditions satisfied by the rules.",
                    "False": "An accessibility gap was identified.",
                    "Unknown": "The available evidence is insufficient for a conclusion.",
                }[status],
                styles["BodyCustom"]
            ),
        ])

    domain_table = _make_table(
        domain_rows,
        [38 * mm, 36 * mm, 98 * mm]
    )

    for index, domain in enumerate(DOMAINS, start=1):
        _, _, bg = _status_style(statuses[domain])
        domain_table.setStyle(TableStyle([
            ("BACKGROUND", (1, index), (1, index), bg),
        ]))

    elements.append(domain_table)
    elements.append(Spacer(1, 10 * mm))

    elements.append(_paragraph(
        "STATUS LEGEND",
        styles["Section"]
    ))

    legend = Table([[
        _paragraph("<b>Accessible</b>", styles["BodyCustom"]),
        _paragraph("<b>Gap identified</b>", styles["BodyCustom"]),
        _paragraph("<b>Unknown</b>", styles["BodyCustom"]),
    ]], colWidths=[58 * mm] * 3)

    legend.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), LIGHT_GREEN),
        ("BACKGROUND", (1, 0), (1, 0), LIGHT_RED),
        ("BACKGROUND", (2, 0), (2, 0), LIGHT_AMBER),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE4EC")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))

    elements.append(legend)
    elements.append(PageBreak())

    # --------------------------------------------------------
    # PAGE 3: INPUTS AND DERIVED FACTS
    # --------------------------------------------------------

    elements.append(_paragraph(
        "02 | ASSESSMENT INPUTS",
        styles["Section"]
    ))

    elements.append(_paragraph(
        "These are the values submitted by the user during "
        "the assessment.",
        styles["BodyCustom"]
    ))

    input_rows = [[
        _paragraph("Assessment Feature", styles["WhiteText"]),
        _paragraph("Provided Value", styles["WhiteText"]),
    ]]

    for key, value in inputs.items():
        input_rows.append([
            _paragraph(_clean(_label(key)), styles["BodyCustom"]),
            _paragraph(_clean(_normalise(value)), styles["BodyCustom"]),
        ])

    elements.append(_make_table(
        input_rows,
        [110 * mm, 62 * mm]
    ))

    elements.append(Spacer(1, 9 * mm))

    elements.append(_paragraph(
        "03 | DERIVED RESULTS",
        styles["Section"]
    ))

    elements.append(_paragraph(
        "These are the facts and conclusions stored after "
        "the inference engine processed the submitted inputs.",
        styles["BodyCustom"]
    ))

    derived_rows = [[
        _paragraph("Derived Fact", styles["WhiteText"]),
        _paragraph("Value", styles["WhiteText"]),
    ]]

    for key, value in result_dict.items():

        if key.endswith(".accessible"):
            domain = key.split(".")[0].replace("_", " ").title()
            label = f"{domain} Accessible"

        elif key == "accessibility.overall":
            label = "Overall Accessibility"

        else:
            label = key.replace(".", " ").replace("_", " ").title()

        derived_rows.append([
            _paragraph(label, styles["BodyCustom"]),
            _paragraph(str(value), styles["BodyCustom"])
        ])

    elements.append(_make_table(
        derived_rows,
        [110 * mm, 62 * mm]
    ))

    elements.append(PageBreak())

    # --------------------------------------------------------
    # PAGE 4: FIRED RULES
    # --------------------------------------------------------

    elements.append(_paragraph(
        "04 | INFERENCE ENGINE ANALYSIS",
        styles["Section"]
    ))

    elements.append(_paragraph(
        "The following rules were activated during forward "
        "chaining. Each entry explains the condition and "
        "the conclusion generated by the system.",
        styles["BodyCustom"]
    ))

    if fired_rules:

        for rule in fired_rules:
            rule_id = _clean(rule.get("id", "N/A"))
            priority = _clean(rule.get("priority", "Low"))
            explanation = _clean(
                rule.get("explanation", "No explanation provided.")
            )

            matched = rule.get("matched", {})
            added = rule.get("added", {})

            output_keys = list(added.keys())

            if output_keys:
                output_domain = output_keys[0].split(".")[0]
                rule_name = (
                    "Overall Accessibility Rule"
                    if output_domain == "accessibility"
                    else f"{DOMAIN_NAMES.get(output_domain, output_domain.title())} Accessibility Rule"
                )
            else:
                rule_name = "Accessibility Assessment Rule"

            if priority == "High":
                priority_color = RED
            elif priority == "Medium":
                priority_color = AMBER
            else:
                priority_color = TEAL

            condition_text = "<br/>AND ".join([
                f"{_clean(_label(key))}: {_clean(_normalise(value))}"
                for key, value in matched.items()
            ]) or "No condition details recorded."

            conclusion_text = "<br/>".join([
                f"{_clean(_label(key))}: {_clean(_normalise(value))}"
                for key, value in added.items()
            ]) or "No new conclusion recorded."

            card_content = [
                _paragraph(
                    f"{_clean(rule_name)}  |  Rule ID: {rule_id}",
                    styles["RuleHeading"]
                ),
                Spacer(1, 3),
                _paragraph(
                    f"<b>PRIORITY:</b> "
                    f'<font color="{priority_color.hexval()}">{priority}</font>',
                    styles["BodyCustom"]
                ),
                _paragraph(
                    "<b>CONDITION (IF)</b><br/>" + condition_text,
                    styles["BodyCustom"]
                ),
                _paragraph(
                    "<b>CONCLUSION (THEN)</b><br/>" + conclusion_text,
                    styles["BodyCustom"]
                ),
                _paragraph(
                    "<b>EXPLANATION</b><br/>" + explanation,
                    styles["BodyCustom"]
                ),
            ]

            card = Table(
                [[card_content]],
                colWidths=[172 * mm],
            )

            card.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#D4DFEA")),
                ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))

            elements.append(KeepTogether([
                card,
                Spacer(1, 7 * mm)
            ]))

    else:
        elements.append(_paragraph(
            "No rules were activated for this assessment.",
            styles["BodyCustom"]
        ))

    elements.append(PageBreak())

    # --------------------------------------------------------
    # PAGE 5: RECOMMENDATIONS AND CONCLUSION
    # --------------------------------------------------------

    elements.append(_paragraph(
        "05 | RECOMMENDATIONS & ACTION PLAN",
        styles["Section"]
    ))

    elements.append(_paragraph(
        "The following recommendations are based on the "
        "domains where accessibility gaps or unknown "
        "conclusions were identified.",
        styles["BodyCustom"]
    ))

    recommendation_number = 1

    for domain in DOMAINS:
        status = statuses[domain]

        if status == "True":
            continue

        elements.append(Spacer(1, 3 * mm))

        domain_heading = _paragraph(
            DOMAIN_NAMES[domain] + " Accessibility",
            styles["RuleHeading"]
        )

        elements.append(domain_heading)

        if status == "False":
            recommendations = DOMAIN_RECOMMENDATIONS[domain]

            for recommendation in recommendations:
                elements.append(_paragraph(
                    f"{recommendation_number}. {_clean(recommendation)}",
                    styles["BodyCustom"]
                ))
                recommendation_number += 1

        else:
            elements.append(_paragraph(
                "Collect additional information and verify this "
                "domain before making a final accessibility decision.",
                styles["BodyCustom"]
            ))

    if gap_count == 0 and unknown_count == 0:
        elements.append(_paragraph(
            "All six domains have positive conclusions under "
            "the configured assessment rules. Periodic review "
            "is still recommended.",
            styles["BodyCustom"]
        ))

    elements.append(Spacer(1, 9 * mm))
    elements.append(HRFlowable(
        width="100%",
        thickness=1,
        color=TEAL,
        spaceAfter=10,
    ))

    elements.append(_paragraph(
        "FINAL CONCLUSION",
        styles["Section"]
    ))

    elements.append(_paragraph(
        f"<b>{_clean(overall)}</b>",
        styles["BodyCustom"]
    ))

    elements.append(_paragraph(
        "This report is generated by an academic expert-system "
        "prototype. Its findings depend on the information "
        "provided and the rules configured in the system. "
        "It is not a legal accessibility certification or "
        "a substitute for a professional on-site audit.",
        styles["SmallCustom"]
    ))

    # --------------------------------------------------------
    # HEADER AND FOOTER
    # --------------------------------------------------------

    def add_page_details(canvas, document):
        canvas.saveState()

        page_width, page_height = A4

        if document.page > 1:
            canvas.setStrokeColor(TEAL)
            canvas.setLineWidth(1)
            canvas.line(
                18 * mm,
                page_height - 14 * mm,
                page_width - 18 * mm,
                page_height - 14 * mm,
            )

            canvas.setFont("Helvetica-Bold", 8)
            canvas.setFillColor(NAVY)
            canvas.drawString(
                18 * mm,
                page_height - 11 * mm,
                "ACCESSABLE"
            )

            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(GREY)
            canvas.drawRightString(
                page_width - 18 * mm,
                10 * mm,
                f"Page {document.page}"
            )

            canvas.drawString(
                18 * mm,
                10 * mm,
                "Intelligent Accessibility Assessment"
            )

            canvas.setStrokeColor(colors.HexColor("#DCE4EC"))
            canvas.line(
                18 * mm,
                15 * mm,
                page_width - 18 * mm,
                15 * mm,
            )

        canvas.restoreState()

    doc.build(
        elements,
        onFirstPage=add_page_details,
        onLaterPages=add_page_details,
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
