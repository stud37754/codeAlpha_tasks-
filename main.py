"""
Streamlit video object detector.

Run from the repository root:
    streamlit run t4/main.py
"""

from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import cv2
import numpy as np
import streamlit as st
from ultralytics import YOLO


LOCAL_MODEL = Path(__file__).with_name("yolov8n.pt")
DEFAULT_MODEL = str(LOCAL_MODEL) if LOCAL_MODEL.exists() else "yolov8n.pt"
MODEL_CHOICES = {
    "Fast - YOLOv8n (less accurate)": DEFAULT_MODEL,
    "Balanced - YOLOv8m (download if selected)": "yolov8m.pt",
    "High accuracy - YOLOv8l (slower, download if selected)": "yolov8l.pt",
    "Very high accuracy - YOLOv8x (slowest, download if selected)": "yolov8x.pt",
}
VIDEO_TYPES = ["mp4", "avi", "mov", "mkv", "webm", "flv", "wmv"]
BOX_COLORS = [
    (40, 200, 120),
    (30, 170, 255),
    (255, 120, 90),
    (245, 210, 70),
    (190, 120, 255),
    (255, 150, 50),
    (70, 210, 210),
    (255, 80, 130),
]


@dataclass
class DetectionSummary:
    name: str
    frames: int
    detections: int
    best_conf: float
    avg_conf: float


@dataclass
class BoxDetection:
    class_id: int
    name: str
    confidence: float
    xyxy: tuple[int, int, int, int]


def _class_color(class_id: int) -> tuple[int, int, int]:
    return BOX_COLORS[class_id % len(BOX_COLORS)]


@st.cache_resource(show_spinner=False)
def load_model(model_path: str) -> YOLO:
    return YOLO(model_path)


def save_uploaded_video(uploaded_file: BinaryIO) -> str:
    suffix = Path(uploaded_file.name).suffix or ".mp4"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        return tmp.name


def draw_detections(frame: np.ndarray, boxes: list[BoxDetection]) -> np.ndarray:
    annotated = frame.copy()
    for box in boxes:
        x1, y1, x2, y2 = box.xyxy
        color = _class_color(box.class_id)
        label = f"{box.name} {box.confidence:.2f}"

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
        text_size, baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
        text_w, text_h = text_size
        y_text = max(y1, text_h + 10)
        cv2.rectangle(
            annotated,
            (x1, y_text - text_h - baseline - 6),
            (x1 + text_w + 8, y_text + baseline - 2),
            color,
            -1,
        )
        cv2.putText(
            annotated,
            label,
            (x1 + 4, y_text - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 0),
            2,
            cv2.LINE_AA,
        )
    return annotated


def process_video(
    video_path: str,
    model: YOLO,
    conf_threshold: float,
    iou_threshold: float,
    frame_stride: int,
    min_frames: int,
    imgsz: int,
    selected_class_ids: list[int] | None,
) -> tuple[list[DetectionSummary], list[DetectionSummary], str, np.ndarray | None, int]:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError("Could not open the selected video.")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    class_stats: dict[str, dict[str, float | int | set[int]]] = {}
    frame_detections: dict[int, list[BoxDetection]] = {}
    last_annotated: np.ndarray | None = None
    frame_idx = 0
    sampled_frames = 0

    progress = st.progress(0, text="Analysing detections...")
    status = st.empty()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_stride == 0:
            sampled_frames += 1
            results = model.predict(
                frame,
                conf=conf_threshold,
                iou=iou_threshold,
                imgsz=imgsz,
                classes=selected_class_ids,
                agnostic_nms=True,
                verbose=False,
            )
            boxes = results[0].boxes if results else []
            detections: list[BoxDetection] = []

            for box in boxes:
                cls_id = int(box.cls[0])
                cls_name = model.names[cls_id]
                conf = float(box.conf[0])
                detections.append(
                    BoxDetection(
                        class_id=cls_id,
                        name=cls_name,
                        confidence=conf,
                        xyxy=tuple(int(v) for v in box.xyxy[0].tolist()),
                    )
                )
                stats = class_stats.setdefault(
                    cls_name,
                    {"frames": set(), "detections": 0, "conf_sum": 0.0, "best_conf": 0.0},
                )
                stats["frames"].add(frame_idx)  # type: ignore[union-attr]
                stats["detections"] = int(stats["detections"]) + 1
                stats["conf_sum"] = float(stats["conf_sum"]) + conf
                stats["best_conf"] = max(float(stats["best_conf"]), conf)

            if detections:
                frame_detections[frame_idx] = detections

        frame_idx += 1
        if frame_idx % 15 == 0 or frame_idx == total_frames:
            pct = min(frame_idx / total_frames, 1.0)
            progress.progress(pct, text=f"Analysing detections... {int(pct * 100)}%")
            status.caption(f"Processed {frame_idx:,} / {total_frames:,} frames")

    cap.release()

    summaries: list[DetectionSummary] = []
    rejected: list[DetectionSummary] = []
    for name, stats in class_stats.items():
        detections = int(stats["detections"])
        frames = len(stats["frames"])  # type: ignore[arg-type]
        summary = DetectionSummary(
            name=name,
            frames=frames,
            detections=detections,
            best_conf=float(stats["best_conf"]),
            avg_conf=float(stats["conf_sum"]) / max(detections, 1),
        )
        if frames >= min_frames:
            summaries.append(summary)
        else:
            rejected.append(summary)

    summaries.sort(key=lambda item: (item.frames, item.best_conf), reverse=True)
    rejected.sort(key=lambda item: (item.frames, item.best_conf), reverse=True)
    confirmed_names = {item.name for item in summaries}

    cap = cv2.VideoCapture(video_path)
    output_path = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4").name
    writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create the annotated output video.")

    frame_idx = 0
    progress.progress(0, text="Rendering annotated video...")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        boxes = [
            box
            for box in frame_detections.get(frame_idx, [])
            if box.name in confirmed_names
        ]
        output_frame = draw_detections(frame, boxes) if boxes else frame
        if boxes:
            last_annotated = output_frame.copy()
        writer.write(output_frame)

        frame_idx += 1
        if frame_idx % 15 == 0 or frame_idx == total_frames:
            pct = min(frame_idx / total_frames, 1.0)
            progress.progress(pct, text=f"Rendering annotated video... {int(pct * 100)}%")
            status.caption(f"Rendered {frame_idx:,} / {total_frames:,} frames")

    cap.release()
    writer.release()
    progress.empty()
    status.empty()
    return summaries, rejected, output_path, last_annotated, sampled_frames


def summaries_to_rows(items: list[DetectionSummary]) -> list[dict[str, str | int | float]]:
    return [
        {
            "object": item.name,
            "frames_seen": item.frames,
            "detections": item.detections,
            "best_confidence": round(item.best_conf, 3),
            "avg_confidence": round(item.avg_conf, 3),
        }
        for item in items
    ]


def main() -> None:
    st.set_page_config(page_title="Video Object Detector", layout="wide")
    st.title("Video Object Detector")

    with st.sidebar:
        st.header("Detection")
        model_label = st.selectbox("Model", list(MODEL_CHOICES.keys()))
        model_path = st.text_input("Model path", value=MODEL_CHOICES[model_label])
        conf_threshold = st.slider("Confidence", 0.10, 0.95, 0.55, 0.05)
        iou_threshold = st.slider("IoU threshold", 0.10, 0.90, 0.45, 0.05)
        min_frames = st.number_input("Minimum frames to confirm object", 1, 30, 2, 1)
        frame_stride = st.number_input("Frame stride", 1, 60, 1, 1)
        imgsz = st.select_slider("Image size", options=[416, 512, 640, 768, 960, 1280], value=640)

    uploaded_file = st.file_uploader("Upload a video", type=VIDEO_TYPES)
    if uploaded_file is None:
        st.info("Upload a video to start detection.")
        st.caption(
            "For more accuracy than the included YOLOv8n model, choose `yolov8m.pt` "
            "or `yolov8l.pt`. Use `yolov8x.pt` only if your machine can handle slower inference."
        )
        return

    video_path = save_uploaded_video(uploaded_file)
    st.video(video_path)

    with st.spinner("Loading model..."):
        model = load_model(model_path)

    class_options = [model.names[i] for i in sorted(model.names)]
    selected_classes = st.multiselect(
        "Only detect these classes",
        class_options,
        placeholder="Leave empty to detect all COCO classes",
    )
    selected_class_ids = None
    if selected_classes:
        selected_class_ids = [idx for idx, name in model.names.items() if name in selected_classes]

    if st.button("Detect objects", type="primary", use_container_width=True):
        try:
            confirmed, rejected, output_path, last_frame, sampled_frames = process_video(
                video_path=video_path,
                model=model,
                conf_threshold=conf_threshold,
                iou_threshold=iou_threshold,
                frame_stride=int(frame_stride),
                min_frames=int(min_frames),
                imgsz=int(imgsz),
                selected_class_ids=selected_class_ids,
            )
        except Exception as exc:
            st.error(str(exc))
            return

        st.subheader("Confirmed objects")
        if confirmed:
            st.dataframe(summaries_to_rows(confirmed), use_container_width=True, hide_index=True)
        else:
            st.warning(
                "No object passed the confirmation filter. Try lowering confidence or minimum frames "
                "if the video is very short."
            )

        col1, col2 = st.columns(2)
        col1.metric("Confirmed object types", len(confirmed))
        col2.metric("Sampled frames", sampled_frames)

        st.subheader("Annotated output")
        st.video(output_path)
        with open(output_path, "rb") as video_file:
            st.download_button(
                "Download annotated video",
                video_file,
                file_name="detected_objects.mp4",
                mime="video/mp4",
                use_container_width=True,
            )

        if last_frame is not None:
            st.image(
                cv2.cvtColor(last_frame, cv2.COLOR_BGR2RGB),
                caption="Last analysed frame with detection boxes",
                use_container_width=True,
            )

        if rejected:
            with st.expander("Low-evidence detections filtered out"):
                st.dataframe(summaries_to_rows(rejected), use_container_width=True, hide_index=True)
                st.caption(
                    "These classes were seen fewer times than the minimum-frame confirmation setting. "
                    "This helps remove one-frame false positives such as a train appearing at the end "
                    "of an unrelated video."
                )

    st.caption(
        "Accuracy tip: YOLOv8n is fast but weak. For better results, use `yolov8m.pt` first; "
        "use `yolov8l.pt` or `yolov8x.pt` if you have enough CPU/GPU time."
    )


if __name__ == "__main__":
    main()
