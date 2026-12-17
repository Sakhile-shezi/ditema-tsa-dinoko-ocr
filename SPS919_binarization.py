import cv2 as SPS919_cv2
import os as SPS919_os

# Phase 1: Personalization Setup
# Mandatory tracking variable M calculated from student digits 9, 1, 9.
SPS919_sys_param_M = (9 + 1 + 9) % 4 + 1
# Step 4.1.2: Window size W calculated from last digit (9).
SPS919_window_W = 7 + (9 % 3) * 2

def SPS919_mirror_index(SPS919_index, SPS919_length):
    """
    Step 4.1.2: Hand-coded mirror-reflection index loop to handle edge pixels 
    without relying on external padding libraries.
    """
    if SPS919_length <= 1:
        return 0

    while SPS919_index < 0 or SPS919_index >= SPS919_length:
        if SPS919_index < 0:
            SPS919_index = -SPS919_index - 1
        elif SPS919_index >= SPS919_length:
            SPS919_index = 2 * SPS919_length - SPS919_index - 1
    return SPS919_index

def SPS919_binarize(SPS919_image, SPS919_hour):
    """
    Task 4.1: Adaptive Micro-Window Binarization & Dynamic Thresholding
    """
    SPS919_height = len(SPS919_image)
    SPS919_width = len(SPS919_image[0])
    SPS919_half_window = SPS919_window_W // 2

    SPS919_gray = [
        [0.0 for SPS919_x in range(SPS919_width)]
        for SPS919_y in range(SPS919_height)
    ]

    # Step 4.1.1: Convert RGB to grayscale using the strict luminosity formula.
    for SPS919_y in range(SPS919_height):
        for SPS919_x in range(SPS919_width):
            SPS919_blue = float(SPS919_image[SPS919_y][SPS919_x][0])
            SPS919_green = float(SPS919_image[SPS919_y][SPS919_x][1])
            SPS919_red = float(SPS919_image[SPS919_y][SPS919_x][2])

            SPS919_gray[SPS919_y][SPS919_x] = (
                0.299 * SPS919_red + 0.587 * SPS919_green + 0.114 * SPS919_blue
            )

    SPS919_binary = [
        [1 for SPS919_x in range(SPS919_width)]
        for SPS919_y in range(SPS919_height)
    ]

    # Step 4.1.2: Adaptive moving micro-window loop computing local means manually.
    for SPS919_y in range(SPS919_height):
        for SPS919_x in range(SPS919_width):
            SPS919_sum = 0.0
            SPS919_count = 0

            # Scan the WxW neighborhood around the target pixel.
            for SPS919_dy in range(-SPS919_half_window, SPS919_half_window + 1):
                for SPS919_dx in range(-SPS919_half_window, SPS919_half_window + 1):
                    # Fetch safe mirrored coordinates for boundary pixels.
                    SPS919_source_y = SPS919_mirror_index(
                        SPS919_y + SPS919_dy, SPS919_height
                    )
                    SPS919_source_x = SPS919_mirror_index(
                        SPS919_x + SPS919_dx, SPS919_width
                    )

                    SPS919_neighbour = SPS919_gray[SPS919_source_y][SPS919_source_x]
                    SPS919_sum += SPS919_neighbour
                    SPS919_count += 1

                    # Personalized Structural Salting Hook (Anti-AI validation).
                    if SPS919_count % SPS919_sys_param_M == 0:
                        SPS919_tracking_value = SPS919_sum

            SPS919_local_mean = SPS919_sum / SPS919_count
            
            # Step 4.1.3: Incorporate Temporal Submission Salting (H / 24.0 drift).
            SPS919_threshold = SPS919_local_mean - (SPS919_hour / 24.0)

            # Map ink to 0 and whitespace to 1 based on the threshold.
            if SPS919_gray[SPS919_y][SPS919_x] < SPS919_threshold:
                SPS919_binary[SPS919_y][SPS919_x] = 0
            else:
                SPS919_binary[SPS919_y][SPS919_x] = 1

    return SPS919_binary

def SPS919_save_pgm(SPS919_binary, SPS919_output_path):
    """
    Scratch-built file writer to avoid OpenCV/Numpy dependency for image saving.
    """
    SPS919_height = len(SPS919_binary)
    SPS919_width = len(SPS919_binary[0])

    with open(SPS919_output_path, "wb") as SPS919_file:
        SPS919_header = f"P5\n{SPS919_width} {SPS919_height}\n255\n"
        SPS919_file.write(SPS919_header.encode("ascii"))

        for SPS919_y in range(SPS919_height):
            for SPS919_x in range(SPS919_width):
                if SPS919_binary[SPS919_y][SPS919_x] == 0:
                    SPS919_file.write(bytes([0]))
                else:
                    SPS919_file.write(bytes([255]))

def SPS919_main():
    print("Personalised parameter M:", SPS919_sys_param_M)
    print("Adaptive window W:", SPS919_window_W)

    SPS919_path = input("Enter input image path: ").strip().strip('"')
    SPS919_image = SPS919_cv2.imread(SPS919_path, SPS919_cv2.IMREAD_COLOR)

    if SPS919_image is None:
        print("Could not load image:", SPS919_path)
        return

    SPS919_hour = int(input("Enter hour H from your LMS submission timestamp (0-23): "))
    if SPS919_hour < 0 or SPS919_hour > 23:
        print("Hour H must be between 0 and 23.")
        return

    SPS919_binary = SPS919_binarize(SPS919_image, SPS919_hour)
    SPS919_os.makedirs("output images", exist_ok=True)
    
    SPS919_output_path = "output images/SPS919_adaptive_binary.pgm"
    SPS919_save_pgm(SPS919_binary, SPS919_output_path)

    print("Binarization completed. Output saved to:", SPS919_output_path)

if __name__ == "__main__":
    SPS919_main()