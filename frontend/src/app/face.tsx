import React, { useState, useRef } from "react";
import Image from "next/image";
import { Upload, Zap, Brain, Cpu } from "lucide-react";
import "../app/styles/face.css";

const VisionSynthesis = () => {
  const [stage, setStage] = useState("upload");
  const [image, setImage] = useState<string | null>(null);
  const [analysis, setAnalysis] = useState<{
    ml: { name: string; closestMatch: string | null; certainty: string };
    quantum: { name: string; closestMatch: string | null; certainty: string };
  } | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (event) => {
        if (event.target && typeof event.target.result === "string") {
          setImage(event.target.result);
        }
        setStage("scanning");

        setTimeout(() => {
          performAnalysis();
        }, 3000);
      };
      reader.readAsDataURL(file);
    }
  };

  const performAnalysis = () => {
    // Simulate detection - you can add real face detection logic here
    // For now, randomly decide if it's a match or unknown
    const isMatch = Math.random() > 0.5;

    const results = {
      ml: {
        name: isMatch ? "Sarah Johnson" : "Unknown",
        closestMatch: isMatch ? null : "Vichet",
        certainty: isMatch ? "98.7%" : "34.2%",
      },
      quantum: {
        name: isMatch ? "Sarah Johnson" : "Unknown",
        closestMatch: isMatch ? null : "Vichet",
        certainty: isMatch ? "99.2%" : "31.8%",
      },
    };

    setAnalysis(results);
    setStage("results");
  };

  const handleReset = () => {
    setStage("upload");
    setImage(null);
    setAnalysis(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="container">
      <div className="header">
        <div className="header-title-wrapper">
          <div className="header-line"></div>
          <h1 className="header-title">FACE RECOGNITION</h1>
          <div className="header-line header-line-right"></div>
        </div>
        <p className="header-subtitle">
          ⚡ CHAKKHO TEAM FACE RECOGNITION MODEL (QUANTUM & MACHINE LEARNING)
          v1.0
        </p>
      </div>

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

      {stage === "scanning" && image && (
        <div className="scanning-container">
          <div className="scanning-circle">
            <Image
              src={image}
              alt="Scanning"
              className="scanning-image"
              width={400}
              height={400}
            />
            <div className="scan-line"></div>
          </div>
          <p className="scanning-text">ANALYZING...</p>
        </div>
      )}

      {stage === "results" && analysis && image && (
        <div className="results-container">
          <div className="results-grid">
            <div className="panel">
              <div className="panel-header">
                <div className="panel-icon ml">
                  <Brain
                    style={{
                      width: "1.5rem",
                      height: "1.5rem",
                      color: "#60a5fa",
                    }}
                  />
                </div>
                <h3 className="panel-title ml">MACHINE LEARNING</h3>
              </div>
              <Image
                src={image}
                alt="ML Analysis"
                className="panel-image"
                width={400}
                height={400}
              />
              <div className="panel-info">
                <p className="panel-label">IDENTIFIED PERSON:</p>
                <h2 className="panel-name">
                  {analysis.ml.name}
                  {analysis.ml.closestMatch && (
                    <span className="closest-match">
                      {" "}
                      (Closest Match: {analysis.ml.closestMatch})
                    </span>
                  )}
                </h2>
                <p className="panel-label">MATCH CERTAINTY:</p>
                <div className="panel-certainty ml">
                  {analysis.ml.certainty}
                </div>
              </div>
            </div>

            <div className="panel">
              <div className="panel-header">
                <div className="panel-icon quantum">
                  <Cpu
                    style={{
                      width: "1.5rem",
                      height: "1.5rem",
                      color: "#c084fc",
                    }}
                  />
                </div>
                <h3 className="panel-title quantum">QUANTUM</h3>
              </div>
              <Image
                src={image}
                alt="Quantum Analysis"
                className="panel-image"
                width={400}
                height={400}
              />
              <div className="panel-info">
                <p className="panel-label">IDENTIFIED PERSON:</p>
                <h2 className="panel-name">
                  {analysis.quantum.name}
                  {analysis.quantum.closestMatch && (
                    <span className="closest-match">
                      {" "}
                      (Closest Match: {analysis.quantum.closestMatch})
                    </span>
                  )}
                </h2>
                <p className="panel-label">MATCH CERTAINTY:</p>
                <div className="panel-certainty quantum">
                  {analysis.quantum.certainty}
                </div>
              </div>
            </div>
          </div>

          <div className="results-button-container">
            <button className="flush-button" onClick={handleReset}>
              <Zap className="flush-icon" />
              FLUSH MATRIX
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default VisionSynthesis;
