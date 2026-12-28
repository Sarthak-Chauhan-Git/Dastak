from pathlib import Path

from PIL import Image, ImageDraw

from dashboard.branding import load_brand_images


def test_brand_images_crop_transparent_margins(tmp_path):
    image = Image.new("RGBA", (400, 400))
    ImageDraw.Draw(image).rectangle((30, 150, 370, 250), fill=(90, 30, 170, 255))
    path = tmp_path / "logo.png"
    image.save(path)
    wordmark, icon = load_brand_images(path)
    assert wordmark.width > wordmark.height * 2
    assert icon.size == (96, 96)


def test_dashboard_renders_supplied_wordmark():
    from streamlit.testing.v1 import AppTest

    app_path = Path(__file__).resolve().parents[2] / "dashboard/app.py"
    app = AppTest.from_file(str(app_path), default_timeout=30).run()
    assert not app.exception
    css = next(element.value for element in app.markdown if "--logo:" in element.value)
    assert "data:image/png;base64," in css
    assert 'button[aria-label$="sidebar"]' in css
