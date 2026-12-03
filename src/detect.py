from collections import deque

import cv2
import numpy as np
import torch
from ultralytics import YOLO


class RipDetector:
    def __init__(
        self,
        weights: str,
        conf: float = 0.25,
        vote_window: int = 45,  # ~3 sn (saniyede ~15 işlenen kare); eval_detect.py val'de seçti
        vote_ratio: float = 0.6,
        imgsz: int = 640,
        device: str | int = 0,
        vote_seconds: float | None = None,  # verilirse pencere süreyle (zaman damgası) tanımlanır, kare sayısıyla değil
    ):
        if isinstance(device, int) and not torch.cuda.is_available():
            device = "cpu"
        self.model = YOLO(weights)
        self.conf = float(conf)
        self.vote_window = int(vote_window)
        self.vote_ratio = float(vote_ratio)
        self.imgsz = int(imgsz)
        self.device = device
        self.vote_seconds = vote_seconds
        self.history: deque[np.ndarray] = deque()
        self.times: deque[float] = deque()
        self.prev_gray: np.ndarray | None = None

    def reset(self) -> None:
        self.history.clear()
        self.times.clear()
        self.prev_gray = None

    def set_threshold(self, conf: float) -> None:
        self.conf = float(conf)

    def _draw_hud(
        self, vis: np.ndarray, status: str, color: tuple[int, int, int], conf: float, persistence: float
    ) -> None:
        h, w = vis.shape[:2]
        x1, y1, x2, y2 = 10, 10, min(w, 560), min(h, 82)
        if x2 > x1 and y2 > y1:
            vis[y1:y2, x1:x2] = (vis[y1:y2, x1:x2] * 0.4).astype(np.uint8)
        cv2.putText(vis, status, (18, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)
        sub = f"Guven {conf:.2f}  Sureklilik {persistence:.0%}"
        cv2.putText(vis, sub, (18, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1, cv2.LINE_AA)

    def process(self, frame_bgr: np.ndarray, t: float | None = None) -> tuple[np.ndarray, dict]:
        vis = frame_bgr.copy()
        h, w = frame_bgr.shape[:2]
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        quality_ok = float(gray.mean()) >= 40.0 and float(gray.std()) >= 12.0

        if not quality_ok:
            self.prev_gray = None
            self._draw_hud(vis, "Olcum yapilamiyor (goruntu kalitesi dusuk)", (0, 165, 255), 0.0, 0.0)
            return vis, {
                "alert": False,
                "confidence": 0.0,
                "persistence": 0.0,
                "flow_offshore": None,
                "quality_ok": False,
            }

        res = self.model.predict(
            frame_bgr, conf=self.conf, imgsz=self.imgsz, device=self.device, verbose=False, retina_masks=True
        )[0]
        if res.masks is not None and len(res.masks.data) > 0:
            masks_np = res.masks.data.cpu().numpy()
            mask = (masks_np > 0.5).any(axis=0).astype(np.uint8)
            if mask.shape != (h, w):
                mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST)
            confidence = float(res.boxes.conf.max().item()) if res.boxes is not None and len(res.boxes) > 0 else 0.0
        else:
            mask = np.zeros((h, w), dtype=np.uint8)
            confidence = 0.0

        dw, dh = max(1, w // 4), max(1, h // 4)
        self.history.append(cv2.resize(mask, (dw, dh), interpolation=cv2.INTER_NEAREST))
        if self.vote_seconds is not None and t is not None:
            # süre tabanlı pencere: son vote_seconds saniyedeki kareler
            self.times.append(t)
            while len(self.times) > 1 and t - self.times[0] > self.vote_seconds:
                self.times.popleft()
                self.history.popleft()
            full = len(self.times) > 1 and t - self.times[0] >= 0.95 * self.vote_seconds
        else:
            while len(self.history) > self.vote_window:
                self.history.popleft()
            full = len(self.history) == self.vote_window

        alert = False
        persistence = 0.0
        voted_small = np.zeros((dh, dw), dtype=np.uint8)
        if full:
            n = len(self.history)
            voted_small = (np.sum(self.history, axis=0) >= self.vote_ratio * n).astype(np.uint8)
            if int(voted_small.sum()) > 0.002 * (dw * dh):
                alert = True
                overlap = sum(bool(np.any(m & voted_small)) for m in self.history)
                persistence = overlap / n

        fw = 480
        fh = max(1, int(round(h * (fw / w))))
        flow_gray = cv2.resize(gray, (fw, fh), interpolation=cv2.INTER_AREA)
        flow_offshore: float | None = None
        if self.prev_gray is not None and self.prev_gray.shape == flow_gray.shape:
            flow = cv2.calcOpticalFlowFarneback(self.prev_gray, flow_gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            flow_mask = cv2.resize(mask, (fw, fh), interpolation=cv2.INTER_NEAREST) > 0
            if flow_mask.any():
                flow_offshore = float((-flow[..., 1][flow_mask]).mean())
            if mask.any():
                sx, sy = (w / fw) * 3.0, (h / fh) * 3.0
                for y in range(12, h, 24):
                    fy = min(fh - 1, int(y * fh / h))
                    for x in range(12, w, 24):
                        if mask[y, x]:
                            dx, dy = flow[fy, min(fw - 1, int(x * fw / w))]
                            ex, ey = int(round(x + dx * sx)), int(round(y + dy * sy))
                            cv2.arrowedLine(vis, (x, y), (ex, ey), (255, 255, 255), 1, tipLength=0.3)
        self.prev_gray = flow_gray

        unconfirmed = mask
        if alert:
            voted_full = cv2.resize(voted_small, (w, h), interpolation=cv2.INTER_NEAREST)
            v_bool = voted_full > 0
            vis[v_bool] = (vis[v_bool] * 0.55 + np.array([0.0, 0.0, 114.75])).astype(np.uint8)
            c_voted, _ = cv2.findContours(voted_full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(vis, c_voted, -1, (0, 0, 255), 3)
            unconfirmed = (mask & ~voted_full).astype(np.uint8)
        if unconfirmed.any():
            c_cur, _ = cv2.findContours(unconfirmed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(vis, c_cur, -1, (0, 255, 255), 1)

        if alert:
            self._draw_hud(vis, "CEKEN AKINTI TESPIT EDILDI", (0, 0, 255), confidence, persistence)
        else:
            self._draw_hud(vis, "Izleniyor...", (255, 255, 255), confidence, persistence)

        return vis, {
            "alert": alert,
            "confidence": confidence,
            "persistence": persistence,
            "flow_offshore": flow_offshore,
            "quality_ok": True,
        }


def run_video(src: str, dst: str, weights: str, conf: float = 0.25, max_seconds: float | None = None) -> dict:
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {src}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(dst, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    detector = RipDetector(weights=weights, conf=conf)
    max_frames = int(round(max_seconds * fps)) if max_seconds is not None else None
    frames, alert_frames, first_alert_s = 0, 0, None
    try:
        while max_frames is None or frames < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            annotated, info = detector.process(frame)
            writer.write(annotated)
            if info["alert"]:
                alert_frames += 1
                if first_alert_s is None:
                    first_alert_s = frames / fps
            frames += 1
    finally:
        cap.release()
        writer.release()
    return {"frames": frames, "alert_frames": alert_frames, "first_alert_s": first_alert_s}
