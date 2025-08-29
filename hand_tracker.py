import cv2
import mediapipe as mp
import numpy as np
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# Initialize MediaPipe Pose and Selfie Segmentation
mp_pose = mp.solutions.pose
mp_selfie_segmentation = mp.solutions.selfie_segmentation

pose = mp_pose.Pose()
segmentation_model = mp_selfie_segmentation.SelfieSegmentation(model_selection=1)

# Function to apply selfie segmentation on an image
def segment_image(image):
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Process the image for segmentation
    result = segmentation_model.process(image_rgb)

    # Generate a binary mask
    binary_mask = result.segmentation_mask > 0.5  # Threshold to create binary mask

    # Convert binary mask to uint8 image for visualization (255 for white, 0 for black)
    binary_mask_visual = (binary_mask * 255).astype(np.uint8)

    # Apply morphological operations to improve the mask edges
    kernel = np.ones((5, 5), np.uint8)
    morphed_mask = cv2.dilate(binary_mask_visual, kernel, iterations=1)

    # Apply the binary mask to the original image to show the foreground
    foreground_image = cv2.bitwise_and(image, image, mask=morphed_mask)

    return morphed_mask, foreground_image

# Function to process an image with pose and segmentation on the same output
def process_image_with_overlay(image):
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pose_results = pose.process(image_rgb)

    if pose_results.pose_landmarks:
        body_landmarks = pose_results.pose_landmarks

        # Draw pose keypoints and connections on the image
        for landmark in body_landmarks.landmark:
            x, y = int(landmark.x * image.shape[1]), int(landmark.y * image.shape[0])
            cv2.circle(image, (x, y), 5, (0, 255, 0), -1)

        # Draw connections between the landmarks
        for connection in mp_pose.POSE_CONNECTIONS:
            start_idx, end_idx = connection
            start_landmark = body_landmarks.landmark[start_idx]
            end_landmark = body_landmarks.landmark[end_idx]
            start_point = int(start_landmark.x * image.shape[1]), int(start_landmark.y * image.shape[0])
            end_point = int(end_landmark.x * image.shape[1]), int(end_landmark.y * image.shape[0])
            cv2.line(image, start_point, end_point, (0, 255, 0), 2)

    return image

# Function to process uploaded image (pose + segmentation combined)
def process_uploaded_image(image):
    # Apply segmentation
    morphed_mask, foreground_image = segment_image(image)

    # Apply pose estimation and overlay on image
    image_with_pose = process_image_with_overlay(foreground_image.copy())  # Overlay pose on the segmented foreground

    return image_with_pose

# Function to process camera feed with pose and segmentation combined
def segment_camera_feed():
    cap = cv2.VideoCapture(0)  # Open the webcam
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Apply segmentation
        morphed_mask, foreground_image = segment_image(frame)

        # Apply pose estimation and overlay on the segmented foreground
        frame_with_pose = process_image_with_overlay(foreground_image)

        # Display the combined result (pose + segmentation) in real-time
        cv2.imshow('Pose + Segmentation (Live)', frame_with_pose)

        # Exit on pressing 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

# Function to open file dialog and select an image file
def select_image():
    # Tkinter window setup
    root = Tk()
    root.withdraw()  # Hide the Tkinter root window

    # Open the file dialog to choose an image
    file_path = askopenfilename(
        title="Select an Image", 
        filetypes=[("Image files", ".jpg;.jpeg;*.png")]
    )
    return file_path

# Main function to choose between image or camera input
def main():
    print("Select input method:")
    print("1. Upload an Image")
    print("2. Real-time Camera Feed")
    
    choice = input("Enter 1 or 2: ").strip()
    
    if choice == '1':
        # User chooses to upload an image
        image_path = select_image()  # Let the user select an image
        if image_path:
            image = cv2.imread(image_path)
            image_with_pose = process_uploaded_image(image)  # Process the image
            
            # Display the combined result of pose and segmentation overlay
            cv2.imshow('Pose + Segmentation (Image)', image_with_pose)
            
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("No image selected.")
    
    elif choice == '2':
        # User chooses the real-time camera feed
        print("Starting real-time camera feed...")
        segment_camera_feed()  # Process the camera feed
    
    else:
        print("Invalid choice. Please choose 1 or 2.")

# Run the main function
if _name_ == "_main_":
    main()