"""Campus Complaint and Maintenance Management System - Tkinter GUI."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import core

NAVY, TEAL, LIGHT, WHITE = "#0f2a44", "#0e7c7b", "#eef3f7", "#ffffff"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Campus Complaint and Maintenance Management System")
        self.geometry("1080x680"); self.minsize(900, 560)
        try:
            self.con = core.init_db()
        except Exception as e:
            messagebox.showerror("PostgreSQL Connection Failed",
                "Could not connect to PostgreSQL.\n\n1. Start PostgreSQL (or: docker compose up -d)\n"
                "2. Copy .env.example to .env and set DB_PASSWORD\n3. Run: python seed.py\n\nError: " + str(e))
            raise SystemExit(1)
        self.user = None
        self.configure(bg=LIGHT)
        self.show_login()

    def clear(self):
        for w in self.winfo_children(): w.destroy()

    def show_login(self):
        self.clear(); self.user = None
        box = tk.Frame(self, bg=WHITE, padx=36, pady=30); box.place(relx=.5, rely=.5, anchor="center")
        tk.Label(box, text="Campus Complaint System", font=("Segoe UI", 20, "bold"), fg=NAVY, bg=WHITE).pack(pady=(0,4))
        tk.Label(box, text="COMSATS University Islamabad, Sahiwal Campus", font=("Segoe UI", 10), fg="#5a6b7a", bg=WHITE).pack(pady=(0,20))
        tk.Label(box, text="Email", bg=WHITE, fg=NAVY, anchor="w").pack(fill="x")
        self.email = ttk.Entry(box, width=38); self.email.pack(pady=(2,10)); self.email.insert(0, "student@campus.edu")
        tk.Label(box, text="Password", bg=WHITE, fg=NAVY, anchor="w").pack(fill="x")
        self.password = ttk.Entry(box, width=38, show="*"); self.password.pack(pady=(2,16)); self.password.insert(0, "student123")
        tk.Button(box, text="Login", bg=TEAL, fg=WHITE, font=("Segoe UI", 11, "bold"), relief="flat", command=self.do_login).pack(fill="x", ipady=6)
        tk.Label(box, text="Demo Student: student@campus.edu / student123\nDemo Administrator: admin@campus.edu / admin123",
                 bg=WHITE, fg="#5a6b7a", font=("Segoe UI", 9), justify="center").pack(pady=(16,0))

    def do_login(self):
        user = core.login(self.con, self.email.get(), self.password.get())
        if not user: messagebox.showerror("Login Failed", "Invalid email or password."); return
        self.user = user; self.show_main()

    def show_main(self):
        self.clear()
        side = tk.Frame(self, bg=NAVY, width=220); side.pack(side="left", fill="y"); side.pack_propagate(False)
        tk.Label(side, text="Campus\nComplaints", bg=NAVY, fg=WHITE, font=("Segoe UI", 17, "bold"), justify="left").pack(anchor="w", padx=20, pady=(24,6))
        tk.Label(side, text=f"{self.user['name']}\n{self.user['role']}", bg=NAVY, fg="#b9c6d3", font=("Segoe UI", 10), justify="left").pack(anchor="w", padx=20, pady=(0,24))
        for label, fn in [("Dashboard", self.page_dashboard), ("Submit Complaint", self.page_submit),
                          ("Track / Manage", self.page_manage), ("Summary / Reports", self.page_reports)]:
            tk.Button(side, text=label, bg=NAVY, fg=WHITE, font=("Segoe UI", 11), relief="flat", anchor="w",
                      activebackground=TEAL, activeforeground=WHITE, command=fn).pack(fill="x", padx=12, ipady=8)
        tk.Button(side, text="Logout", bg=NAVY, fg="#ffb3b3", font=("Segoe UI", 11), relief="flat", anchor="w",
                  command=self.show_login).pack(side="bottom", fill="x", padx=12, pady=16, ipady=8)
        self.body = tk.Frame(self, bg=LIGHT); self.body.pack(side="right", fill="both", expand=True)
        self.page_dashboard()

    def header(self, title, sub=""):
        for w in self.body.winfo_children(): w.destroy()
        top = tk.Frame(self.body, bg=WHITE, padx=24, pady=16); top.pack(fill="x")
        tk.Label(top, text=title, font=("Segoe UI", 17, "bold"), fg=NAVY, bg=WHITE).pack(anchor="w")
        if sub: tk.Label(top, text=sub, font=("Segoe UI", 10), fg="#5a6b7a", bg=WHITE).pack(anchor="w")
        self.content = tk.Frame(self.body, bg=LIGHT, padx=24, pady=18); self.content.pack(fill="both", expand=True)

    def page_dashboard(self):
        self.header("Dashboard", "Complaint overview at a glance")
        s = core.summary(self.con)
        cards = [("Total Complaints", s["total"]), ("Pending", s["by_status"]["Pending"]),
                 ("In Progress", s["by_status"]["In Progress"]), ("Resolved", s["by_status"]["Resolved"])]
        row = tk.Frame(self.content, bg=LIGHT); row.pack(fill="x")
        for i, (label, val) in enumerate(cards):
            c = tk.Frame(row, bg=WHITE, padx=20, pady=16); c.grid(row=0, column=i, padx=6, sticky="ew")
            row.columnconfigure(i, weight=1)
            tk.Label(c, text=str(val), font=("Segoe UI", 26, "bold"), fg=TEAL, bg=WHITE).pack()
            tk.Label(c, text=label, font=("Segoe UI", 10), fg="#5a6b7a", bg=WHITE).pack()
        tk.Label(self.content, text="Recent Complaints", font=("Segoe UI", 13, "bold"), fg=NAVY, bg=LIGHT).pack(anchor="w", pady=(22,8))
        self.make_table(self.content, core.list_complaints(self.con)[:6])

    def make_table(self, parent, rows):
        cols = ("ID", "Title", "Category", "Location", "Priority", "Status")
        style = ttk.Style(); style.configure("Treeview.Heading", background=NAVY, foreground=WHITE, font=("Segoe UI", 10, "bold"))
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=10)
        widths = [45, 240, 110, 180, 80, 110]
        for c, w in zip(cols, widths): tree.heading(c, text=c); tree.column(c, width=w)
        for r in rows:
            tree.insert("", "end", iid=r["id"], values=(r["id"], r["title"], r["category"], r["location"], r["priority"], r["status"]))
        tree.pack(fill="both", expand=True); return tree

    def page_submit(self):
        self.header("Submit Complaint", "Module 1: students report a campus facility problem")
        if self.user["role"] != "Student":
            tk.Label(self.content, text="Only students can submit complaints. Login as a student to use this module.",
                     font=("Segoe UI", 12), fg=NAVY, bg=LIGHT).pack(anchor="w"); return
        form = tk.Frame(self.content, bg=WHITE, padx=24, pady=20); form.pack(fill="x")
        fields = {}
        def field(label, widget):
            tk.Label(form, text=label, bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8,2))
            widget.pack(fill="x"); return widget
        fields["title"] = field("Complaint Title", ttk.Entry(form))
        fields["category"] = field("Category", ttk.Combobox(form, values=core.CATEGORIES, state="readonly")); fields["category"].set("Classroom")
        fields["location"] = field("Location", ttk.Entry(form))
        fields["priority"] = field("Priority", ttk.Combobox(form, values=core.PRIORITIES, state="readonly")); fields["priority"].set("Medium")
        tk.Label(form, text="Description", bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8,2))
        desc = tk.Text(form, height=4); desc.pack(fill="x")
        def submit():
            try:
                cid = core.submit_complaint(self.con, self.user["id"], fields["category"].get(), fields["title"].get(),
                                            fields["location"].get(), desc.get("1.0", "end"), fields["priority"].get())
                messagebox.showinfo("Submitted", f"Complaint #{cid} submitted successfully with status Pending.")
                self.page_manage()
            except ValueError as e: messagebox.showerror("Validation Error", str(e))
        tk.Button(form, text="Submit Complaint", bg=TEAL, fg=WHITE, font=("Segoe UI", 11, "bold"), relief="flat", command=submit).pack(pady=(16,0), ipady=6, fill="x")

    def page_manage(self):
        self.header("Track / Manage Complaints", "Module 2: search, filter and update complaint status")
        bar = tk.Frame(self.content, bg=LIGHT); bar.pack(fill="x", pady=(0,10))
        tk.Label(bar, text="Search", bg=LIGHT, fg=NAVY).pack(side="left")
        search = ttk.Entry(bar, width=26); search.pack(side="left", padx=6)
        status_f = ttk.Combobox(bar, values=["All"] + core.STATUSES, state="readonly", width=14); status_f.set("All"); status_f.pack(side="left", padx=4)
        cat_f = ttk.Combobox(bar, values=["All"] + core.CATEGORIES, state="readonly", width=14); cat_f.set("All"); cat_f.pack(side="left", padx=4)
        holder = tk.Frame(self.content, bg=LIGHT); holder.pack(fill="both", expand=True)
        state = {}
        def refresh():
            for w in holder.winfo_children(): w.destroy()
            sid = self.user["id"] if self.user["role"] == "Student" else None
            rows = core.list_complaints(self.con, sid, status_f.get(), cat_f.get(), search.get())
            state["tree"] = self.make_table(holder, rows)
        tk.Button(bar, text="Search / Filter", bg=TEAL, fg=WHITE, relief="flat", command=refresh).pack(side="left", padx=6, ipady=3)
        refresh()
        if self.user["role"] == "Administrator":
            panel = tk.Frame(self.content, bg=WHITE, padx=16, pady=12); panel.pack(fill="x", pady=(12,0))
            tk.Label(panel, text="Update selected complaint:", bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(side="left")
            new_status = ttk.Combobox(panel, values=core.STATUSES, state="readonly", width=15); new_status.set("In Progress"); new_status.pack(side="left", padx=8)
            remarks = ttk.Entry(panel, width=34); remarks.pack(side="left", padx=4)
            remarks.insert(0, "Admin remarks")
            def update():
                sel = state["tree"].selection()
                if not sel: messagebox.showwarning("Select Complaint", "Please select a complaint first."); return
                core.update_status(self.con, int(sel[0]), self.user["id"], new_status.get(), remarks.get())
                messagebox.showinfo("Updated", "Complaint status updated."); refresh()
            tk.Button(panel, text="Update Status", bg=TEAL, fg=WHITE, relief="flat", command=update).pack(side="left", padx=8, ipady=3)

    def page_reports(self):
        self.header("Summary / Reports", "Module 3: complaint counts and exportable summary")
        text = tk.Text(self.content, font=("Consolas", 11), bg=WHITE, fg=NAVY, padx=16, pady=14)
        text.insert("1.0", core.report_text(self.con)); text.configure(state="disabled"); text.pack(fill="both", expand=True)
        bar = tk.Frame(self.content, bg=LIGHT); bar.pack(fill="x", pady=(12,0))
        def export(kind):
            ext, content = (".txt", core.report_text(self.con)) if kind == "txt" else (".html", core.report_html(self.con))
            path = filedialog.asksaveasfilename(defaultextension=ext, initialfile=f"complaint_summary{ext}")
            if path:
                open(path, "w", encoding="utf-8").write(content); messagebox.showinfo("Exported", f"Report saved to {path}")
        tk.Button(bar, text="Export Text Report", bg=TEAL, fg=WHITE, relief="flat", command=lambda: export("txt")).pack(side="left", ipady=5, padx=(0,8))
        tk.Button(bar, text="Export HTML Report", bg=NAVY, fg=WHITE, relief="flat", command=lambda: export("html")).pack(side="left", ipady=5)

if __name__ == "__main__":
    App().mainloop()
