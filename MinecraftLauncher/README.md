# Whatsforge Minecraft Launcher

Linux x86_64 AppImage launcher for Minecraft Java Edition.

## Microsoft sign-in setup (one-time)

The launcher uses Microsoft's browser sign-in with PKCE. It never asks for or stores your Microsoft password. A Microsoft Entra/Azure app registration is required:

1. Create an app registration in Microsoft Entra.
2. Add a **Mobile and desktop applications** redirect URI: `http://localhost:5000`.
3. Enable public client flows if your app registration requires it.
4. Copy its Application (client) ID into the launcher.

The launcher uses the Microsoft/Xbox/Minecraft authentication flow. A Minecraft profile is used for normal Play; accounts without a profile can use the built-in Minecraft Demo launch mode. Entitlement/profile responses are checked only for Minecraft, not unrelated Microsoft purchases.

## Build

Run `./build-appimage.sh` on Ubuntu 22.04 or use the GitHub Actions workflow. The output is `Whatsforge-Minecraft-Launcher-x86_64.AppImage`.

Minecraft Java Edition downloads, Java runtimes and libraries are fetched when needed. The game itself is not bundled in the AppImage.
