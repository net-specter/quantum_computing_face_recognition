"use client";

import { useEffect, useRef } from "react";
import { Keypoints } from "../lib/types";
import {WS_URL} from "../services/websocket";

export function useWebSocket(setKeypoints: (data: Keypoints) => void, wsUrl = WS_URL) {
  const wsRef = useRef<WebSocket | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const sendingRef = useRef(false);

  useEffect(() => {
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      try {
        setKeypoints(JSON.parse(event.data));
      } catch (e) {}  
      sendingRef.current = false; 
    };

    let stream: MediaStream | null = null;
    let stopped = false;

    const startStream = async () => {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      const video = document.createElement("video");
      video.srcObject = stream;
      await video.play();
      videoRef.current = video;

      const sendFrame = () => {
        if (stopped) return;
        if (!sendingRef.current && video.readyState === video.HAVE_ENOUGH_DATA) {
          const canvas = document.createElement("canvas");
          canvas.width = video.videoWidth;
          canvas.height = video.videoHeight;
          const ctx = canvas.getContext("2d");
          if (ctx) {
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            const dataUrl = canvas.toDataURL("image/jpeg", 0.7);
            if (wsRef.current?.readyState === WebSocket.OPEN) {
              wsRef.current.send(dataUrl);
              sendingRef.current = true;
            }
          }
        }
        setTimeout(sendFrame, 30); // Lower delay for higher FPS (e.g., 33ms for ~30fps)
      };
      sendFrame();
    };

    startStream();

    return () => {
      stopped = true;
      ws.close();
      if (stream) stream.getTracks().forEach((t) => t.stop());
    };
  }, [setKeypoints, wsUrl]);
}