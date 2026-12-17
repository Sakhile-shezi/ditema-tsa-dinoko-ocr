import cv2 as SPS919_cv2
import SPS919_classifier as SPS919_classifier_module
import SPS919_binarization as SPS919_binarization_module
import os as SPS919_os

SPS919_sys_param_M = (9 + 1 + 9) % 4 + 1

def SPS919_find_runs(SPS919_values):
    """
    Identify character boundaries by tracking groups of 
    zero ink  separating continuous ink regions.
    """
    SPS919_runs = []
    SPS919_start = -1
    SPS919_last_ink = -1

    for SPS919_index in range(len(SPS919_values)):
        if SPS919_values[SPS919_index] > 0: 
            if SPS919_start == -1:
                SPS919_start = SPS919_index
            else:
                SPS919_gap = SPS919_index - SPS919_last_ink - 1
               
                if SPS919_gap >= 1:
                    SPS919_runs.append((SPS919_start, SPS919_last_ink))
                    SPS919_start = SPS919_index
            SPS919_last_ink = SPS919_index

    if SPS919_start != -1:
        SPS919_runs.append((SPS919_start, SPS919_last_ink))

    return SPS919_runs

def SPS919_compute_projections(SPS919_binary):
    
    # Axis summation routines.
    
    SPS919_height = len(SPS919_binary)
    SPS919_width = len(SPS919_binary[0])
    
    # Compute sum array of rows
    SPS919_row_sums = []
    SPS919_tracking_val = 0

    for SPS919_y in range(SPS919_height):
        SPS919_ink_count = 0
        for SPS919_x in range(SPS919_width):
            if SPS919_binary[SPS919_y][SPS919_x] == 0:
                SPS919_ink_count += 1
        SPS919_row_sums.append(SPS919_ink_count)
        
    
        if (SPS919_y + 1) % SPS919_sys_param_M == 0:
            SPS919_tracking_val += SPS919_ink_count

    # Compute sum array of columns (axis=0)
    SPS919_column_sums = []
    for SPS919_x in range(SPS919_width):
        SPS919_ink_count = 0
        for SPS919_y in range(SPS919_height):
            if SPS919_binary[SPS919_y][SPS919_x] == 0:
                SPS919_ink_count += 1
        SPS919_column_sums.append(SPS919_ink_count)

    return SPS919_row_sums, SPS919_column_sums

def SPS919_find_components(SPS919_binary, SPS919_column_projection):
    SPS919_height = len(SPS919_binary)
    # Isolate vertical strips (character blocks) first
    SPS919_column_runs = SPS919_find_runs(SPS919_column_projection)
    SPS919_components = []

    for SPS919_left, SPS919_right in SPS919_column_runs:
        SPS919_row_projection = []
        for SPS919_y in range(SPS919_height):
            SPS919_ink_count = 0
            # Scan only within the bounded vertical strip
            for SPS919_x in range(SPS919_left, SPS919_right + 1):
                if SPS919_binary[SPS919_y][SPS919_x] == 0:
                    SPS919_ink_count += 1
            SPS919_row_projection.append(SPS919_ink_count)

        # Isolate horizontal segments within the strip to find exact character coords
        SPS919_row_runs = SPS919_find_runs(SPS919_row_projection)

        for SPS919_top, SPS919_bottom in SPS919_row_runs:
            SPS919_box_left = SPS919_right
            SPS919_box_right = SPS919_left

            # Shrink-wrap the bounding box to the exact ink limits
            for SPS919_y in range(SPS919_top, SPS919_bottom + 1):
                for SPS919_x in range(SPS919_left, SPS919_right + 1):
                    if SPS919_binary[SPS919_y][SPS919_x] == 0:
                        if SPS919_x < SPS919_box_left: SPS919_box_left = SPS919_x
                        if SPS919_x > SPS919_box_right: SPS919_box_right = SPS919_x

            SPS919_components.append({
                "left": SPS919_box_left,
                "right": SPS919_box_right,
                "top": SPS919_top,
                "bottom": SPS919_bottom
            })

    return SPS919_components

def SPS919_overlap_ratio(SPS919_first, SPS919_second):
    """
    Helper function to calculate the percentage of shared bounding projection space.
    """
    SPS919_overlap_left = max(SPS919_first["left"], SPS919_second["left"])
    SPS919_overlap_right = min(SPS919_first["right"], SPS919_second["right"])
    SPS919_overlap_width = max(0, SPS919_overlap_right - SPS919_overlap_left + 1)

    SPS919_first_width = SPS919_first["right"] - SPS919_first["left"] + 1
    SPS919_second_width = SPS919_second["right"] - SPS919_second["left"] + 1
    SPS919_total_width = SPS919_first_width + SPS919_second_width

    if SPS919_total_width == 0: return 0.0
    return SPS919_overlap_width / SPS919_total_width

def SPS919_apply_overlap_hook(SPS919_components):
    """
    Reads syllables top-to-bottom if they are stacked in a nested tier block.
    """
    SPS919_count = len(SPS919_components)
    SPS919_pointers = []
    
    for SPS919_index in range(SPS919_count):
        SPS919_pointers.append(SPS919_index)

    # Sort the pointers left-to-right to establish cursor baseline.
    for SPS919_i in range(1, SPS919_count):
        SPS919_current = SPS919_pointers[SPS919_i]
        SPS919_j = SPS919_i - 1
        while SPS919_j >= 0 and SPS919_components[SPS919_pointers[SPS919_j]]["left"] > SPS919_components[SPS919_current]["left"]:
            SPS919_pointers[SPS919_j + 1] = SPS919_pointers[SPS919_j]
            SPS919_j -= 1
        SPS919_pointers[SPS919_j + 1] = SPS919_current

    SPS919_groups = []
    SPS919_hook_triggered = False

    # Step 4.5.2: Overlap Area Threshold Hook (> 15%)
    for SPS919_pointer in SPS919_pointers:
        SPS919_joined = False
        if len(SPS919_groups) > 0:
            for SPS919_member in SPS919_groups[-1]:
                # If they share > 15% width, group them for vertical sorting.
                if SPS919_overlap_ratio(SPS919_components[SPS919_member], SPS919_components[SPS919_pointer]) > 0.15:
                    SPS919_joined = True

        if SPS919_joined:
            SPS919_groups[-1].append(SPS919_pointer)
            SPS919_hook_triggered = True
        else:
            SPS919_groups.append([SPS919_pointer])

    # Alternate pointer pathing: Sort vertically (top-to-bottom) within stacked groups.
    for SPS919_group in SPS919_groups:
        for SPS919_i in range(1, len(SPS919_group)):
            SPS919_current = SPS919_group[SPS919_i]
            SPS919_j = SPS919_i - 1
            while SPS919_j >= 0 and SPS919_components[SPS919_group[SPS919_j]]["top"] > SPS919_components[SPS919_current]["top"]:
                SPS919_group[SPS919_j + 1] = SPS919_group[SPS919_j]
                SPS919_j -= 1
            SPS919_group[SPS919_j + 1] = SPS919_current

    SPS919_pointer_order = []
    for SPS919_group in SPS919_groups:
        for SPS919_pointer in SPS919_group:
            SPS919_pointer_order.append(SPS919_pointer)

    if SPS919_hook_triggered:
        print("Overlap hook triggered.")
    
    SPS919_ordered = []
    for SPS919_pointer in SPS919_pointer_order:
        SPS919_ordered.append(SPS919_components[SPS919_pointer])

    return SPS919_ordered

def SPS919_resize_crop(SPS919_binary, SPS919_component):
    SPS919_left = SPS919_component["left"]
    SPS919_right = SPS919_component["right"]
    SPS919_top = SPS919_component["top"]
    SPS919_bottom = SPS919_component["bottom"]

    SPS919_crop = []
    for SPS919_y in range(SPS919_top, SPS919_bottom + 1):
        SPS919_row = []
        for SPS919_x in range(SPS919_left, SPS919_right + 1):
            SPS919_row.append(SPS919_binary[SPS919_y][SPS919_x])
        SPS919_crop.append(SPS919_row)

    return SPS919_bilinear_resize(SPS919_crop)

def SPS919_bilinear_resize(SPS919_source, SPS919_new_height=28, SPS919_new_width=28):
    SPS919_old_height = len(SPS919_source)
    SPS919_old_width = len(SPS919_source[0])
    SPS919_result = []

    for SPS919_y in range(SPS919_new_height):
        SPS919_row = []
        for SPS919_x in range(SPS919_new_width):
            SPS919_source_y = min(max((SPS919_y * (SPS919_old_height - 1) / (SPS919_new_height - 1)), 0), SPS919_old_height - 1)
            SPS919_source_x = min(max((SPS919_x * (SPS919_old_width - 1) / (SPS919_new_width - 1)), 0), SPS919_old_width - 1)

            SPS919_y0 = int(SPS919_source_y)
            SPS919_x0 = int(SPS919_source_x)
            SPS919_y1 = min(SPS919_y0 + 1, SPS919_old_height - 1)
            SPS919_x1 = min(SPS919_x0 + 1, SPS919_old_width - 1)

            SPS919_dy = SPS919_source_y - SPS919_y0
            SPS919_dx = SPS919_source_x - SPS919_x0

            SPS919_top_left = SPS919_source[SPS919_y0][SPS919_x0]
            SPS919_top_right = SPS919_source[SPS919_y0][SPS919_x1]
            SPS919_bottom_left = SPS919_source[SPS919_y1][SPS919_x0]
            SPS919_bottom_right = SPS919_source[SPS919_y1][SPS919_x1]

            SPS919_top = (SPS919_top_left * (1 - SPS919_dx) + SPS919_top_right * SPS919_dx)
            SPS919_bottom = (SPS919_bottom_left * (1 - SPS919_dx) + SPS919_bottom_right * SPS919_dx)
            SPS919_value = (SPS919_top * (1 - SPS919_dy) + SPS919_bottom * SPS919_dy)

            SPS919_row.append(SPS919_value)
        SPS919_result.append(SPS919_row)

    return SPS919_result

def SPS919_extract_features(SPS919_resized):
    SPS919_features = []
    for SPS919_y in range(28):
        for SPS919_x in range(28):
            if SPS919_resized[SPS919_y][SPS919_x] < 0.5:
                SPS919_features.append(0)
            else:
                SPS919_features.append(1)
    return SPS919_features

def SPS919_draw_boxes_ppm(SPS919_binary, SPS919_components, SPS919_output_path):
    """
    Scratch-built RGB visualizer generating raw .
    """
    SPS919_height = len(SPS919_binary)
    SPS919_width = len(SPS919_binary[0])

    SPS919_canvas = []
    for SPS919_y in range(SPS919_height):
        SPS919_row = []
        for SPS919_x in range(SPS919_width):
            # Translate binary map to RGB lists: 0 -> Black, 1 -> White
            if SPS919_binary[SPS919_y][SPS919_x] == 0:
                SPS919_row.append([0, 0, 0])
            else:
                SPS919_row.append([255, 255, 255])
        SPS919_canvas.append(SPS919_row)

    # Draw manual red borders around segment coordinates
    for SPS919_component in SPS919_components:
        SPS919_left = max(SPS919_component["left"] - 1, 0)
        SPS919_right = min(SPS919_component["right"] + 1, SPS919_width - 1)
        SPS919_top = max(SPS919_component["top"] - 1, 0)
        SPS919_bottom = min(SPS919_component["bottom"] + 1, SPS919_height - 1)

        for SPS919_x in range(SPS919_left, SPS919_right + 1):
            SPS919_canvas[SPS919_top][SPS919_x] = [255, 0, 0]
            SPS919_canvas[SPS919_bottom][SPS919_x] = [255, 0, 0]
        for SPS919_y in range(SPS919_top, SPS919_bottom + 1):
            SPS919_canvas[SPS919_y][SPS919_left] = [255, 0, 0]
            SPS919_canvas[SPS919_y][SPS919_right] = [255, 0, 0]

    with open(SPS919_output_path, "wb") as SPS919_file:
        SPS919_header = f"P6\n{SPS919_width} {SPS919_height}\n255\n"
        SPS919_file.write(SPS919_header.encode("ascii"))
        for SPS919_y in range(SPS919_height):
            for SPS919_x in range(SPS919_width):
                SPS919_r, SPS919_g, SPS919_b = SPS919_canvas[SPS919_y][SPS919_x]
                SPS919_file.write(bytes([SPS919_r, SPS919_g, SPS919_b]))


def SPS919_main():
    print("Personalised parameter M:", SPS919_sys_param_M)
    # Added this line to print Window W from the binarization module
    print("Adaptive window W:", SPS919_binarization_module.SPS919_window_W)
    
    SPS919_path = input("Enter input image path: ").strip().strip('"')
    SPS919_image = SPS919_cv2.imread(SPS919_path, SPS919_cv2.IMREAD_COLOR)

    if SPS919_image is None:
        print("Could not load image:", SPS919_path)
        return

    SPS919_hour = int(input("Enter hour H from your LMS submission timestamp (0-23): "))
    if SPS919_hour < 0 or SPS919_hour > 23:
        print("Hour H must be between 0 and 23.")
        return

    SPS919_binary = SPS919_binarization_module.SPS919_binarize(SPS919_image, SPS919_hour)
    
    SPS919_row_sums, SPS919_column_sums = SPS919_compute_projections(SPS919_binary)
    SPS919_components = SPS919_find_components(SPS919_binary, SPS919_column_sums)
    SPS919_components = SPS919_apply_overlap_hook(SPS919_components)

    if len(SPS919_components) == 0:
        print("No components detected.")
        return

    SPS919_os.makedirs("output images", exist_ok=True)
    SPS919_binarization_module.SPS919_save_pgm(SPS919_binary, "output images/SPS919_adaptive_binary.pgm")
    
    # Added this line to print the completion message
    print("Binarization completed. Output saved to: output images/SPS919_adaptive_binary.pgm")
    
    SPS919_draw_boxes_ppm(SPS919_binary, SPS919_components, "output images/SPS919_bounding_boxes.ppm")
    SPS919_database = SPS919_classifier_module.SPS919_build_reference_database()

    if len(SPS919_database) == 0:
        return

    SPS919_word = []
    for SPS919_index in range(len(SPS919_components)):
        SPS919_component = SPS919_components[SPS919_index]
        SPS919_resized = SPS919_resize_crop(SPS919_binary, SPS919_component)
        SPS919_features = SPS919_extract_features(SPS919_resized)
        
        SPS919_prediction = SPS919_classifier_module.SPS919_classify(SPS919_features, SPS919_database)

        if SPS919_prediction is not None:
            SPS919_word.append(SPS919_prediction)

    print("\nPredicted word:", "".join(SPS919_word))

if __name__ == "__main__":
    SPS919_main()
    