from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path

from voc_yolo import iter_voc_items, parse_voc_xml, voc_to_yolo_lines


def write_data_yaml(out_dir: Path, class_names: list[str]) -> None:
    """
    Write a minimal YOLO dataset config (YOLOv8/YOLO11 style).

    This file is typically passed to Ultralytics training as `data=.../data.yaml`.
    """
    out_path = out_dir / "data.yaml"
    # YOLOv8/v11 compatible minimal yaml
    out_path.write_text(
        "\n".join(
            [
                f"path: {out_dir.resolve()}",
                "train: images/train",
                "val: images/val",
                f"nc: {len(class_names)}",
                "names:",
                *[f"  - {n}" for n in class_names],
                "",
            ]
        ),
        encoding="utf-8",
    )


def ensure_dirs(out_dir: Path) -> dict[str, Path]:
    """Create YOLO dataset folder structure under out_dir."""
    paths = {
        "img_train": out_dir / "images" / "train",
        "img_val": out_dir / "images" / "val",
        "lbl_train": out_dir / "labels" / "train",
        "lbl_val": out_dir / "labels" / "val",
    }
    for p in paths.values():
        p.mkdir(parents=True, exist_ok=True)
    return paths


def convert_one(xml_path: Path, out_label_path: Path, class_to_id: dict[str, int]) -> None:
    """Convert one VOC XML annotation into one YOLO .txt label file."""
    ann = parse_voc_xml(xml_path)
    lines = voc_to_yolo_lines(ann, class_to_id=class_to_id)
    out_label_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Create a YOLO dataset from Pascal VOC annotations (XML + images)."
    )
    ap.add_argument(
        "--voc_dir",
        type=Path,
        default=Path("datasets/raw/voc"),
        help="VOC directory containing .xml and image files",
    )
    ap.add_argument(
        "--out_dir",
        type=Path,
        default=Path("datasets/yolo"),
        help="Output YOLO dataset directory",
    )
    ap.add_argument("--val_ratio", type=float, default=0.2, help="Validation ratio (0~1)")
    ap.add_argument("--seed", type=int, default=42, help="Random seed for split")
    ap.add_argument(
        "--classes",
        nargs="+",
        default=["row"],
        help="Class names in order (e.g., row). IDs are 0..n-1 in the given order.",
    )
    args = ap.parse_args()

    voc_dir: Path = args.voc_dir
    out_dir: Path = args.out_dir

    # Collect labeled items (must have both image + xml).
    items = list(iter_voc_items(voc_dir))
    if not items:
        raise SystemExit(f"No VOC items found in: {voc_dir}")

    class_names = list(args.classes)
    class_to_id = {name: i for i, name in enumerate(class_names)}

    random.seed(args.seed)
    random.shuffle(items)

    n_total = len(items)
    n_val = int(round(n_total * float(args.val_ratio)))
    n_val = max(1, min(n_total - 1, n_val)) if n_total >= 2 else 0
    val_items = items[:n_val]
    train_items = items[n_val:]

    paths = ensure_dirs(out_dir)
    write_data_yaml(out_dir, class_names)

    def copy_and_label(stem: str, img_path: Path, xml_path: Path, split: str) -> None:
        """Copy image and write corresponding YOLO txt label into the split folder."""
        if split == "train":
            img_out = paths["img_train"] / img_path.name
            lbl_out = paths["lbl_train"] / f"{stem}.txt"
        else:
            img_out = paths["img_val"] / img_path.name
            lbl_out = paths["lbl_val"] / f"{stem}.txt"

        shutil.copy2(img_path, img_out)
        convert_one(xml_path, lbl_out, class_to_id=class_to_id)

    for stem, img_path, xml_path in train_items:
        copy_and_label(stem, img_path, xml_path, "train")
    for stem, img_path, xml_path in val_items:
        copy_and_label(stem, img_path, xml_path, "val")

    # Report unlabeled images (image present but no matching xml)
    # Supports both flat VOC dir and type-based layout (images/, annotations/)
    img_exts = {".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"}
    img_dirs = [voc_dir, voc_dir / "images"]
    img_stems = set()
    for d in img_dirs:
        if d.is_dir():
            img_stems |= {p.stem for p in d.iterdir() if p.is_file() and p.suffix in img_exts}

    xml_paths = list(voc_dir.glob("*.xml"))
    ann_dir = voc_dir / "annotations"
    if ann_dir.is_dir():
        xml_paths.extend(ann_dir.glob("*.xml"))
    xml_stems = {p.stem for p in xml_paths}
    unlabeled = sorted(img_stems - xml_stems)

    print(f"VOC dir: {voc_dir}")
    print(f"Total labeled items: {n_total} (train={len(train_items)}, val={len(val_items)})")
    print(f"Output YOLO dataset: {out_dir.resolve()}")
    if unlabeled:
        print(f"Unlabeled images (no matching xml): {len(unlabeled)} (e.g. {unlabeled[:5]})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


