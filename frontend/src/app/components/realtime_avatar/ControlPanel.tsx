// import {
//   CameraIcon,
//   ChevronDown,
//   Send,
//   PhoneIcon,
//   User2Icon,
// } from "lucide-react";
// import { useEffect, useState } from "react";
// import React from "react";
// import InputPhoneNumber from "../common/InputPhoneNumber";
// import countryCodes from "../lib/countryCodes.json";

// export default function ControlPanel() {
//   const [is3DMode, setIs3DMode] = React.useState(false);
//   const [cameras, setCameras] = useState<MediaDeviceInfo[]>([]);
//   const [selectedCamera, setSelectedCamera] = useState("");
//   const [inputValue, setInputValue] = useState("");
//   const [inputEmpty, setInputEmpty] = useState(true);
//   const [avartype, setAvatarType] = useState("avatar_1");
//   const [exportOption, setExportOption] = useState<"username" | "phone">(
//     "username"
//   );

//   const listAvartarType = [
//     { id: "avatar_1", img: "/icons/avatar_1.png" },
//     { id: "avatar_2", img: "/icons/avatar_2.png" },
//     { id: "avatar_3", img: "/icons/avatar_3.png" },
//     { id: "avatar_4", img: "/icons/avatar_4.png" },
//     { id: "avatar_5", img: "/icons/avatar_5.png" },
//   ];

//   const handleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
//     setInputValue(event.target.value);
//     setInputEmpty(false);
//     if (event.target.value === "") {
//       setInputEmpty(true);
//     }
//   };

//   const handleChangePhoneNumber = (
//     event: React.ChangeEvent<HTMLInputElement>
//   ) => {
//     // Allow only digits
//     const value = event.target.value.replace(/\D/g, "");
//     setPhone(value);
//     setInputEmpty(false);
//     if (event.target.value === "") {
//       setInputEmpty(true);
//     }
//   };

//   const check3DMode = (bool: boolean) => {
//     setIs3DMode(bool);
//   };

//   const onSentTelegram = () => {
//     console.log("Sending to Telegram:", inputValue);
//   };

//   useEffect(() => {
//     async function getCameras() {
//       try {
//         await navigator.mediaDevices.getUserMedia({ video: true });
//         const devices = await navigator.mediaDevices.enumerateDevices();
//         const videoDevices = devices.filter(
//           (device) => device.kind === "videoinput"
//         );

//         setCameras(videoDevices);
//         if (videoDevices.length > 0) {
//           setSelectedCamera(videoDevices[0].deviceId);
//         }
//       } catch (err) {
//         console.error("Error accessing cameras:", err);
//       }
//     }

//     getCameras();
//   }, []);

//   const [selectedCode, setSelectedCode] = useState(countryCodes[0]?.code || "");
//   const [phone, setPhone] = useState("");

//   // Full formatted phone number
//   const fullPhoneNumber = `${selectedCode}${phone}`;

//   return (
//     <>
//       <div className="h-[100vh] w-[34.74%] bg-[#142544] flex flex-col">
//         <div className="w-full flex items-center text-white mt-5 noselect">
//           <img
//             src="/icons/control-panel-svgrepo.svg"
//             alt="Control Panel Icon"
//             className="h-8 w-8 ml-6 mr-4"
//           />
//           <p className="text-2xl font-bold">CONTROL PANEL</p>
//         </div>
//         <div className="justify-center flex">
//           <hr className="w-full border-2 border-white/50 mx-auto mt-7 mb-[1vh]" />
//         </div>
//         <div>
//           {/* CONTROL PANEL CONTENT */}
//           <div className="flex flex-col text-white px-6 pb-6 pt-3 w-full h-[87vh] overflow-y-auto no-scrollbar">
//             {/* Camera Section */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">CAMERA SECTION</p>
//               <div className="relative w-full">
//                 <select
//                   className="w-full p-3 pr-10 rounded-md bg-[#142544] border border-gray-600 focus:outline-none text-lg cursor-pointer appearance-none"
//                   value={selectedCamera}
//                   onChange={(e) => setSelectedCamera(e.target.value)}
//                 >
//                   {cameras.map((camera) => (
//                     <option key={camera.deviceId} value={camera.deviceId}>
//                       {camera.label || `Camera ${camera.deviceId}`}
//                     </option>
//                   ))}
//                 </select>

//                 {/* Custom arrow */}
//                 <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none pr-[-3px]" />
//               </div>
//             </div>

//             {/* Avatar Mode */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">AVATAR MODE</p>
//               <div className="flex gap-4">
//                 <button
//                   onClick={() => check3DMode(false)}
//                   className={`w-full px-4 py-3 rounded-md duration-200 ${
//                     !is3DMode
//                       ? "bg-[#4C8BF5] hover:bg-[#74A8FF] font-bold"
//                       : "hover:bg-[#74A8FF] border border-gray-500"
//                   } cursor-pointer`}
//                 >
//                   2D SKELETON
//                 </button>
//                 <button
//                   onClick={() => check3DMode(true)}
//                   className={`w-full px-4 py-3 rounded-md duration-200 ${
//                     is3DMode
//                       ? "bg-[#4C8BF5] hover:bg-[#74A8FF] font-bold"
//                       : "hover:bg-[#74A8FF] border border-gray-500"
//                   } cursor-pointer`}
//                 >
//                   3D SKELETON
//                 </button>
//               </div>
//             </div>

//             {/* Avatar Type */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">ACTION</p>
//               <button className="w-full flex items-center justify-center gap-2 px-6 py-3 rounded-md bg-[#142544] hover:bg-[#74A8FF] border-1 border-white font-bold cursor-pointer duration-200">
//                 <CameraIcon className="h-6 w-6 mr-1" />
//                 CAPTURE POSE
//               </button>
//             </div>

//             {/* Actions */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">AVATAR TYPE</p>
//               <div className="flex justify-center items-center">
//                 <div className="flex gap-4">
//                   {listAvartarType.map((avatar) => (
//                     <button
//                       key={avatar.id}
//                       className={`w-full rounded-md border-1 border-white font-bold cursor-pointer duration-200 ${
//                         avartype === avatar.id
//                           ? "ring-2 ring-white bg-[#4C8BF5] hover:bg-[#74A8FF] "
//                           : " hover:bg-[#74A8FF] "
//                       }`}
//                       onClick={() => setAvatarType(avatar.id)}
//                     >
//                       <img
//                         src={avatar.img}
//                         alt={avatar.id}
//                         className="w-full h-full object-cover rounded-md"
//                       />
//                     </button>
//                   ))}
//                 </div>
//               </div>
//             </div>

//             {/* Captured Pose */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">CAPTURED POSE</p>
//               <div className="border border-dashed border-gray-500 rounded-md h-24 flex items-center justify-center text-gray-400 text-sm">
//                 Click 'CAPTURE POSE' to save snapshots.
//               </div>
//             </div>

//             {/* toggle sent by phone number or username */}
//             {/* <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">EXPORT OPTION</p>
//               <div className="flex gap-4">
//                 <button
//                   onClick={() => setExportOption("username")}
//                   className={`flex justify-center w-full px-4 py-3 rounded-md font-bold ${
//                     exportOption === "username"
//                       ? "bg-[#6D28D9] hover:bg-[#5B21B6]"
//                       : "hover:bg-[#5B21B6] border border-gray-500"
//                   } cursor-pointer`}
//                 >
//                   <User2Icon className="h-6 w-6 mr-3" strokeWidth={2} />
//                   USERNAME
//                 </button>
//                 <button
//                   onClick={() => setExportOption("phone")}
//                   className={`flex justify-center w-full px-4 py-3 rounded-md font-bold ${
//                     exportOption === "phone"
//                       ? "bg-[#6D28D9] hover:bg-[#5B21B6]"
//                       : "hover:bg-[#5B21B6] border border-gray-500"
//                   } cursor-pointer`}
//                 >
//                   <PhoneIcon className="h-6 w-6 mr-3" strokeWidth={2} />
//                   PHONE NUMBER
//                 </button>
//               </div>
//             </div> */}

//             {/* Export */}
//             <div className="mb-6">
//               <p className="text-lg font-semibold mb-2">EXPORT</p>

//               <div className="flex flex-col gap-4">
//                 {/* {exportOption === "username" ? (
//                   <input
//                     value={inputValue}
//                     onChange={handleChange}
//                     type="text"
//                     placeholder="e.g., YourUsername"
//                     className="w-full p-3 text-[16px] rounded-md bg-[#2A0A5E] border border-gray-600 focus:outline-none"
//                   />
//                 ) : (
//                   <InputPhoneNumber
//                     selectedCode={selectedCode}
//                     setSelectedCode={setSelectedCode}
//                     phone={phone}
//                     handleChange={handleChangePhoneNumber}
//                     countryCodes={countryCodes}
//                   />
//                 )} */}
//                 <input
//                   value={inputValue}
//                   onChange={handleChange}
//                   type="text"
//                   placeholder="Telegram Username or Phone Number"
//                   className="w-full p-3 text-[16px] rounded-md bg-[#142544] border border-gray-600 focus:outline-none"
//                 />
//                 <button
//                   onClick={onSentTelegram}
//                   disabled={inputEmpty}
//                   className="flex items-center justify-center gap-2 px-6 py-3 rounded-md bg-[#4C8BF5] hover:bg-[#74A8FF] border border-gray-600 font-bold cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-[#142544] disabled:bg-[#142544]"
//                 >
//                   <Send className="h-6 w-6 mr-1" />
//                   EXPORT TO TELEGRAM
//                 </button>
//               </div>
//             </div>

//             {/* Footer */}
//             <div className="text-xs text-center text-gray-400 mt-auto pt-6">
//               Powered By Next.js, FastAPI, Mediapipe.
//               <br /> MIT License © CADT IDRI
//             </div>
//           </div>
//         </div>
//       </div>
//     </>
//   );
// }
