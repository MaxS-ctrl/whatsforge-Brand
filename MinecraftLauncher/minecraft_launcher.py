#!/usr/bin/env python3
"""Whatsforge Minecraft Launcher — community launcher using minecraft-launcher-lib."""
import os
import threading
import uuid
import webbrowser
import logging
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse
import tkinter as tk
from tkinter import messagebox, ttk

import minecraft_launcher_lib
from minecraft_launcher_lib import microsoft_account

APP_NAME = "Whatsforge Minecraft Launcher"
DEFAULT_CLIENT_ID = "675cda7f-4cb8-4198-a3e7-ffc6950c5936"
LOG_DIR = Path.home() / ".local" / "share" / "WhatsForge"
LOG_DIR.mkdir(parents=True, exist_ok=True)
ERROR_LOG = LOG_DIR / "errors.txt"
logging.basicConfig(filename=str(ERROR_LOG), level=logging.ERROR,
                    format="%(asctime)s | %(levelname)s | %(message)s")
REDIRECT_URI = "http://localhost:5000"
GAME_DIR = Path.home() / ".minecraft-whatsforge"


class OAuthHandler(BaseHTTPRequestHandler):
    callback_url = None
    received = threading.Event()

    def do_GET(self):
        OAuthHandler.callback_url = f"http://localhost:5000{self.path}"
        OAuthHandler.received.set()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<h2>Microsoft sign-in received.</h2><p>You can close this tab and return to Whatsforge.</p>")

    def log_message(self, *_args):
        pass


class Launcher(tk.Tk):
    def report_callback_exception(self, exc, val, tb):
        logging.error("Tkinter callback error", exc_info=(exc, val, tb))

    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("760x560")
        self.minsize(680, 500)
        self.configure(bg="#090d16")
        self.account = None
        self.client_id = os.environ.get("MICROSOFT_CLIENT_ID", DEFAULT_CLIENT_ID)
        self._build()

    def _build(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TProgressbar", troughcolor="#202a3a", background="#8b7cff")
        outer = tk.Frame(self, bg="#090d16", padx=34, pady=26)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="WHATSFORGE  /  MINECRAFT", fg="#a99fff", bg="#090d16",
                 font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        tk.Label(outer, text="Minecraft, your way.", fg="#f4f6fb", bg="#090d16",
                 font=("TkDefaultFont", 27, "bold")).pack(anchor="w", pady=(10, 2))
        tk.Label(outer, text="A simple Linux launcher for Minecraft Java Edition.",
                 fg="#9ba8bb", bg="#090d16", font=("TkDefaultFont", 11)).pack(anchor="w", pady=(0, 22))

        panel = tk.Frame(outer, bg="#121b2a", padx=20, pady=18)
        panel.pack(fill="x")
        tk.Label(panel, text="MICROSOFT ACCOUNT NAME", fg="#a99fff", bg="#121b2a",
                 font=("TkDefaultFont", 9, "bold")).pack(anchor="w")
        self.name_var = tk.StringVar()
        tk.Entry(panel, textvariable=self.name_var, bg="#0b1220", fg="#f4f6fb",
                 insertbackground="white", relief="flat", font=("TkDefaultFont", 12)).pack(fill="x", ipady=9, pady=(8, 14))
        tk.Label(panel, text="Microsoft app Client ID (required for sign-in)", fg="#9ba8bb",
                 bg="#121b2a", font=("TkDefaultFont", 9)).pack(anchor="w")
        self.client_var = tk.StringVar(value=self.client_id)
        tk.Entry(panel, textvariable=self.client_var, bg="#0b1220", fg="#f4f6fb",
                 insertbackground="white", relief="flat", font=("TkDefaultFont", 10)).pack(fill="x", ipady=8, pady=(7, 8))
        tk.Label(panel, text="Sign-in opens Microsoft in your browser. Whatsforge never asks for your password.",
                 fg="#9ba8bb", bg="#121b2a", wraplength=620, justify="left",
                 font=("TkDefaultFont", 9)).pack(anchor="w")
        row = tk.Frame(panel, bg="#121b2a")
        row.pack(fill="x", pady=(14, 0))
        self.signin_btn = tk.Button(row, text="Sign in with Microsoft", command=self.sign_in,
                                    bg="#8b7cff", fg="#080b12", activebackground="#aaa0ff",
                                    relief="flat", padx=16, pady=10, font=("TkDefaultFont", 10, "bold"))
        self.signin_btn.pack(side="left")
        self.account_label = tk.Label(row, text="Not signed in", fg="#9ba8bb", bg="#121b2a")
        self.account_label.pack(side="left", padx=14)

        self.status = tk.StringVar(value="Ready. Sign in to check your Minecraft access.")
        tk.Label(outer, textvariable=self.status, fg="#c7c2f2", bg="#090d16",
                 font=("TkDefaultFont", 10), wraplength=680, justify="left").pack(anchor="w", pady=(22, 8))
        self.progress = ttk.Progressbar(outer, mode="indeterminate")
        self.progress.pack(fill="x", pady=(0, 18))
        actions = tk.Frame(outer, bg="#090d16")
        actions.pack(fill="x")
        self.play_btn = tk.Button(actions, text="PLAY MINECRAFT", command=self.play_owned,
                                  bg="#262f45", fg="#f4f6fb", activebackground="#35415d",
                                  relief="flat", padx=18, pady=13, font=("TkDefaultFont", 10, "bold"),
                                  state="disabled")
        self.play_btn.pack(side="left")
        self.demo_btn = tk.Button(actions, text="PLAY OFFICIAL DEMO", command=self.play_demo,
                                  bg="#171f30", fg="#d9d4ff", activebackground="#28334a",
                                  relief="flat", padx=18, pady=13, font=("TkDefaultFont", 10, "bold"))
        self.demo_btn.pack(side="left", padx=10)
        tk.Label(outer, text="Demo Mode uses Minecraft's built-in demo launch option. Java Edition files are downloaded from Mojang.",
                 fg="#758196", bg="#090d16", wraplength=680, justify="left",
                 font=("TkDefaultFont", 9)).pack(anchor="w", pady=(18, 0))

    def set_busy(self, message):
        self.status.set(message)
        self.progress.start(10)
        self.signin_btn.configure(state="disabled")
        self.play_btn.configure(state="disabled")
        self.demo_btn.configure(state="disabled")

    def clear_busy(self, message):
        self.progress.stop()
        self.status.set(message)
        self.signin_btn.configure(state="normal")
        self.demo_btn.configure(state="normal")
        self.play_btn.configure(state="normal" if self.account else "disabled")

    def run_thread(self, target):
        threading.Thread(target=target, daemon=True).start()

    def sign_in(self):
        name = self.name_var.get().strip()
        client_id = self.client_var.get().strip()
        if not name:
            messagebox.showinfo(APP_NAME, "Enter your Microsoft account name first.")
            return
        if not client_id:
            messagebox.showinfo(APP_NAME, "Add your Microsoft app Client ID first. See the setup guide on the download page.")
            return
        self.set_busy("Opening Microsoft sign-in in your browser…")

        def work():
            server = None
            stage = "starting Microsoft sign-in"
            try:
                login_url, state, verifier = microsoft_account.get_secure_login_data(client_id, REDIRECT_URI)
                OAuthHandler.callback_url = None
                OAuthHandler.received.clear()

                # Start the callback listener before opening the browser.
                server = HTTPServer(("127.0.0.1", 5000), OAuthHandler)
                listener = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
                listener.start()

                self.after(0, lambda: self.status.set("Complete Microsoft sign-in in your browser…"))
                webbrowser.open(login_url)

                stage = "waiting for Microsoft's browser redirect"
                if not OAuthHandler.received.wait(180):
                    raise TimeoutError(
                        "Timed out waiting for Microsoft's redirect to http://localhost:5000. "
                        "Check the registered redirect URI and that port 5000 is available."
                    )

                callback_url = OAuthHandler.callback_url
                if not callback_url:
                    raise RuntimeError("Microsoft redirected back, but no callback URL was received.")

                stage = "validating Microsoft's authorization response"
                auth_code = microsoft_account.parse_auth_code_url(callback_url, state)

                stage = "exchanging the authorization code for a Microsoft access token"
                auth = microsoft_account.get_authorization_token(client_id, None, REDIRECT_URI, auth_code, verifier)
                if not isinstance(auth, dict) or not auth.get("access_token"):
                    fields = ", ".join(sorted(auth.keys())) if isinstance(auth, dict) else type(auth).__name__
                    raise RuntimeError(f"Microsoft token response did not contain access_token. Returned fields: {fields}")

                stage = "authenticating with Xbox Live"
                xbl = microsoft_account.authenticate_with_xbl(auth["access_token"])
                if not xbl.get("Token") or not xbl.get("DisplayClaims", {}).get("xui"):
                    raise RuntimeError("Xbox Live did not return the expected token/claims. Check that this Microsoft account has an Xbox profile.")

                stage = "authenticating with Xbox security services"
                xsts = microsoft_account.authenticate_with_xsts(xbl["Token"])
                if not xsts.get("Token"):
                    raise RuntimeError("Xbox security services did not return a token.")

                userhash = xbl["DisplayClaims"]["xui"][0].get("uhs")
                if not userhash:
                    raise RuntimeError("Xbox Live did not return the account user hash.")

                stage = "authenticating with Minecraft services"
                mc = microsoft_account.authenticate_with_minecraft(userhash, xsts["Token"])
                token = mc.get("access_token") if isinstance(mc, dict) else None
                if not token:
                    if isinstance(mc, dict):
                        detail = mc.get("errorMessage") or mc.get("Message") or mc.get("error") or "No error message supplied"
                        endpoint = mc.get("path")
                        fields = ", ".join(sorted(mc.keys()))
                        suffix = f" Endpoint: {endpoint}." if endpoint else ""
                        raise RuntimeError(
                            f"Minecraft authentication was rejected: {detail}.{suffix} "
                            f"Returned fields: {fields}"
                        )
                    raise RuntimeError(
                        f"Minecraft authentication returned no access_token. "
                        f"Response type: {type(mc).__name__}"
                    )

                stage = "checking for a Minecraft Java profile"
                try:
                    profile = microsoft_account.get_profile(token)
                    account = {"name": profile["name"], "uuid": profile["id"], "token": token, "owned": True}
                    label = "Signed in as " + profile["name"] + " · Minecraft profile found"
                except Exception:
                    account = {"name": name, "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, name.lower())).replace("-", ""),
                               "token": token, "owned": False}
                    label = "Signed in · no Minecraft profile found (Demo Mode available)"

                self.account = account
                self.after(0, lambda: self.account_label.configure(text=label))
                self.after(0, lambda: self.clear_busy("Microsoft sign-in complete. Choose Play or Official Demo."))
            except Exception as exc:
                error_text = f"Sign-in failed while {stage}: {str(exc) or repr(exc)}"
                logging.exception("Sign-in failed during stage: %s", stage)
                self.after(0, lambda msg=error_text: self.clear_busy("Sign-in failed. See the error details."))
                self.after(0, lambda msg=error_text: messagebox.showerror(APP_NAME, msg))
            finally:
                if server is not None:
                    try:
                        server.shutdown()
                        server.server_close()
                    except Exception:
                        pass
        self.run_thread(work)

    def play_owned(self):
        if not self.account or not self.account.get("owned"):
            messagebox.showinfo(APP_NAME, "Sign in with a Microsoft account that owns Minecraft Java Edition, or use Official Demo.")
            return
        self._install_and_launch(demo=False)

    def play_demo(self):
        if not self.account:
            messagebox.showinfo(APP_NAME, "Sign in with Microsoft first. Demo Mode does not require owning Minecraft.")
            return
        self._install_and_launch(demo=True)

    def _install_and_launch(self, demo):
        self.set_busy("Preparing Minecraft… first launch may take a while.")
        def work():
            try:
                GAME_DIR.mkdir(parents=True, exist_ok=True)
                latest = minecraft_launcher_lib.utils.get_latest_version()["release"]
                minecraft_launcher_lib.install.install_minecraft_version(latest, str(GAME_DIR))
                opts = {
                    "username": self.account["name"],
                    "uuid": self.account["uuid"],
                    "token": self.account["token"],
                    "launcherName": "Whatsforge",
                    "launcherVersion": "0.1.0",
                    "demo": bool(demo),
                }
                command = minecraft_launcher_lib.command.get_minecraft_command(latest, str(GAME_DIR), opts)
                import subprocess
                subprocess.Popen(command, cwd=str(GAME_DIR))
                msg = "Minecraft Demo launched." if demo else "Minecraft launched."
                self.after(0, lambda: self.clear_busy(msg))
            except Exception as exc:
                logging.exception("Minecraft launch/install failed")
                self.after(0, lambda: self.clear_busy("Minecraft could not be started."))
                self.after(0, lambda: messagebox.showerror(APP_NAME, str(exc)))
        self.run_thread(work)


def _log_uncaught_exception(exc_type, exc_value, exc_tb):
    logging.error("Uncaught application error", exc_info=(exc_type, exc_value, exc_tb))


sys.excepthook = _log_uncaught_exception
if hasattr(threading, "excepthook"):
    threading.excepthook = lambda args: logging.error(
        "Uncaught background-thread error",
        exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
    )


if __name__ == "__main__":
    try:
        Launcher().mainloop()
    except Exception:
        logging.exception("Fatal launcher error")
        raise
