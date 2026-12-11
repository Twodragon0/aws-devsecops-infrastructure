import os
import xml.sax.saxutils as saxutils

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
DRAWIO_DIR = os.path.join(OUTPUT_DIR, "drawio")
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

os.makedirs(DRAWIO_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

def create_drawio_file(filename, diagram_id, diagram_name, cells_xml, width=1200, height=850):
    xml_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="{diagram_id}" name="{diagram_name}">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{cells_xml}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''
    filepath = os.path.join(DRAWIO_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(xml_content.strip())
    print(f"Created drawio: {filepath}")

def save_svg_file(filename, svg_content):
    filepath = os.path.join(IMAGES_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg_content.strip())
    print(f"Created svg: {filepath}")

print("Generator framework initialized.")
