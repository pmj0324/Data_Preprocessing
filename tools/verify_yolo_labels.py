from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, Tuple

from PIL import Image, ImageDraw


def yolo_to_xyxy(
    x_center: float, y_center: float, w: float, h: float, img_w: int, img_h: int
) -> Tuple[int, int, int, int]:
    """
    Convert YOLO normalized bbox -> pixel bbox.

    YOLO format:
      x_center, y_center, w, h are normalized to [0,1]
    Returns:
      (xmin, ymin, xmax, ymax) in pixel coordinates
    """
    xc = x_center * img_w
    yc = y_center * img_h
    bw = w * img_w
    bh = h * img_h
    xmin = int(round(xc - bw / 2.0))
    ymin = int(round(yc - bh / 2.0))
    xmax = int(round(xc + bw / 2.0))
    ymax = int(round(yc + bh / 2.0))
    return xmin, ymin, xmax, ymax


def read_yolo_lines(label_txt: Path) -> Iterable[Tuple[int, float, float, float, float]]:
    """Read YOLO label file lines into (cls_id, x, y, w, h). Ignores malformed lines."""
    if not label_txt.exists():
        return []
    lines = label_txt.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 5:
            continue
        cls_id = int(float(parts[0]))
        x, y, w, h = map(float, parts[1:])
        out.append((cls_id, x, y, w, h))
    return out


def draw_boxes(image_path: Path, label_txt: Path, out_image: Path) -> None:
    """Draw YOLO bboxes on an image and save it (verification/visualization)."""
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    for cls_id, x, y, w, h in read_yolo_lines(label_txt):
        xmin, ymin, xmax, ymax = yolo_to_xyxy(x, y, w, h, img.width, img.height)
        draw.rectangle([xmin, ymin, xmax, ymax], outline=(255, 0, 0), width=3)
        draw.text((max(0, xmin), max(0, ymin)), str(cls_id), fill=(255, 0, 0))
    out_image.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_image)


def infer_image_from_label(label_txt: Path) -> Path | None:
    """
    Best-effort image path inference from a YOLO label path.
    Useful for quick single-file checks when the image path isn't explicitly provided.
    """
    stem = label_txt.stem
    # try common YOLO layouts
    candidates = []
    parent = label_txt.parent
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
        candidates.append(parent / f"{stem}{ext}")
        candidates.append(parent.parent / "images" / f"{stem}{ext}")
        candidates.append(parent.parent / "images" / "train" / f"{stem}{ext}")
        candidates.append(parent.parent / "images" / "val" / f"{stem}{ext}")
    for c in candidates:
        if c.exists():
            return c
    return None


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Verify YOLO labels by drawing bboxes on the original image and saving it."
    )

    # Single-file mode (matches the PDF requirement)
    ap.add_argument("--label_txt", type=Path, help="Path to one YOLO .txt label file")
    ap.add_argument("--out_image", type=Path, help="Path to save the output image with bboxes")
    ap.add_argument("--image", type=Path, help="Optional: original image path (if not given, try infer)")

    # Batch mode
    ap.add_argument("--labels_dir", type=Path, help="Directory with YOLO .txt labels")
    ap.add_argument("--images_dir", type=Path, help="Directory with original images")
    ap.add_argument("--out_dir", type=Path, help="Directory to save bbox-rendered images")

    args = ap.parse_args()

    # Single mode
    if args.label_txt and args.out_image:
        label_txt: Path = args.label_txt
        image_path: Path | None = args.image or infer_image_from_label(label_txt)
        if image_path is None:
            raise SystemExit("Could not infer image. Provide --image explicitly.")
        draw_boxes(image_path=image_path, label_txt=label_txt, out_image=args.out_image)
        print(f"Saved: {args.out_image.resolve()}")
        return 0

    # Batch mode
    if args.labels_dir and args.images_dir and args.out_dir:
        labels_dir: Path = args.labels_dir
        images_dir: Path = args.images_dir
        out_dir: Path = args.out_dir

        label_files = sorted(labels_dir.glob("*.txt"))
        if not label_files:
            raise SystemExit(f"No label files found in: {labels_dir}")

        for label_txt in label_files:
            stem = label_txt.stem
            img_path = None
            for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
                p = images_dir / f"{stem}{ext}"
                if p.exists():
                    img_path = p
                    break
            if img_path is None:
                continue
            out_path = out_dir / img_path.name
            draw_boxes(image_path=img_path, label_txt=label_txt, out_image=out_path)

        print(f"Saved images to: {out_dir.resolve()}")
        return 0

    raise SystemExit(
        "Usage:\n"
        "  Single: --label_txt <path> --out_image <path> [--image <path>]\n"
        "  Batch : --labels_dir <dir> --images_dir <dir> --out_dir <dir>"
    )


if __name__ == "__main__":
    raise SystemExit(main())


