import { HAND_CONNECTIONS } from "./handConnections";
import { TRIANGULATION } from "./faceMeshTriangulation";
import { POSE_CONNECTIONS } from "./poseConnections";
import { Keypoints } from "./types";

export function drawKeypoints(ctx: CanvasRenderingContext2D, width: number, height: number, kp: Keypoints) {
  ctx.save();
  ctx.setTransform(-1, 0, 0, 1, width, 0);

  // Face mesh
  if (Array.isArray(kp.face)) {
    ctx.strokeStyle = "green";
    ctx.lineWidth = 0.5;
    ctx.globalAlpha = 1;
    ctx.fillStyle = "rgba(0,255,0,0.1)";
    for (let i = 0; i < TRIANGULATION.length; i += 3) {
      const a = kp.face[TRIANGULATION[i]];
      const b = kp.face[TRIANGULATION[i + 1]];
      const c = kp.face[TRIANGULATION[i + 2]];
      if (a && b && c) {
        ctx.beginPath();
        ctx.moveTo(a[0] * width, a[1] * height);
        ctx.lineTo(b[0] * width, b[1] * height);
        ctx.lineTo(c[0] * width, c[1] * height);
        ctx.closePath();
        ctx.stroke();
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1.0;
  }

  // Finger lines
  if (Array.isArray(kp.finger)) {
    ctx.strokeStyle = "blue";
    ctx.lineWidth = 2;
    kp.finger.forEach((hand: any[]) => {
      HAND_CONNECTIONS.forEach(([startIdx, endIdx]) => {
        const start = hand[startIdx];
        const end = hand[endIdx];
        if (start && end) {
          const [x1, y1] = [start[0] * width, start[1] * height];
          const [x2, y2] = [end[0] * width, end[1] * height];
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.stroke();
        }
      });
    });
  }

  // Body lines
  if (kp.pose && Object.keys(kp.pose).length > 0) {
    ctx.strokeStyle = "red";
    ctx.lineWidth = 3;
    POSE_CONNECTIONS.forEach(([startIdx, endIdx]) => {
      const start = kp.pose![startIdx];
      const end = kp.pose![endIdx];
      if (start && end) {
        const [x1, y1] = [start[0] * width, start[1] * height];
        const [x2, y2] = [end[0] * width, end[1] * height];
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();
      }
    });
  }

  ctx.restore();
}
