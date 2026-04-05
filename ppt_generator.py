import io
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


def hex_to_rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def add_bmc_block(
    slide,
    title: str,
    items: list,
    left: float,
    top: float,
    width: float,
    height: float,
    header_hex: str,
    body_hex: str,
):
    """Add a single BMC block: colored header + bulleted content body."""
    header_color = hex_to_rgb(header_hex)
    body_color = hex_to_rgb(body_hex)

    l, t, w, h = Inches(left), Inches(top), Inches(width), Inches(height)
    header_h = Inches(0.35)

    # --- body background rectangle ---
    body_shape = slide.shapes.add_shape(1, l, t, w, h)
    body_shape.fill.solid()
    body_shape.fill.fore_color.rgb = body_color
    body_shape.line.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)
    body_shape.text_frame.text = ""

    # --- header rectangle ---
    hdr = slide.shapes.add_shape(1, l, t, w, header_h)
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = header_color
    hdr.line.color.rgb = header_color  # same color → invisible border

    tf = hdr.text_frame
    tf.margin_top = Inches(0.04)
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = title
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    run.font.size = Pt(8)
    run.font.bold = True

    # --- content text box ---
    pad = Inches(0.07)
    txBox = slide.shapes.add_textbox(
        l + pad,
        t + header_h + pad,
        w - 2 * pad,
        h - header_h - 2 * pad,
    )
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = f"\u2022  {item}"
        run.font.size = Pt(6.5)
        run.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
        p.space_before = Pt(2)


def create_bmc_ppt(company_name: str, bmc: dict) -> bytes:
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout

    # ── slide title ────────────────────────────────────────────────────────
    title_box = slide.shapes.add_textbox(
        Inches(0), Inches(0), Inches(13.33), Inches(0.62)
    )
    tf = title_box.text_frame
    tf.margin_top = Inches(0.06)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = f"{company_name}  \u2014  Business Model Canvas"
    run.font.size = Pt(20)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    # ── layout constants (all in inches) ─────────────────────────────────
    BX = 0.05           # left/right margin
    BY = 0.65           # top of BMC grid (below title)
    CW = (13.33 - 2 * BX) / 5   # column width ≈ 2.646"
    UH = 4.10           # upper section height
    IH = UH / 2         # inner row height ≈ 2.05"
    LH = 7.5 - BY - UH - 0.05   # lower section height ≈ 2.70"
    HW = (13.33 - 2 * BX) / 2   # half width for cost / revenue

    # ── block definitions ────────────────────────────────────────────────
    #   (title, items,  left,       top,       w,   h,   header, body)
    blocks = [
        (
            "Key Partners",
            bmc.get("key_partners", []),
            BX, BY, CW, UH,
            "#1ABC9C", "#E8F8F5",
        ),
        (
            "Key Activities",
            bmc.get("key_activities", []),
            BX + CW, BY, CW, IH,
            "#E67E22", "#FEF9E7",
        ),
        (
            "Key Resources",
            bmc.get("key_resources", []),
            BX + CW, BY + IH, CW, IH,
            "#D35400", "#FDF2E9",
        ),
        (
            "Value Proposition",
            bmc.get("value_propositions", []),
            BX + 2 * CW, BY, CW, UH,
            "#27AE60", "#EAFAF1",
        ),
        (
            "Customer Relationships",
            bmc.get("customer_relationships", []),
            BX + 3 * CW, BY, CW, IH,
            "#9B59B6", "#F5EEF8",
        ),
        (
            "Channels",
            bmc.get("channels", []),
            BX + 3 * CW, BY + IH, CW, IH,
            "#8E44AD", "#F2EAF7",
        ),
        (
            "Customer Segments",
            bmc.get("customer_segments", []),
            BX + 4 * CW, BY, CW, UH,
            "#2980B9", "#EBF5FB",
        ),
        (
            "Cost Structure",
            bmc.get("cost_structure", []),
            BX, BY + UH, HW, LH,
            "#C0392B", "#FDEDEC",
        ),
        (
            "Revenue Streams",
            bmc.get("revenue_streams", []),
            BX + HW, BY + UH, HW, LH,
            "#16A085", "#E8F8F5",
        ),
    ]

    for title, items, left, top, width, height, hdr_hex, body_hex in blocks:
        add_bmc_block(slide, title, items, left, top, width, height, hdr_hex, body_hex)

    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()
