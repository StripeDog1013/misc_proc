import argparse

from misc_proc.camera import add_camera_argument, show_camera


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="カメラIDを指定しての起動")
    add_camera_argument(parser)
    show_camera(parser.parse_args().cam)
