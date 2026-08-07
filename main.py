"""
Cybersecurity Toolkit — GUI shell.

Requires customtkinter for the interface:
    pip install customtkinter --break-system-packages

All scanning / lookup logic still lives in modules/ and is untouched —
this file only changes how results are presented.
"""

import threading
from tkinter import messagebox

import customtkinter as ctk

from modules.port_scanner import scan_ports
from modules.whois_lookup import get_whois_info
from modules.dns_lookup import get_dns_info
from modules.password_checker import check_password_strength
from modules.hash_generator import generate_hashes
from modules.website_info import get_website_info
from modules.security_headers import check_security_headers
from modules.report_generator import save_report

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ---------------------------------------------------------------------------
# Design tokens — an instrument-panel palette: graphite surfaces, a single
# phosphor-amber accent used for both interaction and "caution" states, and
# monospace for every raw readout since that data is technical, not prose.
# ---------------------------------------------------------------------------
BG = "#16181d"
SURFACE = "#1d2027"
SURFACE_ALT = "#22262e"
LINE = "#2c313b"
INK = "#eae7e0"
INK_DIM = "#8d9099"
ACCENT = "#e2a640"
ACCENT_HOVER = "#c48a30"
ACCENT_SOFT = "#332a1a"
OK = "#6fcf8f"
ALERT = "#e2685f"

UI_FONT = "Segoe UI"
DATA_FONT = "Consolas"

SAMPLE_REPORT = (
    "Cybersecurity Toolkit\n"
    "Sample Report\n\n"
    "Port Scanner : Working\n"
    "WHOIS Lookup : Working\n"
    "DNS Lookup : Working\n"
    "Password Checker : Working\n"
    "Hash Generator : Working\n"
    "Website Information : Working\n"
    "Security Header Checker : Working\n"
)

TOOLS = [
    {
        "key": "port_scanner", "icon": "◈", "title": "Port Scanner",
        "desc": "Probe a host and list which TCP ports answer.",
        "input": "Host or IP address", "placeholder": "192.168.1.1", "action": "Scan",
        "empty_msg": "Enter a host or IP address to scan.",
        "idle_msg": "No scan yet. Enter a host and press Scan.",
    },
    {
        "key": "whois", "icon": "◎", "title": "WHOIS Lookup",
        "desc": "Pull registration records for a domain.",
        "input": "Domain name", "placeholder": "example.com", "action": "Look Up",
        "empty_msg": "Enter a domain to look up.",
        "idle_msg": "No lookup yet. Enter a domain and press Look Up.",
    },
    {
        "key": "dns", "icon": "◇", "title": "DNS Lookup",
        "desc": "Resolve a domain's DNS records.",
        "input": "Domain name", "placeholder": "example.com", "action": "Resolve",
        "empty_msg": "Enter a domain to resolve.",
        "idle_msg": "No records yet. Enter a domain and press Resolve.",
    },
    {
        "key": "password", "icon": "◑", "title": "Password Strength",
        "desc": "Test how well a password would hold up.",
        "input": "Password", "placeholder": "Enter a password to test", "action": "Check Strength",
        "secret": True,
        "empty_msg": "Enter a password to test its strength.",
        "idle_msg": "No password tested yet.",
    },
    {
        "key": "hash", "icon": "▤", "title": "Hash Generator",
        "desc": "Generate MD5 and SHA-256 hashes for text.",
        "input": "Text", "placeholder": "Type text to hash", "action": "Generate Hashes",
        "empty_msg": "Enter text to generate its hash.",
        "idle_msg": "No text hashed yet.",
    },
    {
        "key": "website", "icon": "◐", "title": "Website Info",
        "desc": "Gather general information about a site.",
        "input": "Website URL", "placeholder": "https://example.com", "action": "Look Up",
        "empty_msg": "Enter a website URL to look up.",
        "idle_msg": "No lookup yet. Enter a URL and press Look Up.",
    },
    {
        "key": "headers", "icon": "▧", "title": "Security Headers",
        "desc": "Audit a site's HTTP security headers.",
        "input": "Website URL", "placeholder": "https://example.com", "action": "Check Headers",
        "empty_msg": "Enter a website URL to check.",
        "idle_msg": "No check yet. Enter a URL and press Check Headers.",
    },
    {
        "key": "report", "icon": "▥", "title": "Report",
        "desc": "Save a summary report of your findings.",
        "input": None, "placeholder": "", "action": "Save Report",
        "idle_msg": "No report saved yet.",
    },
]


class CyberToolkitApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cybersecurity Toolkit")
        self.geometry("1100x700")
        self.minsize(960, 620)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_fonts()

        self.nav_buttons = {}
        self.pages = {}

        self._build_sidebar()
        self._build_main_area()
        self.show_page("home")

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def _build_fonts(self):
        self.f_logo = ctk.CTkFont(family=UI_FONT, size=22, weight="bold")
        self.f_icon = ctk.CTkFont(family=UI_FONT, size=19)
        self.f_h1 = ctk.CTkFont(family=UI_FONT, size=22, weight="bold")
        self.f_h3 = ctk.CTkFont(family=UI_FONT, size=14, weight="bold")
        self.f_body = ctk.CTkFont(family=UI_FONT, size=12)
        self.f_label = ctk.CTkFont(family=UI_FONT, size=11, weight="bold")
        self.f_caption = ctk.CTkFont(family=UI_FONT, size=11)
        self.f_nav = ctk.CTkFont(family=UI_FONT, size=13)
        self.f_button = ctk.CTkFont(family=UI_FONT, size=13, weight="bold")
        self.f_button_sm = ctk.CTkFont(family=UI_FONT, size=12, weight="bold")
        self.f_mono = ctk.CTkFont(family=DATA_FONT, size=12)
        self.f_led = ctk.CTkFont(family=UI_FONT, size=13)

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=248, fg_color=SURFACE, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nswe")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(28, 6))
        ctk.CTkLabel(brand, text="◆", font=self.f_logo, text_color=ACCENT).pack(side="left")
        text_box = ctk.CTkFrame(brand, fg_color="transparent")
        text_box.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(text_box, text="CYBER TOOLKIT", font=self.f_h3, text_color=INK).pack(anchor="w")
        ctk.CTkLabel(text_box, text="Security Instruments", font=self.f_caption, text_color=INK_DIM).pack(anchor="w")

        ctk.CTkFrame(sidebar, height=1, fg_color=LINE).pack(fill="x", padx=22, pady=(18, 8))

        nav = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav.pack(fill="both", expand=True, padx=12)

        self._add_nav_button(nav, "home", "▣", "Overview")
        for tool in TOOLS:
            self._add_nav_button(nav, tool["key"], tool["icon"], tool["title"])

        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.pack(fill="x", padx=22, pady=16)
        ctk.CTkFrame(footer, height=1, fg_color=LINE).pack(fill="x", pady=(0, 10))
        status = ctk.CTkFrame(footer, fg_color="transparent")
        status.pack(fill="x")
        ctk.CTkLabel(status, text="●", font=self.f_caption, text_color=OK).pack(side="left")
        ctk.CTkLabel(status, text=" Ready", font=self.f_caption, text_color=INK_DIM).pack(side="left", padx=(4, 0))

    def _add_nav_button(self, parent, key, icon, label):
        btn = ctk.CTkButton(
            parent, text=f"  {icon}   {label}", anchor="w", font=self.f_nav,
            fg_color="transparent", hover_color=SURFACE_ALT, text_color=INK_DIM,
            corner_radius=8, height=38, command=lambda: self.show_page(key),
        )
        btn.pack(fill="x", pady=2)
        self.nav_buttons[key] = btn

    def _build_main_area(self):
        container = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        container.grid(row=0, column=1, sticky="nswe")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.pages["home"] = self._build_home_page(container)
        for tool in TOOLS:
            self.pages[tool["key"]] = self._build_tool_page(container, tool)

        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nswe")

    def show_page(self, key):
        for k, btn in self.nav_buttons.items():
            active = k == key
            btn.configure(
                fg_color=ACCENT_SOFT if active else "transparent",
                text_color=ACCENT if active else INK_DIM,
            )
        self.pages[key].tkraise()

    # ------------------------------------------------------------------
    # Overview page
    # ------------------------------------------------------------------
    def _build_home_page(self, parent):
        page = ctk.CTkFrame(parent, fg_color=BG, corner_radius=0)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(34, 6))
        ctk.CTkLabel(header, text="Overview", font=self.f_h1, text_color=INK).pack(anchor="w")
        ctk.CTkLabel(header, text="Select an instrument to begin.", font=self.f_body, text_color=INK_DIM).pack(anchor="w", pady=(4, 0))

        grid_wrap = ctk.CTkScrollableFrame(page, fg_color="transparent")
        grid_wrap.pack(fill="both", expand=True, padx=32, pady=(14, 24))
        for col in range(2):
            grid_wrap.grid_columnconfigure(col, weight=1, uniform="col")

        for idx, tool in enumerate(TOOLS):
            row, col = divmod(idx, 2)
            card = self._build_tool_card(grid_wrap, tool)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        return page

    def _build_tool_card(self, parent, tool):
        card = ctk.CTkFrame(parent, fg_color=SURFACE, corner_radius=14, border_width=1, border_color=LINE)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=16)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=tool["icon"], font=self.f_icon, text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(top, text=tool["title"], font=self.f_h3, text_color=INK).pack(side="left", padx=(10, 0))

        ctk.CTkLabel(
            inner, text=tool["desc"], font=self.f_body, text_color=INK_DIM,
            justify="left", wraplength=280,
        ).pack(anchor="w", pady=(8, 14))

        ctk.CTkButton(
            inner, text=f"{tool['action']} →", font=self.f_button_sm, fg_color="transparent",
            hover_color=ACCENT_SOFT, text_color=ACCENT, corner_radius=8, height=30,
            border_width=1, border_color=LINE,
            command=lambda k=tool["key"]: self.show_page(k),
        ).pack(anchor="w")

        return card

    # ------------------------------------------------------------------
    # Tool pages
    # ------------------------------------------------------------------
    def _page_shell(self, parent, tool):
        page = ctk.CTkFrame(parent, fg_color=BG, corner_radius=0)

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(34, 8))
        title_row = ctk.CTkFrame(header, fg_color="transparent")
        title_row.pack(anchor="w")
        ctk.CTkLabel(title_row, text=tool["icon"], font=self.f_icon, text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(title_row, text=tool["title"], font=self.f_h1, text_color=INK).pack(side="left", padx=(10, 0))
        ctk.CTkLabel(header, text=tool["desc"], font=self.f_body, text_color=INK_DIM).pack(anchor="w", pady=(4, 0))

        body = ctk.CTkFrame(page, fg_color=SURFACE, corner_radius=14, border_width=1, border_color=LINE)
        body.pack(fill="both", expand=True, padx=40, pady=(6, 30))

        inner = ctk.CTkFrame(body, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=26, pady=24)

        entry = None
        if tool["input"]:
            ctk.CTkLabel(inner, text=tool["input"].upper(), font=self.f_label, text_color=INK_DIM).pack(anchor="w")
            entry_kwargs = dict(
                placeholder_text=tool["placeholder"], font=self.f_mono,
                height=40, corner_radius=8, fg_color=SURFACE_ALT, border_color=LINE,
                text_color=INK,
            )
            if tool.get("secret"):
                entry_kwargs["show"] = "*"
            entry = ctk.CTkEntry(inner, **entry_kwargs)
            entry.pack(fill="x", pady=(8, 16))

        return page, inner, entry

    def _add_action_button(self, parent, label, command):
        btn = ctk.CTkButton(
            parent, text=label, font=self.f_button, height=40, corner_radius=8,
            fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#20160a",
            command=command,
        )
        btn.pack(anchor="w", pady=(0, 18))
        return btn

    def _build_readout(self, parent):
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(header, text="READOUT", font=self.f_label, text_color=INK_DIM).pack(side="left")
        led = ctk.CTkLabel(header, text="●", font=self.f_led, text_color=INK_DIM, fg_color="transparent")
        led.pack(side="right")

        box = ctk.CTkTextbox(
            parent, font=self.f_mono, fg_color=SURFACE_ALT, text_color=INK,
            corner_radius=8, border_width=1, border_color=LINE, wrap="word",
        )
        box.pack(fill="both", expand=True)
        box.configure(state="disabled")
        return led, box

    def _build_tool_page(self, parent, tool):
        page, inner, entry = self._page_shell(parent, tool)

        def run():
            self._run_tool(tool, entry, led, output, run_btn)

        run_btn = self._add_action_button(inner, tool["action"], run)
        if entry is not None:
            entry.bind("<Return>", lambda e: run())

        led, output = self._build_readout(inner)
        self._set_idle(led, output, tool)

        return page

    # ------------------------------------------------------------------
    # Readout state helpers
    # ------------------------------------------------------------------
    def _set_idle(self, led, output, tool):
        self._set_led(led, INK_DIM)
        self._set_output(output, tool.get("idle_msg", "No data yet."), dim=True)

    def _set_output(self, box, text, dim=False):
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("end", text)
        box.configure(text_color=INK_DIM if dim else INK, state="disabled")

    def _set_led(self, led, color):
        led.configure(text_color=color)

    # ------------------------------------------------------------------
    # Running a tool (off the main thread, so the window never freezes)
    # ------------------------------------------------------------------
    def _run_tool(self, tool, entry, led, output, button):
        key = tool["key"]
        value = entry.get().strip() if entry is not None else None

        if entry is not None and not value:
            self._set_led(led, INK_DIM)
            self._set_output(output, tool.get("empty_msg", "Enter a value above."), dim=True)
            return

        self._set_led(led, ACCENT)
        self._set_output(output, "Working…", dim=True)
        button.configure(state="disabled")

        def call():
            if key == "port_scanner":
                return scan_ports(value)
            if key == "whois":
                return get_whois_info(value)
            if key == "dns":
                return get_dns_info(value)
            if key == "password":
                return check_password_strength(value)
            if key == "hash":
                return generate_hashes(value)
            if key == "website":
                return get_website_info(value)
            if key == "headers":
                return check_security_headers(value)
            if key == "report":
                return save_report("Toolkit Report", SAMPLE_REPORT)
            raise ValueError(f"Unknown tool: {key}")

        def worker():
            try:
                result = call()
                error = None
            except Exception as exc:
                result, error = None, exc
            self.after(0, lambda: self._finish_tool(tool, result, error, led, output, button))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_tool(self, tool, result, error, led, output, button):
        button.configure(state="normal")
        key = tool["key"]

        if error is not None:
            self._set_led(led, ALERT)
            self._set_output(output, f"Error: {error}")
            return

        if key == "port_scanner":
            if result:
                lines = [f"{len(result)} open port(s) found:", ""]
                lines += [f"  {p}  OPEN" for p in result]
                self._set_output(output, "\n".join(lines))
                self._set_led(led, OK)
            else:
                self._set_output(output, "No open ports found.")
                self._set_led(led, ALERT)
            return

        if key == "hash":
            md5_hash, sha256_hash = result
            self._set_output(output, f"MD5\n{md5_hash}\n\nSHA-256\n{sha256_hash}")
            self._set_led(led, OK)
            return

        if key == "password":
            text = str(result)
            low = text.lower()
            if "strong" in low or "excellent" in low:
                self._set_led(led, OK)
            elif "weak" in low or "poor" in low:
                self._set_led(led, ALERT)
            else:
                self._set_led(led, ACCENT)
            self._set_output(output, text)
            return

        if key == "report":
            self._set_output(output, f"Saved to:\n{result}")
            self._set_led(led, OK)
            messagebox.showinfo("Report Saved", f"Report saved successfully.\n\n{result}")
            return

        if result:
            self._set_output(output, str(result))
            self._set_led(led, OK)
        else:
            self._set_output(output, "No results found.")
            self._set_led(led, ALERT)


if __name__ == "__main__":
    app = CyberToolkitApp()
    app.mainloop()
