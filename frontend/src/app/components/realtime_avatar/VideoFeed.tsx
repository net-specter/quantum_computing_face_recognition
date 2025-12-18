import React, { forwardRef } from "react";

const VideoFeed = forwardRef<HTMLVideoElement>((props, ref) => (
  <video
    ref={ref}
    width={1000}
    height={563}
    style={{
      position: "absolute",
      top: -180,
      left: 0,
      transform: "scaleX(-1)",
    }}
    playsInline
    muted
    {...props}
  />
));

export default VideoFeed;
