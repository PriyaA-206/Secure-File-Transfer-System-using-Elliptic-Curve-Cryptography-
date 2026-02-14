from PIL import Image


# ===============================
#  HIDE BINARY DATA INSIDE IMAGE
# ===============================
def hide_data(image_path, data_bytes, output_path):
    """
    Store encrypted AES key or any bytes inside image using LSB.

    image_path: path to original image
    data_bytes: bytes to hide
    output_path: output stego-image path
    """

    img = Image.open(image_path)
    encoded = img.copy()
    pixels = encoded.load()

    # Convert bytes to bit string + terminator
    bit_string = ''.join(format(byte, '08b') for byte in data_bytes)
    bit_string += "1111111111111110"   # terminator bits

    data_index = 0
    data_len = len(bit_string)

    for y in range(img.height):
        for x in range(img.width):
            if data_index >= data_len:
                encoded.save(output_path)
                return True

            r, g, b = pixels[x, y]

            r = (r & ~1) | int(bit_string[data_index])
            pixels[x, y] = (r, g, b)

            data_index += 1

    encoded.save(output_path)
    return True



# ===============================
#  EXTRACT BINARY DATA FROM IMAGE
# ===============================
def extract_data(image_path):
    """
    Extract hidden bytes from stego image.
    """

    img = Image.open(image_path)
    pixels = img.load()

    binary = ""

    for y in range(img.height):
        for x in range(img.width):

            r, g, b = pixels[x, y]
            binary += str(r & 1)

            # detect terminator bits
            if binary.endswith("1111111111111110"):
                binary = binary[:-16] # remove terminator
                break

    bytes_list = []
    for i in range(0, len(binary), 8):
        byte = binary[i:i+8]
        bytes_list.append(int(byte, 2))

    return bytes(bytes_list)
