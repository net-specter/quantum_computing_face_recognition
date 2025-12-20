// import { GhostIcon, ImageIcon, SquareX } from "lucide-react";
// import "@/styles/animations.css";
// import { useRouter } from "next/navigation";

// export default function Sidebar({
//   currentPage,
//   closeSidebar,
//   visible = true,
//   id = "sidebar",
// }: {
//   currentPage?: string;
//   closeSidebar?: () => void;
//   visible?: boolean;
//   id?: string;
// }) {
//   const animationClass = visible ? "slideInFromRight" : "slideInFromLeft";
//   const router = useRouter();

//   return (
//     <div
//       id={id}
//       className={`${animationClass} h-[100vh] w-[22.74%] text-white fixed inset-0 bg-[#142544]/70 backdrop-blur-sm flex flex-col z-50`}
//     >
//       <div
//         className="p-3 bg-[#4C8BF5] absolute end-[-40px] top-0 m-4 rounded-full border-2 border-white cursor-pointer hover:bg-[#74A8FF] duration-150"
//         onClick={closeSidebar}
//       >
//         <SquareX />
//       </div>
//       <div className="h-20 w-full flex items-center pl-3 text-white">
//         <p className="text-3xl font-bold pl-3 noselect">AvatarForge</p>
//       </div>
//       <div className="flex-col text-xl font-bold">
//         <div
//           className={`flex items-center gap-2 pl-6 py-4 ${
//             currentPage === "real-time-avatar" ? "bg-[#4C8BF5]" : ""
//           } hover:bg-[#74A8FF] cursor-pointer duration-350 noselect`}
//           onClick={() => {
//             router.push("/real-time-avatar");
//             if (closeSidebar) closeSidebar();
//           }}
//         >
//           <GhostIcon className="inline-block mr-2" />
//           <p>Real Time Avatar</p>
//         </div>
//         <div
//           className={`flex items-center gap-2 pl-6 py-4 ${
//             currentPage === "trending-image-generator" ? "bg-[#4C8BF5]" : ""
//           } hover:bg-[#74A8FF] cursor-pointer duration-350 noselect`}
//           onClick={() => {
//             router.push("/trending-image-generator");
//             if (closeSidebar) closeSidebar();
//           }}
//         >
//           <ImageIcon className="inline-block mr-2" />
//           <p>Trending Image Generator</p>
//         </div>
//       </div>
//     </div>
//   );
// }
