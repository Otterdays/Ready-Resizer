"""Create a simple icon file for the application."""

from PIL import Image, ImageDraw


def create_icon():
    """Create a resize icon."""
    size = 32
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw resize symbol
    draw.rectangle([4, 4, 28, 28], outline="white", width=2)
    draw.line([(20, 4), (28, 4), (28, 12)], fill="white", width=2)
    draw.line([(4, 20), (4, 28), (12, 28)], fill="white", width=2)

    img.save("icon.ico", format="ICO")
    print("Icon created: icon.ico")


if __name__ == "__main__":
    create_icon()
