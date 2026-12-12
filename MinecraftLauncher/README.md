# Whatsforge Minecraft Launcher

Linux x86_64 AppImage launcher for Minecraft Java Edition.

## Microsoft sign-in setup (one-time)

The launcher uses Microsoft's browser sign-in with PKCE. It never asks for or stores your Microsoft password. A Microsoft Entra/Azure app registration is required:

1. The launcher is preconfigured with the Whatsforge Microsoft Application (client) ID; there is no Client ID field to fill in.
2. The Microsoft app registration must allow public-client sign-in and the **Mobile and desktop applications** redirect URI `http://localhost:5000`.

The launcher uses the Microsoft/Xbox/Minecraft authentication flow. A Minecraft profile is used for normal Play; accounts without a profile can use the built-in Minecraft Demo launch mode. Entitlement/profile responses are checked only for Minecraft, not unrelated Microsoft purchases.

## Error log

Launcher errors are recorded locally at `~/.local/share/WhatsForge/errors.txt`. The log stays on your computer and is not automatically uploaded; it can contain diagnostic details from your sign-in or system, so review it before sharing.

## Build

Run `./build-appimage.sh` on Ubuntu 22.04 or use the GitHub Actions workflow. The output is `Whatsforge-Minecraft-Launcher-x86_64.AppImage`.

Minecraft Java Edition downloads, Java runtimes and libraries are fetched when needed. The game itself is not bundled in the AppImage.
