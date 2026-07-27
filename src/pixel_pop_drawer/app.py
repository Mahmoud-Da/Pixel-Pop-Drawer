"""Command-line entry point for Pixel Pop Drawer."""

from __future__ import annotations

import argparse
import tkinter as tk

from .common.controller import PixelPopDrawer


def main() -> None:
    parser = argparse.ArgumentParser(description="Animated automatic sticker drawer")
    parser.add_argument("--seed", type=int, help="repeat the same random sequence")
    args = parser.parse_args()
    root = tk.Tk()
    PixelPopDrawer(root, seed=args.seed)
    root.mainloop()


if __name__ == "__main__":
    main()
