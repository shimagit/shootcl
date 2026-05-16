from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import pptx.util as util

# Color palette
C_ORANGE   = RGBColor(0xFF, 0x6B, 0x35)   # accent
C_YELLOW   = RGBColor(0xFF, 0xD1, 0x66)   # highlight
C_NAVY     = RGBColor(0x1A, 0x2E, 0x4A)   # heading text
C_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
C_LIGHT_BG = RGBColor(0xFD, 0xF6, 0xEC)   # warm white bg
C_DARK_TXT = RGBColor(0x2D, 0x2D, 0x2D)
C_RED      = RGBColor(0xE0, 0x30, 0x30)   # danger color
C_GREEN    = RGBColor(0x27, 0xAE, 0x60)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


def new_prs():
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_layout(prs):
    return prs.slide_layouts[6]  # completely blank


def set_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, color: RGBColor, alpha=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_textbox(slide, left, top, width, height,
                text, font_size, color: RGBColor,
                bold=False, align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.color.rgb = color
    run.font.bold = bold
    return txBox


def add_para(tf, text, font_size, color, bold=False, align=PP_ALIGN.LEFT, space_before=0):
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.color.rgb = color
    run.font.bold = bold
    return p


def header_bar(slide, title_text, subtitle_text=""):
    """Orange header bar at top."""
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.4), C_ORANGE)
    add_textbox(slide, Inches(0.4), Inches(0.1), Inches(12), Inches(0.8),
                title_text, 28, C_WHITE, bold=True, align=PP_ALIGN.LEFT)
    if subtitle_text:
        add_textbox(slide, Inches(0.4), Inches(0.85), Inches(12), Inches(0.45),
                    subtitle_text, 16, C_YELLOW, bold=False, align=PP_ALIGN.LEFT)


def slide_number_tag(slide, num, total=12):
    add_textbox(slide, Inches(12.1), Inches(7.1), Inches(1.1), Inches(0.35),
                f"{num} / {total}", 11, C_ORANGE, align=PP_ALIGN.RIGHT)


def bullet_box(slide, items, left, top, width, height,
                font_size=20, color=C_DARK_TXT, marker="▶ "):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(6)
        run = p.add_run()
        run.text = marker + item
        run.font.size = Pt(font_size)
        run.font.color.rgb = color


# ─────────────────────────────────────────────────────────────
# Slide builders
# ─────────────────────────────────────────────────────────────

def slide01_title(prs):
    """タイトルスライド"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_NAVY)

    # decorative rectangles
    add_rect(slide, 0, 0, SLIDE_W, Inches(0.25), C_ORANGE)
    add_rect(slide, 0, Inches(7.25), SLIDE_W, Inches(0.25), C_ORANGE)
    add_rect(slide, 0, Inches(1.8), SLIDE_W, Inches(3.8), RGBColor(0x22, 0x3A, 0x5E))

    # lightning bolt emoji area (text-based)
    add_textbox(slide, Inches(0.5), Inches(1.5), Inches(12.3), Inches(0.7),
                "⚡  電気のキホン、一緒に学ぼう！  ⚡",
                36, C_YELLOW, bold=True, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(1.0), Inches(2.6), Inches(11.3), Inches(0.6),
                "〜 生産設備の電気配線を安全に扱うために 〜",
                22, C_WHITE, bold=False, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(1.0), Inches(3.5), Inches(11.3), Inches(0.5),
                "電気基礎研修  第1回",
                18, C_YELLOW, bold=True, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(1.0), Inches(6.5), Inches(11.3), Inches(0.5),
                "難しくないです！ 一緒に楽しく学んでいきましょう😊",
                16, RGBColor(0xAA, 0xCC, 0xFF), align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 1)
    return slide


def slide02_agenda(prs):
    """今日のゴールと流れ"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "今日のゴールと流れ", "この1枚でセッション全体を把握しよう")

    # Goal box
    add_rect(slide, Inches(0.4), Inches(1.6), Inches(12.5), Inches(1.0), C_YELLOW)
    add_textbox(slide, Inches(0.5), Inches(1.65), Inches(12.3), Inches(0.85),
                "🎯  今日終わったら… オームの法則（V＝IR）が使えるようになります！",
                20, C_NAVY, bold=True, align=PP_ALIGN.LEFT)

    steps = [
        ("①  ⚡ 電気の危険性を知る",        Inches(0.5),  Inches(2.8)),
        ("②  💧 電気って何？（水のたとえ）", Inches(0.5),  Inches(3.5)),
        ("③  🔑 3つのキーワード（V・A・Ω）", Inches(0.5),  Inches(4.2)),
        ("④  📐 オームの法則 V＝IR",         Inches(6.8),  Inches(2.8)),
        ("⑤  ✏️ 計算問題に挑戦！",           Inches(6.8),  Inches(3.5)),
        ("⑥  📝 まとめ＋次回予告",            Inches(6.8),  Inches(4.2)),
    ]
    for txt, l, t in steps:
        add_rect(slide, l, t, Inches(6.1), Inches(0.55), C_ORANGE)
        add_textbox(slide, l + Inches(0.1), t + Inches(0.05),
                    Inches(5.9), Inches(0.5), txt, 18, C_WHITE, bold=True)

    add_textbox(slide, Inches(0.4), Inches(5.1), Inches(12.5), Inches(0.45),
                "「難しそう…」と思わなくて大丈夫！ たとえ話を使って、やさしく解説します😊",
                16, C_DARK_TXT, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 2)


def slide03_safety(prs):
    """電気の危険性"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)

    # Red header
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.4), C_RED)
    add_textbox(slide, Inches(0.4), Inches(0.1), Inches(12), Inches(0.8),
                "⚠️  まず最初に：電気は危ない！", 28, C_WHITE, bold=True)
    add_textbox(slide, Inches(0.4), Inches(0.85), Inches(12), Inches(0.45),
                "知識がある人ほど、安全に扱えます", 16, C_YELLOW, bold=True)

    risks = [
        ("感電（電撃）", "電気が体を流れると筋肉が収縮・心停止のリスクあり"),
        ("火災・爆発",   "配線ミス・ショートが原因で火災につながることも"),
        ("設備破損",     "誤配線で高価な設備が壊れてしまう場合がある"),
    ]
    for i, (title, desc) in enumerate(risks):
        top = Inches(1.6) + i * Inches(1.3)
        add_rect(slide, Inches(0.4), top, Inches(12.5), Inches(1.1), RGBColor(0xFF, 0xEE, 0xEE))
        add_rect(slide, Inches(0.4), top, Inches(0.15), Inches(1.1), C_RED)
        add_textbox(slide, Inches(0.7), top + Inches(0.05),
                    Inches(4.0), Inches(0.5), f"🔴  {title}", 20, C_RED, bold=True)
        add_textbox(slide, Inches(0.7), top + Inches(0.52),
                    Inches(12.0), Inches(0.5), desc, 17, C_DARK_TXT)

    # positive close
    add_rect(slide, Inches(0.4), Inches(5.6), Inches(12.5), Inches(0.7), C_GREEN)
    add_textbox(slide, Inches(0.5), Inches(5.65), Inches(12.3), Inches(0.55),
                "✅  正しい知識を身につければ、安全に・自信を持って作業できます！",
                18, C_WHITE, bold=True, align=PP_ALIGN.CENTER)

    # NG examples
    add_textbox(slide, Inches(0.4), Inches(6.4), Inches(12.5), Inches(0.45),
                "NG例：濡れた手で触る ／ むき出しの配線を素手でつかむ ／ 電源を切らずに作業する",
                14, C_RED, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 3)


def slide04_what_is_electricity(prs):
    """そもそも電気って何？"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "そもそも電気って何？", "むずかしく考えなくてOK！")

    add_textbox(slide, Inches(0.4), Inches(1.55), Inches(12.5), Inches(0.5),
                "電気 ＝ 電子（ちいさな粒）が導線の中を流れる現象",
                22, C_NAVY, bold=True)

    # analogy box
    add_rect(slide, Inches(0.4), Inches(2.2), Inches(12.5), Inches(3.2), RGBColor(0xE8, 0xF4, 0xFF))
    add_textbox(slide, Inches(0.6), Inches(2.3), Inches(12.1), Inches(0.5),
                "💧  川の水で考えてみよう！", 20, C_NAVY, bold=True)

    comparisons = [
        ("川・水路", "導線（電線）"),
        ("水（流れるもの）", "電子（流れるもの）"),
        ("水位の高さ・水圧", "電圧（V）"),
        ("流れる水の量",     "電流（A）"),
        ("川幅・石のつまり", "抵抗（Ω）"),
    ]

    for i, (left_txt, right_txt) in enumerate(comparisons):
        top = Inches(2.85) + i * Inches(0.47)
        add_textbox(slide, Inches(0.7),  top, Inches(4.5), Inches(0.42),
                    f"💧  {left_txt}", 17, RGBColor(0x21, 0x6E, 0xAB))
        add_textbox(slide, Inches(5.5),  top, Inches(0.7), Inches(0.42),
                    "→", 20, C_ORANGE, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(6.4),  top, Inches(5.5), Inches(0.42),
                    f"⚡  {right_txt}", 17, C_NAVY, bold=True)

    add_textbox(slide, Inches(0.4), Inches(5.6), Inches(12.5), Inches(0.6),
                "この「川のたとえ」を頭に入れておくと、電気がグッとわかりやすくなります！",
                17, C_DARK_TXT, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 4)


def slide05_three_keywords(prs):
    """3つのキーワード"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "3つのキーワードを覚えよう", "この3つさえわかれば電気の基本はOK！")

    keywords = [
        ("電圧",  "V（ボルト）",   "電気を押し出す力",    C_ORANGE,               "💪"),
        ("電流",  "A（アンペア）", "実際に流れる量",      RGBColor(0x21, 0x96, 0xF3), "🌊"),
        ("抵抗",  "Ω（オーム）",   "流れにくさ",          RGBColor(0x43, 0xA0, 0x47), "🚧"),
    ]

    for i, (name, unit, desc, color, icon) in enumerate(keywords):
        left = Inches(0.4) + i * Inches(4.35)
        top  = Inches(1.7)

        add_rect(slide, left, top, Inches(4.0), Inches(4.4), color)
        add_textbox(slide, left, top + Inches(0.15), Inches(4.0), Inches(0.7),
                    icon, 36, C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(slide, left, top + Inches(0.9), Inches(4.0), Inches(0.65),
                    name, 30, C_WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(slide, left, top + Inches(1.55), Inches(4.0), Inches(0.55),
                    unit, 22, C_YELLOW, bold=True, align=PP_ALIGN.CENTER)
        add_rect(slide, left + Inches(0.2), top + Inches(2.2), Inches(3.6), Inches(0.03),
                 RGBColor(0xFF, 0xFF, 0xFF))
        add_textbox(slide, left, top + Inches(2.35), Inches(4.0), Inches(0.55),
                    desc, 20, C_WHITE, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(0.4), Inches(6.3), Inches(12.5), Inches(0.5),
                "次のスライドで1つずつ、水のたとえで解説します！",
                17, C_DARK_TXT, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 5)


def slide06_voltage(prs):
    """電圧"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "電圧（V：ボルト）＝ 水を押し出す力", "まずは「押す力」のイメージを掴もう")

    add_textbox(slide, Inches(0.4), Inches(1.55), Inches(12.5), Inches(0.5),
                "💪  電圧＝電気を押し出す強さ　　高いほど、強く電気を送り出せる",
                20, C_NAVY, bold=True)

    # Analogy
    add_rect(slide, Inches(0.4), Inches(2.15), Inches(12.5), Inches(1.3), RGBColor(0xE8, 0xF4, 0xFF))
    add_textbox(slide, Inches(0.6), Inches(2.25), Inches(12.0), Inches(0.45),
                "💧  川のたとえ：「ダムの高さ」や「水圧」がそのまま電圧のイメージ！",
                18, RGBColor(0x21, 0x6E, 0xAB), bold=True)
    add_textbox(slide, Inches(0.6), Inches(2.72), Inches(12.0), Inches(0.6),
                "高い所から水が落ちる＝勢いよく流れる  ／  電圧が高い＝電気が強く流れる",
                17, C_DARK_TXT)

    # Examples
    add_textbox(slide, Inches(0.4), Inches(3.6), Inches(12.5), Inches(0.45),
                "📌  身近な電圧の例", 19, C_ORANGE, bold=True)

    examples = [
        ("乾電池（単3）",   "1.5 V",  C_GREEN),
        ("スマートフォン充電", "5 V",   RGBColor(0x21, 0x96, 0xF3)),
        ("家庭用コンセント", "100 V",  C_ORANGE),
        ("工場・生産設備",   "200 V ～", C_RED),
    ]
    for i, (label, val, color) in enumerate(examples):
        left = Inches(0.4) + i * Inches(3.1)
        add_rect(slide, left, Inches(4.1), Inches(2.85), Inches(1.3), color)
        add_textbox(slide, left, Inches(4.15), Inches(2.85), Inches(0.6),
                    label, 15, C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(slide, left, Inches(4.7), Inches(2.85), Inches(0.6),
                    val,   26, C_WHITE, bold=True, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(0.4), Inches(5.6), Inches(12.5), Inches(0.6),
                "⚠️  工場では200V以上を扱うことも。高電圧＝それだけ危険が大きい！",
                17, C_RED, bold=True, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 6)


def slide07_current(prs):
    """電流"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "電流（A：アンペア）＝ 実際に流れる量", "「どれだけ流れているか」を表す")

    add_textbox(slide, Inches(0.4), Inches(1.55), Inches(12.5), Inches(0.5),
                "🌊  電流＝電気の流れる量　　大きいほど、たくさんの電気が流れている",
                20, C_NAVY, bold=True)

    add_rect(slide, Inches(0.4), Inches(2.15), Inches(12.5), Inches(1.3), RGBColor(0xE8, 0xF4, 0xFF))
    add_textbox(slide, Inches(0.6), Inches(2.25), Inches(12.0), Inches(0.45),
                "💧  川のたとえ：「1秒間に流れる水の量（リットル/秒）」が電流のイメージ！",
                18, RGBColor(0x21, 0x6E, 0xAB), bold=True)
    add_textbox(slide, Inches(0.6), Inches(2.72), Inches(12.0), Inches(0.6),
                "川の流量が多い＝水がたくさん流れている　／　電流が大きい＝電気がたくさん流れている",
                17, C_DARK_TXT)

    add_textbox(slide, Inches(0.4), Inches(3.6), Inches(12.5), Inches(0.45),
                "📌  身近な電流の例", 19, RGBColor(0x21, 0x96, 0xF3), bold=True)

    examples2 = [
        ("スマホ充電",    "約 1 A",    RGBColor(0x21, 0x96, 0xF3)),
        ("家庭用電子レンジ", "約 15 A",  C_ORANGE),
        ("工場モーター",  "数十 A ～",  C_RED),
    ]
    for i, (label, val, color) in enumerate(examples2):
        left = Inches(0.4) + i * Inches(4.1)
        add_rect(slide, left, Inches(4.1), Inches(3.8), Inches(1.3), color)
        add_textbox(slide, left, Inches(4.15), Inches(3.8), Inches(0.6),
                    label, 17, C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(slide, left, Inches(4.7), Inches(3.8), Inches(0.6),
                    val,   24, C_WHITE, bold=True, align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(0.4), Inches(5.6), Inches(12.5), Inches(0.7),
                "⚠️  感電の危険度は「電圧」より「電流」が決め手！\n     わずか 0.1A（100mA）でも心臓に達すると命に関わります",
                17, C_RED, bold=True)

    slide_number_tag(slide, 7)


def slide08_resistance(prs):
    """抵抗"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "抵抗（Ω：オーム）＝ 流れにくさ", "電気の「流れにくさ」を表す値")

    add_textbox(slide, Inches(0.4), Inches(1.55), Inches(12.5), Inches(0.5),
                "🚧  抵抗＝電気の流れを妨げるもの　　大きいほど、電気が流れにくい",
                20, C_NAVY, bold=True)

    add_rect(slide, Inches(0.4), Inches(2.15), Inches(12.5), Inches(1.3), RGBColor(0xE8, 0xF4, 0xFF))
    add_textbox(slide, Inches(0.6), Inches(2.25), Inches(12.0), Inches(0.45),
                "💧  川のたとえ：「パイプが細い・石が詰まっている」状態が抵抗のイメージ！",
                18, RGBColor(0x21, 0x6E, 0xAB), bold=True)
    add_textbox(slide, Inches(0.6), Inches(2.72), Inches(12.0), Inches(0.6),
                "パイプが細い＝水が流れにくい　／　抵抗が大きい＝電気が流れにくい",
                17, C_DARK_TXT)

    add_textbox(slide, Inches(0.4), Inches(3.6), Inches(12.5), Inches(0.45),
                "📌  実際の設備で使われる「抵抗」の例", 19, RGBColor(0x43, 0xA0, 0x47), bold=True)

    r_examples = [
        ("抵抗器（部品）", "電流を一定に制限する小さな部品"),
        ("電球・ヒーター", "光や熱を出す＝抵抗が大きい"),
        ("配線（電線）",   "ほぼゼロΩ。電気を素直に流す"),
    ]
    for i, (label, desc) in enumerate(r_examples):
        top = Inches(4.15) + i * Inches(0.6)
        add_rect(slide, Inches(0.4), top, Inches(12.5), Inches(0.52), RGBColor(0xE8, 0xF5, 0xE9))
        add_textbox(slide, Inches(0.55), top + Inches(0.05), Inches(3.5), Inches(0.42),
                    f"🔹 {label}", 17, RGBColor(0x43, 0xA0, 0x47), bold=True)
        add_textbox(slide, Inches(4.2), top + Inches(0.05), Inches(8.5), Inches(0.42),
                    desc, 17, C_DARK_TXT)

    add_textbox(slide, Inches(0.4), Inches(6.4), Inches(12.5), Inches(0.45),
                "抵抗を知ることで「どこに電気が流れているか」が見えるようになります！",
                16, C_DARK_TXT, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 8)


def slide09_ohms_law(prs):
    """オームの法則"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "オームの法則：3つをつなぐ公式", "V・A・Ω の関係を一発で表せる！")

    # Formula
    add_rect(slide, Inches(3.5), Inches(1.6), Inches(6.3), Inches(1.5), C_ORANGE)
    add_textbox(slide, Inches(3.5), Inches(1.65), Inches(6.3), Inches(1.4),
                "V  ＝  I  ×  R",
                44, C_WHITE, bold=True, align=PP_ALIGN.CENTER)

    # Labels
    labels = [
        (Inches(3.7),  "V＝電圧（ボルト）",   C_ORANGE),
        (Inches(6.7),  "I＝電流（アンペア）",  RGBColor(0x21, 0x96, 0xF3)),
        (Inches(9.5),  "R＝抵抗（オーム）",    RGBColor(0x43, 0xA0, 0x47)),
    ]
    for left, txt, color in labels:
        add_textbox(slide, left, Inches(3.25), Inches(3.0), Inches(0.45),
                    txt, 16, color, bold=True, align=PP_ALIGN.CENTER)

    # Triangle
    add_rect(slide, Inches(0.4), Inches(1.8), Inches(2.8), Inches(3.5), RGBColor(0xFD, 0xF0, 0xE0))
    add_textbox(slide, Inches(0.4), Inches(1.85), Inches(2.8), Inches(0.5),
                "VIRトライアングル", 14, C_ORANGE, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.4), Inches(2.35), Inches(2.8), Inches(2.5),
                "    V\n━━━━━\n I  ×  R",
                22, C_NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.4), Inches(4.6), Inches(2.8), Inches(0.65),
                "求めたい文字を\n指で隠すと式が出る！",
                13, C_DARK_TXT, align=PP_ALIGN.CENTER)

    # Derived formulas
    derived = [
        ("Vを求めるとき", "V = I × R"),
        ("Iを求めるとき", "I = V ÷ R"),
        ("Rを求めるとき", "R = V ÷ I"),
    ]
    for i, (label, formula) in enumerate(derived):
        top = Inches(3.8) + i * Inches(0.75)
        add_rect(slide, Inches(3.5), top, Inches(9.2), Inches(0.65), RGBColor(0xFF, 0xF3, 0xE0))
        add_textbox(slide, Inches(3.6), top + Inches(0.07), Inches(3.8), Inches(0.5),
                    label, 17, C_DARK_TXT)
        add_textbox(slide, Inches(7.5), top + Inches(0.07), Inches(4.5), Inches(0.5),
                    formula, 20, C_ORANGE, bold=True)

    add_textbox(slide, Inches(0.4), Inches(6.4), Inches(12.5), Inches(0.45),
                "3つのうち2つがわかれば、残り1つは必ず計算で求められます！",
                17, C_NAVY, bold=True, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 9)


def slide10_quiz(prs):
    """計算問題"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "一緒に解いてみよう！", "さあ、オームの法則を使ってみましょう")

    add_rect(slide, Inches(0.4), Inches(1.6), Inches(12.5), Inches(2.2), RGBColor(0xE3, 0xF2, 0xFD))
    add_textbox(slide, Inches(0.6), Inches(1.7), Inches(12.0), Inches(0.5),
                "✏️  問題①", 22, RGBColor(0x21, 0x6E, 0xAB), bold=True)
    add_textbox(slide, Inches(0.6), Inches(2.25), Inches(12.0), Inches(0.8),
                "抵抗 R＝10Ω、電流 I＝2A のとき、電圧 V は？",
                26, C_NAVY, bold=True)
    add_textbox(slide, Inches(0.6), Inches(3.05), Inches(12.0), Inches(0.55),
                "V ＝ I × R ＝ ２ × 10 ＝ ？ V",
                22, C_ORANGE)

    add_textbox(slide, Inches(0.4), Inches(3.95), Inches(12.5), Inches(0.45),
                "まず自分で考えてみてください！ （答えは次のスライドで）",
                18, C_DARK_TXT, align=PP_ALIGN.CENTER)

    add_rect(slide, Inches(0.4), Inches(4.55), Inches(12.5), Inches(2.0), RGBColor(0xF3, 0xE5, 0xF5))
    add_textbox(slide, Inches(0.6), Inches(4.65), Inches(12.0), Inches(0.5),
                "✏️  問題②（応用）", 22, RGBColor(0x7B, 0x1F, 0xA2), bold=True)
    add_textbox(slide, Inches(0.6), Inches(5.2), Inches(12.0), Inches(0.75),
                "電圧 V＝100V、電流 I＝5A のとき、抵抗 R は？",
                26, C_NAVY, bold=True)
    add_textbox(slide, Inches(0.6), Inches(5.95), Inches(12.0), Inches(0.45),
                "R ＝ V ÷ I ＝ 100 ÷ 5 ＝ ？ Ω",
                22, RGBColor(0x7B, 0x1F, 0xA2))

    slide_number_tag(slide, 10)


def slide11_answer(prs):
    """答え合わせ"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_LIGHT_BG)
    header_bar(slide, "答え合わせ＆解説", "できましたか？")

    # Answer 1
    add_rect(slide, Inches(0.4), Inches(1.6), Inches(12.5), Inches(2.4), RGBColor(0xE3, 0xF2, 0xFD))
    add_textbox(slide, Inches(0.6), Inches(1.7), Inches(12.0), Inches(0.5),
                "問題① の答え", 20, RGBColor(0x21, 0x6E, 0xAB), bold=True)
    add_textbox(slide, Inches(0.6), Inches(2.2), Inches(5.5), Inches(0.55),
                "V ＝ I × R ＝ 2 × 10",
                22, C_DARK_TXT)
    add_rect(slide, Inches(6.2), Inches(2.1), Inches(5.8), Inches(0.8), C_ORANGE)
    add_textbox(slide, Inches(6.2), Inches(2.15), Inches(5.8), Inches(0.7),
                "答え：V ＝ 20 V", 26, C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.6), Inches(3.05), Inches(12.0), Inches(0.8),
                "💡 ポイント：VIRトライアングルで「V」を求めるとき、I と R をかけ算するだけ！",
                16, C_DARK_TXT)

    # Answer 2
    add_rect(slide, Inches(0.4), Inches(4.1), Inches(12.5), Inches(2.4), RGBColor(0xF3, 0xE5, 0xF5))
    add_textbox(slide, Inches(0.6), Inches(4.2), Inches(12.0), Inches(0.5),
                "問題② の答え", 20, RGBColor(0x7B, 0x1F, 0xA2), bold=True)
    add_textbox(slide, Inches(0.6), Inches(4.7), Inches(5.5), Inches(0.55),
                "R ＝ V ÷ I ＝ 100 ÷ 5",
                22, C_DARK_TXT)
    add_rect(slide, Inches(6.2), Inches(4.6), Inches(5.8), Inches(0.8), RGBColor(0x7B, 0x1F, 0xA2))
    add_textbox(slide, Inches(6.2), Inches(4.65), Inches(5.8), Inches(0.7),
                "答え：R ＝ 20 Ω", 26, C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.6), Inches(5.55), Inches(12.0), Inches(0.8),
                "💡 ポイント：VIRトライアングルで「R」を隠すと、V ÷ I が残ります！",
                16, C_DARK_TXT)

    add_textbox(slide, Inches(0.4), Inches(6.5), Inches(12.5), Inches(0.45),
                "どちらも同じ「20」という数字。数字は偶然ではなく、法則の美しさです😊",
                16, C_ORANGE, bold=True, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 11)


def slide12_summary(prs):
    """まとめ＋次回予告"""
    slide = prs.slides.add_slide(blank_layout(prs))
    set_bg(slide, C_NAVY)

    add_rect(slide, 0, 0, SLIDE_W, Inches(0.25), C_ORANGE)

    add_textbox(slide, Inches(0.4), Inches(0.3), Inches(12.5), Inches(0.6),
                "📝  今日のまとめ", 26, C_YELLOW, bold=True)

    summary_items = [
        ("⚡ 電気は危険！",        "知識を持って安全に扱うことが大前提"),
        ("💧 水のたとえで考える", "電圧＝水圧 ／ 電流＝流量 ／ 抵抗＝詰まり"),
        ("🔑 3つのキーワード",    "電圧（V） ／ 電流（A） ／ 抵抗（Ω）"),
        ("📐 オームの法則",        "V ＝ I × R　2つわかれば残り1つは計算で！"),
    ]
    for i, (title, desc) in enumerate(summary_items):
        top = Inches(1.1) + i * Inches(1.0)
        add_rect(slide, Inches(0.4), top, Inches(12.5), Inches(0.85), RGBColor(0x22, 0x3A, 0x5E))
        add_textbox(slide, Inches(0.55), top + Inches(0.07), Inches(3.5), Inches(0.45),
                    title, 18, C_YELLOW, bold=True)
        add_textbox(slide, Inches(4.2), top + Inches(0.07), Inches(8.5), Inches(0.45),
                    desc,  18, C_WHITE)

    # Next session
    add_rect(slide, Inches(0.4), Inches(5.3), Inches(12.5), Inches(0.9), C_ORANGE)
    add_textbox(slide, Inches(0.6), Inches(5.35), Inches(12.0), Inches(0.45),
                "🔜  次回予告：実際の配線図（回路図）の読み方を学びます！",
                19, C_WHITE, bold=True)
    add_textbox(slide, Inches(0.6), Inches(5.8), Inches(12.0), Inches(0.35),
                "今日学んだ V・I・R が、現場の図面でどう使われているか見てみましょう",
                15, C_WHITE)

    add_textbox(slide, Inches(0.4), Inches(6.35), Inches(12.5), Inches(0.6),
                "電気が少し身近になりましたか？　お疲れさまでした！  ⚡😊",
                20, C_YELLOW, bold=True, align=PP_ALIGN.CENTER)

    slide_number_tag(slide, 12)


# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────
def main():
    prs = new_prs()
    slide01_title(prs)
    slide02_agenda(prs)
    slide03_safety(prs)
    slide04_what_is_electricity(prs)
    slide05_three_keywords(prs)
    slide06_voltage(prs)
    slide07_current(prs)
    slide08_resistance(prs)
    slide09_ohms_law(prs)
    slide10_quiz(prs)
    slide11_answer(prs)
    slide12_summary(prs)

    out = "/home/user/shootcl/電気基礎研修_第1回.pptx"
    prs.save(out)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
