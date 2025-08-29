import cv2
import numpy as np
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# Global variables
x_offset, y_offset = 100, 100  # Initial position of clothing
scale = 1.0  # Initial scale of clothing
angle = 0  # Initial rotation angle
cloth_img = None  # Clothing image placeholder
use_camera = False  # Toggle between image and live camera

# Function to update the clothing position on the image
def update_clothing(image, cloth_img, x_offset, y_offset, scale, angle):
    new_width = int(cloth_img.shape[1] * scale)
    new_height = int(cloth_img.shape[0] * scale)
    cloth_resized = cv2.resize(cloth_img, (new_width, new_height))
    rotation_matrix = cv2.getRotationMatrix2D((new_width / 2, new_height / 2), angle, 1)
    cloth_rotated = cv2.warpAffine(cloth_resized, rotation_matrix, (new_width, new_height))
    
    if cloth_rotated.shape[2] == 4:
        b, g, r, alpha = cv2.split(cloth_rotated)
    else:
        b, g, r = cv2.split(cloth_rotated)
        alpha = np.ones_like(b) * 255
    
    cloth_mask = alpha / 255.0
    inverse_mask = 1 - cloth_mask
    
    y_end, x_end = y_offset + cloth_rotated.shape[0], x_offset + cloth_rotated.shape[1]
    if y_end > image.shape[0] or x_end > image.shape[1]:
        return image
    
    roi = image[y_offset:y_end, x_offset:x_end]
    for c in range(3):
        roi[:, :, c] = (cloth_mask * cloth_rotated[:, :, c] + inverse_mask * roi[:, :, c])
    image[y_offset:y_end, x_offset:x_end] = roi
    return image

# Mouse callback function
def mouse_callback(event, x, y, flags, param):
    global x_offset, y_offset, scale, angle
    if event == cv2.EVENT_LBUTTONDOWN:
        x_offset, y_offset = x, y
    elif event == cv2.EVENT_MOUSEWHEEL:
        scale *= 1.1 if flags > 0 else 0.9
    elif event == cv2.EVENT_RBUTTONDOWN:
        angle += 10

# Function to load an image using file dialog
def load_image(title="Select Image"):
    Tk().withdraw()
    file_path = askopenfilename(title=title)
    return cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

# Convert the clothing image to have transparency
def convert_to_png_with_transparency(img):
    img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    lower_white, upper_white = np.array([200, 200, 200]), np.array([255, 255, 255])
    white_mask = cv2.inRange(img[:, :, :3], lower_white, upper_white)
    img[white_mask == 255, 3] = 0
    return img

# Ask user to choose input method
choice = input("Select input method (1: Image, 2: Camera): ")
if choice == "1":
    user_img = load_image("Select User Image")
elif choice == "2":
    use_camera = True
cloth_img = load_image("Select Clothing Image")
cloth_img = convert_to_png_with_transparency(cloth_img)

cv2.namedWindow("Virtual Try-On")
cv2.setMouseCallback("Virtual Try-On", mouse_callback)

if use_camera:
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        updated_frame = update_clothing(frame.copy(), cloth_img, x_offset, y_offset, scale, angle)
        cv2.imshow("Virtual Try-On", updated_frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break
    cap.release()
else:
    while True:
        updated_image = update_clothing(user_img.copy(), cloth_img, x_offset, y_offset, scale, angle)
        cv2.imshow("Virtual Try-On", updated_image)
        if cv2.waitKey(1) & 0xFF == 27:
            break

cv2.destroyAllWindows()