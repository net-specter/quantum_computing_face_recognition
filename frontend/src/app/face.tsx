"use client";

import React, { useState, useRef } from "react";
import Image from "next/image";
import { Upload, Zap, Brain, Cpu } from "lucide-react";
import "./styles/face.css";

/* ---------- TYPES ---------- */
type ApiResult = {
  status: string;
  message: string;
  prediction: string;
  confidence: number;
  image: string; // base64
};

type ApiResponse = {
  ml_result: ApiResult;
  quantum_result: ApiResult;
};

const VisionSynthesis = () => {
  const [stage, setStage] = useState<"upload" | "scanning" | "results">(
    "upload"
  );
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [data, setData] = useState<ApiResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);

  /* ---------- HELPERS ---------- */
  const jpegBase64 = (b64: string) => `data:image/jpeg;base64,${b64}`;
  const pngBase64 = (b64: string) => `data:image/png;base64,${b64}`;

  /* ---------- IMAGE UPLOAD ---------- */
  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (!selectedFile) return;

    setFile(selectedFile);
    setStage("scanning");

    const reader = new FileReader();
    reader.onload = () => {
      setPreview(reader.result as string);
    };
    reader.readAsDataURL(selectedFile);

    fetchRecognition(selectedFile);
  };

  /* ---------- API CALL ---------- */
  const fetchRecognition = async (imageFile: File) => {
    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", imageFile); // 🔑 backend expects "file"

      const res = await fetch(
        "https://diadelphous-frightfully-olivia.ngrok-free.dev/recognition/fetch_recognition",
        {
          method: "POST",
          body: formData,
        }
      );

      if (!res.ok) {
        throw new Error("Failed to fetch recognition result");
      }

      const json: ApiResponse = await res.json();
      setData(json);
      setStage("results");
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "Unknown error occurred";
      setError(errorMessage);
      setStage("upload");
    } finally {
      setLoading(false);
    }
  };

  /* ---------- RESET ---------- */
  const handleReset = () => {
    setStage("upload");
    setFile(null);
    setPreview(null);
    setData(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="container">
      {/* ---------- HEADER ---------- */}
      <div className="header">
        <div className="header-title-wrapper">
          <div className="header-line" />
          <h1 className="header-title">FACE RECOGNITION</h1>
          <div className="header-line header-line-right" />
        </div>
        <p className="header-subtitle">
          ⚡ CHAKKHO TEAM FACE RECOGNITION (QUANTUM & ML)
        </p>
      </div>

      {/* ---------- UPLOAD ---------- */}
      {stage === "upload" && (
        <div className="upload-container">
          <div className="upload-circle">
            <button
              className="upload-button"
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="upload-icon" />
              <span className="upload-text">UPLOAD IMAGE</span>
            </button>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleImageUpload}
            className="hidden-input"
          />
        </div>
      )}

      {/* ---------- SCANNING ---------- */}
      {stage === "scanning" && preview && (
        <div className="scanning-container">
          <div className="scanning-circle">
            <Image
              src={preview}
              alt="Scanning"
              width={400}
              height={400}
              unoptimized
              className="scanning-image"
            />
            <div className="scan-line" />
          </div>
          <p className="scanning-text">
            {loading ? "ANALYZING..." : "PROCESSING"}
          </p>
        </div>
      )}

      {/* ---------- RESULTS ---------- */}
      {stage === "results" && data && (
        <div className="results-container">
          <div className="results-grid">
            {/* ML PANEL */}
            <div className="panel">
              <div className="panel-header">
                <div className="panel-icon ml">
                  <Brain color="#60a5fa" size={24} />
                </div>
                <h3 className="panel-title ml">MACHINE LEARNING</h3>
              </div>

              <Image
                src={pngBase64(data.ml_result.image)}
                alt="ML Result"
                width={400}
                height={400}
                unoptimized
                className="panel-image"
              />

              <div className="panel-info">
                <p className="panel-label">PREDICTION</p>
                <h2 className="panel-name">{data.ml_result.prediction}</h2>
                <p className="panel-label">CONFIDENCE</p>
                <div className="panel-certainty ml">
                  {(data.ml_result.confidence * 100).toFixed(2)}%
                </div>
              </div>
            </div>

            {/* QUANTUM PANEL */}
            <div className="panel">
              <div className="panel-header">
                <div className="panel-icon quantum">
                  <Cpu color="#c084fc" size={24} />
                </div>
                <h3 className="panel-title quantum">QUANTUM</h3>
              </div>

              <Image
                src={jpegBase64(data.quantum_result.image)}
                alt="Quantum Result"
                width={400}
                height={400}
                unoptimized
                className="panel-image"
              />

              <div className="panel-info">
                <p className="panel-label">PREDICTION</p>
                <h2 className="panel-name">{data.quantum_result.prediction}</h2>
                <p className="panel-label">CONFIDENCE</p>
                <div className="panel-certainty quantum">
                  {(data.quantum_result.confidence * 100).toFixed(2)}%
                </div>
              </div>
            </div>
          </div>

          {/* ---------- RESET ---------- */}
          <div className="results-button-container">
            <button className="flush-button" onClick={handleReset}>
              <Zap className="flush-icon" />
              TRY ANOTHER IMAGE
            </button>
          </div>
        </div>
      )}

      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
};

export default VisionSynthesis;
