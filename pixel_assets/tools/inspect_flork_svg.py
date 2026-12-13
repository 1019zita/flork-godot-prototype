import xml.etree.ElementTree as ET

tree = ET.parse("老板本体/flork.svg")
root = tree.getroot()
for elem in root.iter():
    elem_id = elem.attrib.get("id")
    if elem_id in ("path6", "path7", "path8", "path9", "path10", "path11", "path12", "path13"):
        tag = elem.tag.split("}")[-1]
        print(f"ID={elem_id:6} | tag={tag:7} | attribs={elem.attrib}")
