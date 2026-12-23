"""
AI Construction Image Analysis Engine.

Integrates three real, honest layers (each clearly reported in `analysis_mode`):
1. OpenCV image diagnostics (ALWAYS runs when OpenCV is installed):
   resolution, aspect ratio, brightness, contrast, sharpness (Laplacian variance),
   edge density, and coarse dominant color proportions.
   Note: OpenCV pixel metrics NEVER fabricate object or safety hazard claims.
2. YOLO object detection (OPTIONAL): runs ONLY if `ultralytics` is installed AND a
   valid weights file exists at `yolo_model_path`.
3. Google Gemini Multimodal Vision (OPTIONAL): runs ONLY if `GEMINI_API_KEY` is set.
   Extracts visible objects, construction activities, observations, and safety concerns
   strictly from the uploaded image.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


def _compute_opencv_metrics(image_path: str) -> Dict[str, Any]:
    """Compute genuine objective image quality and visual statistics via OpenCV."""
    if not CV2_AVAILABLE:
        if PIL_AVAILABLE:
            with Image.open(image_path) as im:
                w, h = im.size
                return {
                    "width": w,
                    "height": h,
                    "aspect_ratio": round(w / max(h, 1), 2),
                    "note": "Basic metadata via Pillow (OpenCV not installed).",
                }
        return {"note": "Image analysis libraries unavailable."}

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Unable to decode the uploaded image file.")

    h, w, c = img.shape
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    edges = cv2.Canny(gray, 100, 200)
    edge_density_pct = float(np.count_nonzero(edges) / edges.size * 100.0)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    avg_saturation = float(np.mean(hsv[:, :, 1]))

    # High-level pixel color distribution (purely colorimetric, NOT object labels)
    mean_bgr = np.mean(img, axis=(0, 1))
    b_val, g_val, r_val = [round(float(x), 1) for x in mean_bgr]

    quality = "Good"
    if brightness < 60:
        quality = "Low Light / Dark"
    elif brightness > 215:
        quality = "Overexposed / Very Bright"
    elif sharpness < 55:
        quality = "Blurry / Low Sharpness"

    return {
        "width": int(w),
        "height": int(h),
        "channels": int(c),
        "aspect_ratio": round(w / max(h, 1), 2),
        "mean_brightness": round(brightness, 1),
        "contrast_std": round(contrast, 1),
        "sharpness_laplacian": round(sharpness, 1),
        "edge_density_pct": round(edge_density_pct, 2),
        "avg_saturation": round(avg_saturation, 1),
        "mean_rgb": {"r": r_val, "g": g_val, "b": b_val},
        "visual_quality": quality,
    }


def _run_yolo_detection(image_path: str, model_path: str) -> List[Dict[str, Any]]:
    """Run YOLO detection only if ultralytics & weights are genuinely available."""
    if not model_path or not Path(model_path).exists():
        return []
    try:
        from ultralytics import YOLO  # type: ignore
        model = YOLO(model_path)
        results = model(image_path, verbose=False)
        detections: Dict[str, Dict[str, Any]] = {}
        for r in results:
            names = r.names
            for box in r.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = names.get(cls_id, str(cls_id))
                if label not in detections:
                    detections[label] = {"label": label, "count": 0, "max_confidence": 0.0, "source": "YOLO"}
                detections[label]["count"] += 1
                detections[label]["max_confidence"] = round(max(detections[label]["max_confidence"], conf), 3)
        return sorted(detections.values(), key=lambda x: x["count"], reverse=True)
    except Exception:
        return []


def _run_gemini_vision(image_path: str, api_key: str, model_name: str, notes: str = "") -> Dict[str, Any] | None:
    """Analyze image using Google Gemini multimodal API. Returns structured JSON dict or None."""
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        img_bytes = Path(image_path).read_bytes()
        ext = Path(image_path).suffix.lower()
        mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
        mime_type = mime_map.get(ext, "image/jpeg")

        prompt = (
            "You are a civil engineering & construction site safety inspector analyzing an uploaded site photograph. "
            "ONLY describe objects, activities, and potential safety concerns that are clearly visible in the image. "
            "If the image is NOT a construction site or lacks clear detail, state that honestly. "
            f"{f'Additional user note: {notes}' if notes else ''} "
            "Return ONLY valid JSON with these exact keys: "
            "{"
            '"detected_objects": [{"label": "string", "confidence": "high|medium|low", "notes": "string"}], '
            '"activities": ["string"], '
            '"observations": ["string"], '
            '"safety_concerns": ["string"], '
            '"summary": "string", '
            '"recommendations": ["string"]'
            "}"
        )

        response = client.models.generate_content(
            model=model_name,
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type=mime_type),
                prompt,
            ],
        )
        raw_text = (response.text or "").strip()
        # Strip markdown code fences if present
        json_match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if not json_match:
            return None
        return json.loads(json_match.group(0))
    except Exception:
        return None


def analyze_construction_image(
    image_path: str,
    api_key: str = "",
    gemini_model: str = "gemini-2.5-flash",
    yolo_model_path: str = "",
    user_notes: str = "",
) -> Dict[str, Any]:
    """
    Analyze a construction site image honestly, reporting exact active processing modes.
    Never fabricates detected objects or safety issues when Gemini/YOLO are unavailable.
    """
    metrics = _compute_opencv_metrics(image_path)
    yolo_objects = _run_yolo_detection(image_path, yolo_model_path)
    gemini_result = _run_gemini_vision(image_path, api_key, gemini_model, user_notes)

    modes = []
    if CV2_AVAILABLE:
        modes.append("OpenCV Image Diagnostics")
    if yolo_objects:
        modes.append("YOLO Object Detection")
    if gemini_result:
        modes.append(f"Gemini Vision ({gemini_model})")

    if gemini_result:
        detected = list(gemini_result.get("detected_objects", []))
        for yo in yolo_objects:
            detected.append({
                "label": yo["label"],
                "confidence": f"{int(yo['max_confidence'] * 100)}%",
                "notes": f"YOLO count: {yo['count']}",
                "source": "YOLO",
            })
        return {
            "analysis_mode": " + ".join(modes) if modes else "Gemini Vision",
            "ai_powered": True,
            "detected_objects": detected,
            "activities": gemini_result.get("activities", []),
            "observations": gemini_result.get("observations", []),
            "safety_concerns": gemini_result.get("safety_concerns", []),
            "summary": gemini_result.get("summary", "Image analyzed via Gemini multimodal vision."),
            "recommendations": gemini_result.get("recommendations", []),
            "image_metrics": metrics,
        }

    # Honest non-Gemini result: strictly report OpenCV metrics + YOLO detections (if any)
    observations = []
    if CV2_AVAILABLE:
        observations.append(
            f"Image resolution is {metrics['width']}×{metrics['height']} px "
            f"(aspect ratio {metrics['aspect_ratio']})."
        )
        observations.append(
            f"Lighting & visual quality assessment: {metrics['visual_quality']} "
            f"(mean brightness {metrics['mean_brightness']}/255, contrast {metrics['contrast_std']}, "
            f"sharpness {metrics['sharpness_laplacian']})."
        )
        observations.append(
            f"Structural edge density measured via Canny detector: {metrics['edge_density_pct']}%."
        )

    detected_list = [
        {
            "label": yo["label"],
            "confidence": f"{int(yo['max_confidence'] * 100)}%",
            "notes": f"Detected {yo['count']} time(s) by YOLO.",
            "source": "YOLO",
        }
        for yo in yolo_objects
    ]

    if not detected_list:
        summary = (
            "Objective OpenCV image diagnostics completed. No semantic objects, construction activities, "
            "or safety hazards were claimed because neither a Gemini API key nor a local YOLO model weights file "
            "is currently configured. Add GEMINI_API_KEY in .env (or configure YOLO_MODEL_PATH with ultralytics) "
            "to enable real AI object and safety detection."
        )
    else:
        summary = (
            f"OpenCV diagnostics and local YOLO detection completed ({len(detected_list)} object classes found). "
            "Add GEMINI_API_KEY in .env for rich multimodal activity and safety reasoning."
        )

    recommendations = []
    if metrics.get("visual_quality") == "Low Light / Dark":
        recommendations.append("Capture a brighter, well-lit site photo for better visual inspection accuracy.")
    elif metrics.get("visual_quality") == "Blurry / Low Sharpness":
        recommendations.append("Hold the camera steady or use higher shutter speed to reduce motion blur.")
    if not api_key:
        recommendations.append("Configure GEMINI_API_KEY in the backend .env file to enable multimodal Gemini Vision analysis.")
    if not yolo_model_path:
        recommendations.append("Optionally install `ultralytics` and set YOLO_MODEL_PATH to enable local bounding-box detection.")

    return {
        "analysis_mode": " + ".join(modes) if modes else "Basic Metadata Only",
        "ai_powered": False,
        "detected_objects": detected_list,
        "activities": [],
        "observations": observations,
        "safety_concerns": [],
        "summary": summary,
        "recommendations": recommendations,
        "image_metrics": metrics,
    }
