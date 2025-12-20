type RecognitionResult = {
  status: string;
  message: string;
  prediction: string;
  confidence: number;
  image: string; // base64
};

type ApiResponse = {
  quantum_result: RecognitionResult;
  ml_result: RecognitionResult;
};
