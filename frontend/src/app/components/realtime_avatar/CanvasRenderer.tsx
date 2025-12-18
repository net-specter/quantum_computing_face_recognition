import React, { useEffect, forwardRef } from "react";
import { drawKeypoints } from "../../lib/helpers";
import { Keypoints } from "../../lib/types";

type Props = {
  keypoints: Keypoints | null;
  videoRef: React.RefObject<HTMLVideoElement | null>;
};

const CanvasRenderer = forwardRef<HTMLCanvasElement, Props>(
  ({ keypoints, videoRef }, ref) => {
    useEffect(() => {
      let animId: number | null = null;
      const draw = () => {
        const canvas = (ref as React.RefObject<HTMLCanvasElement>).current;
        const video = videoRef.current;
        if (!canvas || !video) {
          animId = requestAnimationFrame(draw);
          return;
        }
        const ctx = canvas.getContext("2d");
        if (!ctx) {
          animId = requestAnimationFrame(draw);
          return;
        }
        const width = canvas.width || video.videoWidth;
        const height = canvas.height || video.videoHeight;
        ctx.clearRect(0, 0, width, height);
        if (keypoints) drawKeypoints(ctx, width, height, keypoints);
        animId = requestAnimationFrame(draw);
      };
      animId = requestAnimationFrame(draw);
      return () => {
        if (animId) cancelAnimationFrame(animId);
      };
    }, [keypoints, videoRef, ref]);

    return (
      <canvas
        ref={ref}
        width={1000}
        height={755}
        style={{
          position: "absolute",
          top: -185,
          left: 0,
          pointerEvents: "none",
        }}
      />
    );
  }
);

export default CanvasRenderer;
