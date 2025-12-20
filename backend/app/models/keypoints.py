from typing import List, Dict, Optional
from pydantic import BaseModel

class PoseKeypoints(BaseModel):
    pose: Dict[int, List[float]]

class FaceKeypoints(BaseModel):
    face: List[List[float]]

class HandKeypoints(BaseModel):
    finger: List[List[List[float]]]

class KeypointsResponse(BaseModel):
    pose: Optional[Dict[int, List[float]]] = {}
    face: Optional[List[List[float]]] = []
    finger: Optional[List[List[List[float]]]] = []
