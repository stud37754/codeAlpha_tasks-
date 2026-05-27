# Task 4: Streamlit Object Detection

This app detects objects in an uploaded video with Ultralytics YOLO, draws bounding boxes on the detected objects, and exports an annotated video.

## What Changed

- Replaced the Tkinter GUI with a Streamlit app.
- Draws bounding boxes, class names, and confidence scores on detected objects.
- Filters weak one-frame detections by requiring an object class to appear in multiple analysed frames.
- Shows confirmed detections separately from low-evidence detections that were filtered out.
- Lets you tune confidence, IoU, frame stride, image size, model size, and class filters.

## Install

From the repository root:

```bash
.venv/bin/pip install -r t4/requirements.txt
```

## Run

```bash
.venv/bin/streamlit run t4/main.py
```

Upload a video, adjust the settings if needed, then click **Detect objects**.

## Sample output

This repository includes example detections and the annotated video output.

![Op 1](op-1.png)

![Op 2](op-2.png)

## Accuracy Tips

The included `yolov8n.pt` model is fast but the least accurate YOLOv8 COCO model. If it detects objects incorrectly, try these models from the Streamlit sidebar:

- `yolov8m.pt`: best first upgrade for noticeably better accuracy.
- `yolov8l.pt`: more accurate, slower.
- `yolov8x.pt`: most accurate YOLOv8 COCO option, but slowest.

For false positives such as a train appearing in a video with no train:

- Increase **Confidence** to `0.60` or `0.70`.
- Keep **Minimum frames to confirm object** at `2` or higher.
- Use **Only detect these classes** when you know which objects should be searched for.
- Use `yolov8m.pt` or `yolov8l.pt` instead of `yolov8n.pt`.
