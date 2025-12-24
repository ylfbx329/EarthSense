from pathlib import Path


def print_child(path):
    print(path.name)
    for child in path.iterdir():
        print(child.name)
        if child.is_dir():
            print_child(child)


path = r"E:\program\EarthSense\data\satellite\MODIS"

path = Path(path)
print_child(path)
