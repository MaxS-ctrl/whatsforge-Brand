# Whatsforge Studios website

Static website for Whatsforge Studios, hosted with GitHub Pages.

## Pages
- Home: `/`
- Product: `/Shop/Free/Launchers/Rblx+Launcher/`
- Minecraft Launcher: `/Shop/Free/Launchers/Minecraft-Launcher/`

## Minecraft Launcher AppImage
The source and AppImage build workflow are in `MinecraftLauncher/`. GitHub Actions publishes the Linux x86_64 AppImage as the `minecraft-launcher-v0.1.0` release asset. Microsoft browser sign-in requires a Microsoft Entra app Client ID; see `MinecraftLauncher/README.md`.

## Enable GitHub Pages
Open **Settings → Pages** and set the build source to **GitHub Actions**. The included workflow at `.github/workflows/pages.yml` will deploy the site on pushes to `main`. After the first successful workflow run, GitHub will show the published URL under Settings → Pages.

The `CNAME` file is configured for `whatsforge.com`. To use that domain, you must own it, configure the DNS records GitHub specifies at your domain registrar, and add/confirm the custom domain in Settings → Pages.

## Add the launcher download
The product page expects the actual Linux AppImage at:

`downloads/Whatsforge-RBLX-0.3-x86_64.AppImage`

That binary has not been included because it was not available when this site was published. Add the real built AppImage at that exact path. Do not rename the website ZIP or another file to `.AppImage`.