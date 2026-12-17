#!/usr/bin/env python3
"""Build the Anchor quick training PPTX and matching PDF using the local venv.

Read the training password from stdin; private outputs go to ignored tmp/.
Uses python-pptx and Pillow already installed in .venv.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tmp" / "anchor-training"
OUT.mkdir(parents=True, exist_ok=True)
PASSWORD = sys.stdin.readline().strip()
if not PASSWORD:
    raise SystemExit("Provide the admin training password through stdin")

BG, WHITE, MUTED, ACCENT = "101C2B", "F5F7FA", "B9C8D9", "53D2B1"
FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
shots = ROOT / "docs/assets/screenshots"
traffic = OUT / "traffic-upload.jpg"

slides = [
    ("BNI Anchor 管理員快速教學", "登入 · 上傳會員紅綠燈 · 手動 check-in", [
        "對象：BNI Anchor 管理員／當值接待同事",
        "完成後，你可以上傳每月 Excel，並為參加者手動簽到。",
        "本教學包含登入資料，請只交予獲授權同事。",
        "2026 年 12 月版",
    ], None, "01 / START"),
    ("01  登入管理後台", "先確認網址，再輸入 Anchor 帳號", [
        "網址：https://bni-anchor-checkin.vercel.app/admin",
        "AdminLogin / Username：anchor",
        f"AdminPassword / Password：{PASSWORD}",
        "按「登入」，等候管理後台載入。",
        "登入後確認頁面顯示「BNI Anchor」及「Admin · anchor」。",
    ], shots / "login-anchor-01-form.png", "LOGIN"),
    ("02  認識管理首頁", "先確認當前活動，再選擇功能", [
        "「選擇功能」上方會顯示當前活動名稱及日期。",
        "上傳 Excel：按「會員紅綠燈」。",
        "手動 check-in：按「手動輸入」。",
        "核對結果：按「即時報告」或「出席報表／匯出」。",
        "如活動日期不正確，先到「活動管理」切換。",
    ], shots / "login-anchor-02-dashboard.png", "ADMIN HOME"),
    ("03  上傳會員紅綠燈", "準備 BNI Member Traffic Light Excel（.xlsx）", [
        "在管理首頁按「會員紅綠燈」。",
        "點擊黃色虛線上傳區，選擇 Excel；亦可直接拖放檔案。",
        "使用 .xlsx 原始報表，唔好用 PDF 或螢幕截圖代替。",
        "等候「匯入中…」完成，檢查報表期間、會員人數及分數。",
        "如有「對唔到名」，核對 Excel 姓名與會員名單。",
    ], traffic, "TRAFFIC LIGHT / UPLOAD"),
    ("04  核對紅綠燈與歷史記錄", "上傳完成後，確認你正查看哪一份報告", [
        "「上傳歷史」會列出檔名、上傳時間、人數及「最新」標記。",
        "按其中一份歷史報告，可以查看該期統計。",
        "再上傳同一月份會新增歷史記錄；人數唔會累加。",
        "查看舊報告唔會改寫會員狀態；最新上傳才會更新 standing。",
        "可按綠／黃／紅／黑燈篩選，再選會員查看明細。",
    ], None, "TRAFFIC LIGHT / REVIEW"),
    ("05  手動 check-in：打名搜尋", "管理首頁 → 手動輸入 → 批量輸入", [
        "確認畫面上方當前活動嘅名稱及日期。",
        "勾選要顯示嘅類別：會員、嘉賓、觀察員。",
        "在「搜尋姓名 Search name」輸入中文或英文姓名。",
        "支援部分姓名；英文不分大小寫，清空搜尋可顯示全部。",
        "已簽到／已出席項目會變淡及停用，無法再次勾選。",
    ], None, "MANUAL CHECK-IN / SEARCH"),
    ("06  勾選並提交簽到", "揀人 → 核對時間 → 批量簽到／標記出席", [
        "勾選正確姓名，可選一位或多位；留意會員／嘉賓類別。",
        "搜尋其他姓名時，之前嘅選取會保留；核對「已選」人數。",
        "核對「簽到時間」，按「批量簽到／標記出席」。",
        "等候成功通知；完成後名單會更新，已簽到項目會停用。",
        "觀察員只標記出席，不記錄簽到時間。",
        "其他同事剛完成簽到時，可按「重新載入」取得最新狀態。",
    ], None, "MANUAL CHECK-IN / SUBMIT"),
    ("07  臨時來賓／單筆輸入", "名單搵唔到人時，先核對類別及姓名", [
        "切換「單筆輸入」，選會員、嘉賓或觀察員。",
        "填寫「姓名」及「專業領域」；嘉賓可選身份及邀請人。",
        "嘉賓 Walk-in 開啟：新增並即時簽到。",
        "嘉賓 Walk-in 關閉：只加入名單，不會簽到。",
        "觀察員可選「標記出席」；核對後按確認按鈕。",
        "已在名單嘅人，建議用批量輸入搜尋並勾選。",
    ], None, "MANUAL CHECK-IN / WALK-IN"),
    ("08  返回首頁及核對結果", "完成操作後，返回管理首頁再揀下一個功能", [
        "在會員紅綠燈，按頂部「← 返回首頁」。",
        "亦可按下方「← 返回管理首頁」。",
        "兩個按鈕都會返回 /admin「選擇功能」主頁。",
        "簽到後到「即時報告」核對姓名、時間及出席狀態。",
        "完成工作後按「登出」。",
    ], None, "FINISH"),
]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
pages = []


def font(size):
    return ImageFont.truetype(FONT, size)


def wrap(text, draw, size, width):
    lines, line = [], ""
    for char in text:
        if draw.textlength(line + char, font=font(size)) > width:
            lines.append(line)
            line = char
        else:
            line += char
    return lines + [line]


for index, (title, subtitle, bullets, picture, section) in enumerate(slides, 1):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(BG)
    page = Image.new("RGB", (1600, 900), "#" + BG)
    draw = ImageDraw.Draw(page)

    def text(x, y, w, h, value, size=25, color=WHITE, bold=False):
        box = slide.shapes.add_textbox(Inches(x / 120), Inches(y / 120), Inches(w / 120), Inches(h / 120))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for n, line in enumerate(value.split("\n")):
            p = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
            p.text = line
            p.font.name = "Arial Unicode MS"
            p.font.size = Pt(size * 0.6)
            p.font.bold = bold
            p.font.color.rgb = RGBColor.from_string(color)
        draw.multiline_text((x, y), value, font=font(size), fill="#" + color, spacing=10)

    text(75, 45, 1450, 45, "EventXP  /  BNI ANCHOR", 23, ACCENT)
    text(75, 120, 1450, 85, title, 48, WHITE, True)
    text(75, 215, 1450, 60, subtitle, 28, MUTED)
    has_picture = picture is not None and picture.exists()
    width = 880 if has_picture else 1420
    y = 320
    for n, bullet in enumerate(bullets, 1):
        lines = wrap(f"{n}.  {bullet}", draw, 28, width)
        value = "\n".join(lines)
        height = len(lines) * 44
        text(75, y, width, height + 15, value, 28)
        y += height + 24

    if has_picture:
        image = Image.open(picture).convert("RGB")
        # The traffic report is long: show its upload + history area at a readable scale.
        if picture == traffic:
            image = image.crop((0, int(image.height * 0.19), image.width, int(image.height * 0.46)))
        image.thumbnail((445, 485))
        px, py = 1080 + (445 - image.width) // 2, 310
        page.paste(image, (px, py))
        crop_path = OUT / f"slide-{index:02d}-image.png"
        image.save(crop_path)
        slide.shapes.add_picture(str(crop_path), Inches(px / 120), Inches(py / 120), width=Inches(image.width / 120))

    note = "姓名搜尋、已簽到停用及頂部返回修正：需部署新版本後生效。"
    if index in (6, 7, 9):
        text(75, 785, 1450, 35, note, 20, ACCENT)
    text(75, 850, 1400, 30, f"ANCHOR 管理員內部教學  ·  {section}", 18, MUTED)
    text(1450, 850, 100, 30, f"{index:02d} / {len(slides):02d}", 18, MUTED)
    pages.append(page)

pptx_path = OUT / "BNI_Anchor_Admin_Training_ZH.pptx"
pdf_path = OUT / "BNI_Anchor_Admin_Training_ZH.pdf"
prs.save(pptx_path)
pages[0].save(pdf_path, "PDF", save_all=True, append_images=pages[1:], resolution=120)
# Preview sheets are private because the login slide contains the password.
for i, page in enumerate(pages, 1):
    page.save(OUT / f"slide-{i:02d}.png")
print(f"Created {len(slides)} slides: {pptx_path}\n{pdf_path}")
