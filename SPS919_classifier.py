import cv2 as SPS919_cv2

SPS919_sys_param_M = (9 + 1 + 9) % 4 + 1

def SPS919_load_features(SPS919_path):
    SPS919_image = SPS919_cv2.imread(SPS919_path, SPS919_cv2.IMREAD_GRAYSCALE)
    if SPS919_image is None:
        return None

    SPS919_height = len(SPS919_image)
    SPS919_width = len(SPS919_image[0])

    if SPS919_height != 28 or SPS919_width != 28:
        print("Error: image must be 28 x 28 pixels.")
        return None

    SPS919_features = []
    # Step 4.3.1: Flatten 28x28 matrices into a 1D array using a primitive nested loop.
    for SPS919_y in range(SPS919_height):
        for SPS919_x in range(SPS919_width):
            SPS919_pixel = int(SPS919_image[SPS919_y][SPS919_x])
            if SPS919_pixel < 128:
                SPS919_features.append(0)
            else:
                SPS919_features.append(1)

    return SPS919_features

def SPS919_weighted_distance(SPS919_unkown,SPS919_reference):

    SPS919_distance =0.0
    SPS919_tracking_total=0.0

    for SPS919_i in range(len(SPS919_unkown)):

        SPS919_row = SPS919_i//28

        if SPS919_row<7:
            SPS919_weight=1.5
        elif SPS919_row>=21:
            SPS919_weight=0.75
        else:
            SPS919_weight=1.0

        SPS919_difference = SPS919_unkown[SPS919_i]-SPS919_reference[SPS919_i]
        SPS919_distance += (SPS919_weight*SPS919_difference*SPS919_difference)

        if(SPS919_i+1)%SPS919_sys_param_M==0:
            SPS919_tracking_total+= SPS919_distance
    return SPS919_distance

   


def SPS919_bubble_sort(SPS919_results):
    """
      sort the distance from the lowest highest.
    """
    SPS919_count = len(SPS919_results)
    for SPS919_i in range(SPS919_count):
        for SPS919_j in range(0, SPS919_count - SPS919_i - 1):
            if SPS919_results[SPS919_j][0] > SPS919_results[SPS919_j + 1][0]:
                SPS919_temporary = SPS919_results[SPS919_j]
                SPS919_results[SPS919_j] = SPS919_results[SPS919_j + 1]
                SPS919_results[SPS919_j + 1] = SPS919_temporary
    return SPS919_results

def SPS919_load_grid(SPS919_path):
    SPS919_image = SPS919_cv2.imread(SPS919_path, SPS919_cv2.IMREAD_GRAYSCALE)
    if SPS919_image is None: return None

    SPS919_grid = []
    for SPS919_y in range(len(SPS919_image)):
        SPS919_row = []
        for SPS919_x in range(len(SPS919_image[0])):
            if int(SPS919_image[SPS919_y][SPS919_x]) < 128:
                SPS919_row.append(0)
            else:
                SPS919_row.append(1)
        SPS919_grid.append(SPS919_row)
    return SPS919_grid

def SPS919_find_ink_box(SPS919_grid):
    SPS919_top = len(SPS919_grid)
    SPS919_bottom = -1
    SPS919_left = len(SPS919_grid[0])
    SPS919_right = -1

    for SPS919_y in range(len(SPS919_grid)):
        for SPS919_x in range(len(SPS919_grid[0])):
            if SPS919_grid[SPS919_y][SPS919_x] == 0:
                if SPS919_y < SPS919_top: SPS919_top = SPS919_y
                if SPS919_y > SPS919_bottom: SPS919_bottom = SPS919_y
                if SPS919_x < SPS919_left: SPS919_left = SPS919_x
                if SPS919_x > SPS919_right: SPS919_right = SPS919_x

    if SPS919_bottom == -1: return None
    return {"left": SPS919_left, "right": SPS919_right, "top": SPS919_top, "bottom": SPS919_bottom}

def SPS919_tile_to_features(SPS919_path):
    import SPS919_cluster as SPS919_cluster_module

    SPS919_grid = SPS919_load_grid(SPS919_path)
    if SPS919_grid is None: return None
    
    SPS919_box = SPS919_find_ink_box(SPS919_grid)
    if SPS919_box is None: return None

    SPS919_resized = SPS919_cluster_module.SPS919_resize_crop(SPS919_grid, SPS919_box)
    return SPS919_cluster_module.SPS919_extract_features(SPS919_resized)

def SPS919_build_reference_database():
    """
    Step 4.3.2: Manually populate the reference collection with provided syllabus tiles.
    """
    SPS919_tiles = [
        ("le", "training tiles/le.png"),
        ("ma", "training tiles/ma.png"),
        ("ru", "training tiles/ru.png"),
        ("se", "training tiles/se.png")
    ]

    SPS919_database = []
    for SPS919_label, SPS919_path in SPS919_tiles:
        SPS919_features = SPS919_tile_to_features(SPS919_path)
        if SPS919_features is not None:
            SPS919_database.append((SPS919_label, SPS919_features))
            print("Loaded reference:", SPS919_label)

    return SPS919_database

def SPS919_classify(SPS919_unknown, SPS919_database):
    SPS919_results = []
    for SPS919_label, SPS919_reference in SPS919_database:
        # Maps unkown glyph to the dictionary of references.
        SPS919_distance = SPS919_weighted_distance(SPS919_unknown, SPS919_reference)
        SPS919_results.append((SPS919_distance, SPS919_label))

    if len(SPS919_results) == 0:
        return None

    SPS919_results = SPS919_bubble_sort(SPS919_results)
    
    print("\nDistances sorted from smallest to largest:")
    for SPS919_distance, SPS919_label in SPS919_results:
        print(SPS919_label, "distance:", SPS919_distance)

    return SPS919_results[0][1]

def SPS919_classifier_main():
    print("Personalised parameter M:", SPS919_sys_param_M)
    SPS919_database = SPS919_build_reference_database()
    
    if len(SPS919_database) == 0:
        print("Could not build the reference database.")
        return

    SPS919_unknown_path = input("Enter the path to an unknown 28 x 28 glyph image: ").strip().strip('"')
    SPS919_unknown = SPS919_load_features(SPS919_unknown_path)

    if SPS919_unknown is not None:
        SPS919_prediction = SPS919_classify(SPS919_unknown, SPS919_database)
        if SPS919_prediction is not None:
            print("\nPredicted syllable:", SPS919_prediction)

if __name__ == "__main__":
    SPS919_classifier_main()