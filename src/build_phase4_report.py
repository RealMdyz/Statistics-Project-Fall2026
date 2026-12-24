import asyncio
from pathlib import Path
import pandas as pd
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TAB = ROOT / "reports" / "phase4"
OUT_HTML = TAB / "phase4_report.html"
OUT_PDF = ROOT / "reports" / "phase4.pdf"

def load_csv(name: str) -> pd.DataFrame:
    p = TAB / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

def df_to_html(df: pd.DataFrame) -> str:
    if df.empty:
        return "<p>جدول در دسترس نیست.</p>"
    return df.to_html(
        index=False,
        float_format=lambda x: f"{x:.4f}" if isinstance(x, float) else str(x),
        classes="tbl",
        border=0,
    )

def pick_font_face_css() -> str:
    candidates = [
        ("PersianFont", Path(r"C:\Windows\Fonts\tahoma.ttf")),
        ("PersianFont", Path(r"C:\Windows\Fonts\arial.ttf")),
    ]
    for fam, path in candidates:
        if path.exists():
            return (
                f"@font-face {{ font-family: '{fam}'; "
                f"src: url('{path.as_uri()}') format('truetype'); }}\n"
            )
    return ""

def build_html() -> str:
    simple_df = load_csv("simple_regression_summary.csv")
    comp_df = load_csv("model_comparison_unadj_adj.csv")
    coef_df = load_csv("multiple_regression_coefficients.csv")
    vif_df = load_csv("vif_table.csv")
    font_css = pick_font_face_css()

    return f"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<title>گزارش فاز ۴ - رگرسیون و تشخیص مدل</title>
<style>
  {font_css}
  @page {{ size: A4; margin: 16mm 14mm; }}
  body {{
    font-family: "PersianFont", "Tahoma", "Arial", sans-serif;
    font-size: 10pt;
    line-height: 1.8;
    color: #111827;
    margin: 0;
  }}
  h1 {{ font-size: 15.5pt; margin: 0 0 6px 0; color: #0f172a; }}
  h2 {{ font-size: 12pt; margin: 18px 0 6px 0; color: #1e3a8a; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; }}
  h3 {{ font-size: 10.5pt; margin: 12px 0 4px 0; color: #334155; }}
  .meta {{ color: #475569; font-size: 9.5pt; margin-bottom: 12px; }}
  .box {{ background: #f8fafc; border-right: 4px solid #2563eb; padding: 8px 12px; margin: 8px 0; font-family: Consolas, monospace; direction: ltr; text-align: left; font-size: 8.5pt; }}
  .tbl {{ width: 100%; border-collapse: collapse; margin: 8px 0 12px 0; font-size: 7.8pt; table-layout: fixed; word-wrap: break-word; }}
  .tbl th, .tbl td {{ border: 1px solid #cbd5e1; padding: 4px 5px; text-align: center; vertical-align: middle; }}
  .tbl th {{ background: #e2e8f0; font-weight: 700; }}
  .fig {{ text-align: center; margin: 10px 0; page-break-inside: avoid; }}
  .fig img {{ max-width: 100%; height: auto; border: 1px solid #e2e8f0; border-radius: 4px; }}
  .note {{ background: #fffbeb; border-right: 3px solid #d97706; padding: 8px 12px; margin: 8px 0 14px 0; font-size: 9pt; }}
</style>
</head>
<body>
  <h1>گزارش فاز ۴: رگرسیون خطی ساده و چندگانه، همبستگی و تشخیص مدل</h1>
  <div class="meta">پروژه: وضعیت مصرف سیگار و مدت خواب در بزرگسالان NHANES 2021–2023 (مسیر الف)</div>

  <h2>۱. رگرسیون خطی ساده، همبستگی و فواصل اطمینان / پیش‌بینی</h2>
  {df_to_html(simple_df)}
  <div class="fig"><img src="../../figures/fig13_simple_ols_ci_pi.png" alt="Simple OLS"></div>
  <div class="note"><strong>تحلیل:</strong> شیب خطی در مدل‌های ساده با سن و تعداد نخ سیگار بسیار کوچک و غیرمعنی‌دار است و بازه پیش‌بینی فردی (PI) به‌دلیل واریانس بالای خواب بسیار پهن‌تر از بازه اطمینان میانگین (CI) است.</div>

  <h2>۲. رگرسیون چندگانه و متغیرهای صفر و یک</h2>
  <div class="box">sleep_weekly ~ C(smoking_status, Treatment(reference="never")) + age + C(sex_cat)</div>
  <h3>مقایسه مدل خام و تعدیل‌شده</h3>
  {df_to_html(comp_df)}
  <h3>ضرایب مدل چندگانه</h3>
  {df_to_html(coef_df)}
  <div class="note"><strong>تحلیل:</strong> پس از کنترل سن و جنس، اختلاف منفی خواب در سیگاری‌های فعلی نسبت به never کمی تعدیل می‌شود اما همچنان برقرار است؛ R² پایین نشان می‌دهد عوامل دیگری خارج از مدل در واریانس خواب نقش دارند و این داده‌های مشاهده‌ای علیت را اثبات نمی‌کنند.</div>

  <h2>۳. تبدیل متغیر، چندهم‌خطی و تشخیص مدل</h2>
  <h3>جدول VIF</h3>
  {df_to_html(vif_df)}
  <div class="fig"><img src="../../figures/fig14_multiple_ols_diagnostics.png" alt="Diagnostics"></div>
  <div class="note"><strong>تحلیل:</strong> مقادیر VIF نزدیک ۱ نشان‌دهنده نبود چندهم‌خطی شدید است؛ تبدیل لگاریتمی چولگی را بهبود نداد و مقادیر کوچک Cook's distance نیاز به حذف خودکار مشاهدات را رد می‌کنند.</div>

  <h2>۴. مقایسه با تحلیل وزن‌دار و جمع‌بندی فاز ۴</h2>
  <p>مدل‌های این فاز بدون اعمال طرح پیچیده پیمایش (وزن WTINT2YR) برازش شده‌اند و مقایسه وزن‌دار/بدون‌وزن در فاز ۵ تکمیل می‌شود. تا پایان فاز ۴، الگوی خواب کوتاه در سیگاری‌های فعلی پایدار است ولی توضیح‌دهی خطی کلی محدود است.</p>
</body>
</html>"""

async def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(OUT_HTML.as_uri(), wait_until="load")
        await page.emulate_media(media="print")
        await page.pdf(path=str(OUT_PDF), format="A4", print_background=True)
        await browser.close()
    print(f"Saved {OUT_HTML} and {OUT_PDF}")

if __name__ == "__main__":
    asyncio.run(main())
