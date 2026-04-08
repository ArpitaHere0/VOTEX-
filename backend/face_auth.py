import numpy as np
import base64
import cv2

# Optional imports for real embedding (Requires: pip install mtcnn keras-facenet opencv-python tensorflow)
try:
    from mtcnn import MTCNN
    from keras_facenet import FaceNet
    # Initialize globally so they load only once
    detector = MTCNN()
    embedder = FaceNet()
    HAS_FACENET = True
except ImportError:
    print("WARNING: mtcnn, keras_facenet, or tensorflow are missing.")
    print("Install via: pip install mtcnn keras-facenet opencv-python tensorflow")
    detector = None
    embedder = None
    HAS_FACENET = False

def extract_face_embedding(base64_image: str):
    """
    Decodes a base64 image (from the webcam), detects the face using MTCNN,
    aligns and normalizes it, and returns a unique 128D/512D embedding.
    """
    if not HAS_FACENET:
        print("MOCK EMBEDDING: Returning a static mock embedding because ML libraries are missing.")
        return [float(i * 0.01) for i in range(128)]

    try:
        # 1. Decode base64 to numpy array
        if base64_image.startswith('data:image'):
            base64_image = base64_image.split(',')[1]
            
        img_data = base64.b64decode(base64_image)
        nparr = np.frombuffer(img_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert BGR (OpenCV) to RGB (MTCNN expects RGB)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # 2. Detect face
        results = detector.detect_faces(img)
        if len(results) == 0:
            raise ValueError("No face detected in the image.")
        if len(results) > 1:
            raise ValueError("Multiple faces detected! Only one person is allowed.")
            
        # 3. Extract bounding box with margin
        x, y, w, h = results[0]['box']
        confidence = results[0]['confidence']
        
        if confidence < 0.95:
            raise ValueError("Face detection confidence too low. Improve lighting.")
            
        margin = 15
        x1 = max(0, x - margin)
        y1 = max(0, y - margin)
        x2 = min(img.shape[1], x + w + margin)
        y2 = min(img.shape[0], y + h + margin)
        
        face_pixels = img[y1:y2, x1:x2]
        
        # 4. Resize to 160x160 (FaceNet expected input)
        face_pixels = cv2.resize(face_pixels, (160, 160))
        
        # 5. Generate embedding directly (FaceNet handles internal standardizing of uint8 images)
        samples = np.expand_dims(face_pixels, axis=0)
        yhat = embedder.embeddings(samples)
        
        return yhat[0].tolist()
        
    except Exception as e:
        print(f"Embedding Extraction Failed: {e}")
        return None

def calculate_euclidean_distance(embedding1, embedding2):
    """
    Calculate the Euclidean distance between two embeddings.
    Embeddings can be lists or numpy arrays.
    """
    e1 = np.array(embedding1)
    e2 = np.array(embedding2)
    return np.linalg.norm(e1 - e2)

def verify_face(stored_embedding, captured_embedding, threshold=0.5):
    """
    Verify if the captured face embedding matches the stored one.
    Returns: (is_match, distance)
    """
    try:
        distance = calculate_euclidean_distance(stored_embedding, captured_embedding)
        is_match = distance < threshold
        return bool(is_match), float(distance)
    except Exception as e:
        print(f"Error in face verification: {e}")
        return False, float('inf')
