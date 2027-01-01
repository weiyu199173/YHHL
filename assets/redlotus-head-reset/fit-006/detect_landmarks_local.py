"""Local Face Landmarker model inference. Inputs and full point arrays remain
private. Only aggregate metrics and fitted derived mesh may be public."""
from pathlib import Path
import sys, time, json, numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
D=Path(__file__).resolve().parent
opts=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(D/'face_landmarker.task')),running_mode=vision.RunningMode.IMAGE,num_faces=1,min_face_detection_confidence=.25,min_face_presence_confidence=.25,output_facial_transformation_matrixes=True)
landmarker=vision.FaceLandmarker.create_from_options(opts)
for arg in sys.argv[1:]:
 path=Path(arg);im=Image.open(path).convert('RGB');a=np.asarray(im)
 start=time.monotonic();r=landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=a));elapsed=time.monotonic()-start
 n=len(r.face_landmarks);print(path.name,n,elapsed,flush=True)
 if n:
  pts=np.array([[x.x*a.shape[1],x.y*a.shape[0],x.z*a.shape[1]]for x in r.face_landmarks[0]])
  np.savez_compressed(D/(path.stem+'-landmarks-private.npz'),points=pts,size=np.array(im.size),pose=r.facial_transformation_matrixes[0])
landmarker.close()
