import { useRef, useState, useEffect } from "react";
import { useWebSocket } from "./useWebSocket";
import { useMediaStream } from "./useMediaStream";
import { Keypoints } from "../lib/types";

export function usePoseData() {
  const videoRef = useRef<HTMLVideoElement>(null) as React.RefObject<HTMLVideoElement>;
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [keypoints, setKeypoints] = useState<Keypoints | null>(null);

  useWebSocket(setKeypoints);
  useMediaStream(videoRef);

  return { videoRef, canvasRef, keypoints };
}
