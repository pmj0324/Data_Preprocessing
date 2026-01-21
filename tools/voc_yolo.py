from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class VocBox:
    """Pascal VOC bounding box (pixel coords) + class name."""

    xmin: float
    ymin: float
    xmax: float
    ymax: float
    name: str


@dataclass(frozen=True)
class VocAnnotation:
    """Parsed VOC annotation for a single image."""

    image_width: int
    image_height: int
    boxes: Tuple[VocBox, ...]


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def parse_voc_xml(xml_path: Path) -> VocAnnotation:
    """
    Parse a Pascal VOC XML file.

    Expects:
    - <size><width>, <size><height>
    - zero or more <object><name> + <bndbox>(xmin,ymin,xmax,ymax)
    """
    root = ET.parse(xml_path).getroot()
    size = root.find("size")
    if size is None:
        raise ValueError(f"VOC XML missing <size>: {xml_path}")

    w = int(size.findtext("width", "").strip())
    h = int(size.findtext("height", "").strip())
    if w <= 0 or h <= 0:
        raise ValueError(f"Invalid image size in {xml_path}: width={w}, height={h}")

    boxes: List[VocBox] = []
    for obj in root.findall("object"):
        name = (obj.findtext("name") or "").strip()
        bnd = obj.find("bndbox")
        if not name or bnd is None:
            continue

        xmin = float(bnd.findtext("xmin", "0").strip())
        ymin = float(bnd.findtext("ymin", "0").strip())
        xmax = float(bnd.findtext("xmax", "0").strip())
        ymax = float(bnd.findtext("ymax", "0").strip())
        boxes.append(VocBox(xmin=xmin, ymin=ymin, xmax=xmax, ymax=ymax, name=name))

    return VocAnnotation(image_width=w, image_height=h, boxes=tuple(boxes))


def voc_box_to_yolo(
    box: VocBox, image_width: int, image_height: int
) -> Tuple[float, float, float, float]:
    """
    Convert VOC bbox (xmin,ymin,xmax,ymax) in pixels to YOLO format:

    - x_center, y_center, width, height
    - all normalized to [0,1] by image width/height
    """
    # Clamp to image bounds
    xmin = _clamp(box.xmin, 0.0, float(image_width))
    ymin = _clamp(box.ymin, 0.0, float(image_height))
    xmax = _clamp(box.xmax, 0.0, float(image_width))
    ymax = _clamp(box.ymax, 0.0, float(image_height))

    if xmax <= xmin or ymax <= ymin:
        raise ValueError("Invalid box after clamping")

    x_center = (xmin + xmax) / 2.0 / float(image_width)
    y_center = (ymin + ymax) / 2.0 / float(image_height)
    width = (xmax - xmin) / float(image_width)
    height = (ymax - ymin) / float(image_height)

    # Final clamp to [0,1]
    return (
        _clamp(x_center, 0.0, 1.0),
        _clamp(y_center, 0.0, 1.0),
        _clamp(width, 0.0, 1.0),
        _clamp(height, 0.0, 1.0),
    )


def voc_to_yolo_lines(
    ann: VocAnnotation,
    class_to_id: dict[str, int],
) -> List[str]:
    """
    Build YOLO label lines for one image.

    Output line format (YOLOv8/YOLO11):
      class_id x_center y_center width height
    """
    lines: List[str] = []
    for box in ann.boxes:
        if box.name not in class_to_id:
            continue
        try:
            x, y, w, h = voc_box_to_yolo(box, ann.image_width, ann.image_height)
        except ValueError:
            continue
        cls_id = class_to_id[box.name]
        lines.append(f"{cls_id} {x:.6f} {y:.6f} {w:.6f} {h:.6f}")
    return lines


def find_image_for_stem(voc_dir: Path, stem: str) -> Path | None:
    # Support both flat VOC dir and type-based layout:
    # - <voc_dir>/<stem>.jpg
    # - <voc_dir>/images/<stem>.jpg
    candidates = [voc_dir, voc_dir / "images"]
    for base in candidates:
        for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
            p = base / f"{stem}{ext}"
            if p.exists():
                return p
    return None


def iter_voc_items(voc_dir: Path) -> Iterable[Tuple[str, Path, Path]]:
    """
    Yields (stem, image_path, xml_path) for items that have a matching image+xml.
    """
    # Support both:
    # - <voc_dir>/*.xml
    # - <voc_dir>/annotations/*.xml
    xml_paths = list(voc_dir.glob("*.xml"))
    ann_dir = voc_dir / "annotations"
    if ann_dir.is_dir():
        xml_paths.extend(ann_dir.glob("*.xml"))

    for xml_path in sorted(xml_paths):
        stem = xml_path.stem
        img_path = find_image_for_stem(voc_dir, stem)
        if img_path is None:
            continue
        yield stem, img_path, xml_path

