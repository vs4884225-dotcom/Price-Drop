"""Generate clean SVG product illustrations so the demo catalogue looks complete offline.

Real deployments simply upload a photo through the admin — this only fills the gap
for the sample data loaded by `manage.py seed_data`.
"""
from pathlib import Path

from django.conf import settings

PALETTE = {
    "Mobiles": ("#1d4ed8", "#60a5fa"),
    "Laptops": ("#0f766e", "#5eead4"),
    "Audio": ("#7c3aed", "#c4b5fd"),
    "Wearables": ("#b45309", "#fcd34d"),
    "Home Appliances": ("#be123c", "#fda4af"),
}
DEFAULT = ("#1d4ed8", "#93c5fd")

SHAPES = {
    "Mobiles": """
      <rect x="168" y="96" width="124" height="218" rx="22"/>
      <rect x="182" y="124" width="96" height="162" rx="8" opacity=".45"/>
      <circle cx="230" cy="302" r="7" opacity=".6"/>""",
    "Laptops": """
      <rect x="128" y="112" width="204" height="138" rx="12"/>
      <rect x="146" y="130" width="168" height="102" rx="6" opacity=".45"/>
      <path d="M104 266h252l-18 34H122z"/>""",
    "Audio": """
      <path d="M120 236v-32a110 110 0 0 1 220 0v32"/>
      <rect x="96" y="226" width="58" height="92" rx="24"/>
      <rect x="306" y="226" width="58" height="92" rx="24"/>""",
    "Wearables": """
      <rect x="166" y="130" width="128" height="156" rx="30"/>
      <rect x="186" y="152" width="88" height="112" rx="18" opacity=".45"/>
      <path d="M196 130l8-42h52l8 42M196 286l8 42h52l8-42"/>""",
    "Home Appliances": """
      <path d="M150 128h160l-16 190a24 24 0 0 1-24 22H190a24 24 0 0 1-24-22z"/>
      <rect x="150" y="96" width="160" height="34" rx="14"/>
      <path d="M196 196h88M196 244h68" opacity=".6"/>""",
}
FALLBACK = """<rect x="150" y="124" width="160" height="150" rx="18"/>
              <path d="M186 124V98a44 44 0 0 1 88 0v26"/>"""

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 420" width="460" height="420" role="img" aria-label="{name}">
  <circle cx="372" cy="78" r="84" fill="{light}" opacity=".32"/>
  <circle cx="78" cy="348" r="62" fill="{dark}" opacity=".10"/>
  <g fill="none" stroke="{dark}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity=".85">
    {shape}
  </g>
  <text x="230" y="372" text-anchor="middle" font-family="'Plus Jakarta Sans', system-ui, sans-serif"
        font-size="21" font-weight="800" fill="{dark}">{brand}</text>
  <text x="230" y="396" text-anchor="middle" font-family="'Plus Jakarta Sans', system-ui, sans-serif"
        font-size="14" font-weight="600" fill="{dark}" opacity=".65">{label}</text>
</svg>
"""


def _escape(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build_product_image(product):
    """Write an SVG illustration for `product` into MEDIA_ROOT and return its relative path."""
    category = product.category.name
    dark, light = PALETTE.get(category, DEFAULT)
    label = product.name
    if product.brand and label.lower().startswith(product.brand.lower()):
        label = label[len(product.brand):].strip(" -–")
    svg = TEMPLATE.format(
        name=_escape(product.name), dark=dark, light=light,
        shape=SHAPES.get(category, FALLBACK),
        brand=_escape((product.brand or category).upper()),
        label=_escape(label[:30] or category),
    )
    folder = Path(settings.MEDIA_ROOT) / "products"
    folder.mkdir(parents=True, exist_ok=True)
    relative = f"products/{product.slug}.svg"
    (Path(settings.MEDIA_ROOT) / relative).write_text(svg, encoding="utf-8")
    return relative
