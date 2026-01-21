## Tools (VOC -> YOLO)

이 폴더에는 **데이터 전처리 / YOLO 데이터셋 생성 / 라벨 검증** 스크립트가 모여있습니다.

### 1) Conda 환경 생성

```bash
cd /Users/pmj0324/pmj0324/isplab/Agenda/station
conda env create -f environment.yml
conda activate agenda
```

### 2) YOLO 데이터셋 생성 (8:2 split)

```bash
python tools/make_yolo_dataset.py \
  --voc_dir datasets/raw/voc \
  --out_dir datasets/yolo \
  --val_ratio 0.2 \
  --seed 42 \
  --classes row
```

결과:
- `datasets/yolo/images/train`, `datasets/yolo/images/val`
- `datasets/yolo/labels/train`, `datasets/yolo/labels/val`
- `datasets/yolo/data.yaml`

### 3) 라벨 검증 (bbox 그려서 저장)

#### 단일 파일(과제 요구 파라미터: txt path + output image path)

```bash
python tools/verify_yolo_labels.py \
  --label_txt datasets/yolo/labels/train/<name>.txt \
  --image datasets/yolo/images/train/<name>.jpg \
  --out_image outputs/verify/<name>.jpg
```

#### 폴더 단위

```bash
python tools/verify_yolo_labels.py \
  --labels_dir datasets/yolo/labels/train \
  --images_dir datasets/yolo/images/train \
  --out_dir outputs/verify/train
```

