# Button Clicker

A fullscreen Linux click game with one large **CLICK** button. Each press adds one to the score. There are no menus, prompts, or dialogs. Press **Esc** to quit.

## Build the AppImage

On Ubuntu/Debian, install the build requirements:

```bash
sudo apt update
sudo apt install python3 python3-tk curl
```

Then:

```bash
chmod +x build-appimage.sh
./build-appimage.sh
```

The output is `ButtonClicker-x86_64.AppImage`.

**Runtime note:** this lightweight AppImage uses the host's Python 3 and Tkinter, so those must be installed on the target Linux system too.
