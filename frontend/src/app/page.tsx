"use client";
import dynamic from "next/dynamic";
import FaceRecognitionApp from "./face";

export default function Home() {
  return <FaceRecognitionApp />;
}


// "use client";
// import dynamic from "next/dynamic";
// import { usePoseData } from "../app/hooks/usePoseData";

// // Dynamic imports
// const VideoFeed = dynamic(
//   () => import("../app/components/realtime_avatar/VideoFeed"),
//   { ssr: false }
// );
// const CanvasRenderer = dynamic(
//   () => import("../app/components/realtime_avatar/CanvasRenderer"),
//   { ssr: false }
// );

// export default function Home() {
//   const { videoRef, canvasRef, keypoints } = usePoseData();

//   return (
//     <div className="relative w-screen h-screen bg-black overflow-hidden m-0 p-0">
//       {/* 
//         This <style> tag forces the video and canvas to follow our rules 
//         regardless of what the library's JavaScript tries to set.
//       */}
//       <style
//         dangerouslySetInnerHTML={{
//           __html: `
//         /* Target the specific elements inside our container ID */
//         #force-fullscreen-container video,
//         #force-fullscreen-container canvas {
//           width: 100vw !important;
//           height: 100vh !important;
//           position: absolute !important;
//           top: 0 !important;
//           left: 0 !important;
//           right: 0 !important;
//           bottom: 0 !important;
//           object-fit: cover !important; /* Forces it to fill screen (crops edges) */
//           /* object-fit: contain !important;  <-- Use this instead if you want to see whole camera (black bars) */
//           margin: 0 !important;
//           max-width: none !important;
//           max-height: none !important;
//         }
//       `,
//         }}
//       />

//       {/* 
//          We give this div the ID "force-fullscreen-container" so the CSS above applies to it.
//       */}
//       <div id="force-fullscreen-container" className="absolute inset-0 z-0">
//         <VideoFeed ref={videoRef} />

//         {/* The canvas sits on top. Pointer events none allows clicks to pass through. */}
//         <div className="absolute inset-0 pointer-events-none z-10">
//           <CanvasRenderer
//             ref={canvasRef}
//             keypoints={keypoints}
//             videoRef={videoRef}
//           />
//         </div>
//       </div>
//     </div>
//   );
// }
