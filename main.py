"""Fantasy Cricket desktop application (Tkinter + SQLite)."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import database
from scoring import calculate_player_score, calculate_team_score

TOTAL_BUDGET = 1000
MAX_PLAYERS = 11
CATEGORY_LIMITS = {"BAT": 4, "BOWL": 3, "AR": 3, "WK": 1}
CATEGORY_LABELS = {
    "BAT": "Batsmen (BAT)",
    "BOWL": "Bowlers (BOWL)",
    "AR": "All-rounders (AR)",
    "WK": "Wicket-keepers (WK)",
}

class FantasyCricketApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fantasy Cricket - Team Builder")
        self.root.geometry("900x610")
        self.root.minsize(800, 560)
        self.team_name = None
        self.selected_players = []
        self.available_points = TOTAL_BUDGET
        self.category = tk.StringVar(value="BAT")
        self.status = tk.StringVar(value="Create a new team to start selecting players.")
        self.build_menu()
        self.build_ui()
        self.refresh_player_list()
        self.update_summary()
        self.set_selection_enabled(False)

    def build_menu(self):
        menu_bar = tk.Menu(self.root)
        manage = tk.Menu(menu_bar, tearoff=0)
        manage.add_command(label="New Team", command=self.new_team)
        manage.add_command(label="Open Team", command=self.open_team)
        manage.add_command(label="Save Team", command=self.save_current_team)
        manage.add_separator()
        manage.add_command(label="Evaluate Score", command=self.evaluate_score)
        manage.add_separator()
        manage.add_command(label="Exit", command=self.root.destroy)
        menu_bar.add_cascade(label="Manage Teams", menu=manage)
        self.root.config(menu=menu_bar)

    def build_ui(self):
        heading = ttk.Label(self.root, text="FANTASY CRICKET", font=("Segoe UI", 20, "bold"))
        heading.pack(pady=(14, 2))
        ttk.Label(self.root, text="Create your best playing XI within 1000 points",
                  font=("Segoe UI", 10)).pack(pady=(0, 12))

        summary = ttk.LabelFrame(self.root, text="Your Selections", padding=10)
        summary.pack(fill="x", padx=18, pady=5)
        self.category_counts = {}
        for code in ("BAT", "BOWL", "AR", "WK"):
            label = ttk.Label(summary, text=f"{code}: 0", font=("Segoe UI", 10, "bold"))
            label.pack(side="left", expand=True)
            self.category_counts[code] = label

        points_frame = ttk.Frame(self.root)
        points_frame.pack(fill="x", padx=25, pady=9)
        self.available_label = ttk.Label(points_frame, text="Points Available: 1000",
                                         font=("Segoe UI", 11, "bold"))
        self.available_label.pack(side="left")
        self.used_label = ttk.Label(points_frame, text="Points Used: 0",
                                    font=("Segoe UI", 11, "bold"))
        self.used_label.pack(side="right")

        content = ttk.Frame(self.root, padding=(18, 5))
        content.pack(fill="both", expand=True)
        left = ttk.LabelFrame(content, text="Available Players", padding=10)
        left.pack(side="left", fill="both", expand=True)
        right = ttk.LabelFrame(content, text="Selected Team", padding=10)
        right.pack(side="right", fill="both", expand=True)

        radio_frame = ttk.Frame(left)
        radio_frame.pack(fill="x", pady=(0, 8))
        for code in ("BAT", "BOWL", "AR", "WK"):
            ttk.Radiobutton(radio_frame, text=code, variable=self.category,
                            value=code, command=self.refresh_player_list).pack(side="left", padx=5)

        self.available_list = tk.Listbox(left, selectmode=tk.SINGLE, height=16,
                                         font=("Segoe UI", 10), activestyle="dotbox")
        self.available_list.pack(fill="both", expand=True)
        self.available_list.bind("<Double-Button-1>", lambda event: self.add_player())

        middle = ttk.Frame(content)
        middle.pack(side="left", fill="y", padx=12)
        ttk.Button(middle, text="Add  →", command=self.add_player).pack(pady=(95, 10))
        ttk.Button(middle, text="←  Remove", command=self.remove_player).pack()

        self.team_list = tk.Listbox(right, selectmode=tk.SINGLE, height=16,
                                    font=("Segoe UI", 10), activestyle="dotbox")
        self.team_list.pack(fill="both", expand=True)
        self.team_list.bind("<Double-Button-1>", lambda event: self.remove_player())

        bottom = ttk.Frame(self.root, padding=(18, 8))
        bottom.pack(fill="x")
        ttk.Label(bottom, textvariable=self.status, foreground="#245b85").pack(side="left")
        ttk.Button(bottom, text="Save Team", command=self.save_current_team).pack(side="right", padx=4)
        ttk.Button(bottom, text="Evaluate Score", command=self.evaluate_score).pack(side="right", padx=4)

    def set_selection_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        self.available_list.configure(state=state)
        self.team_list.configure(state=state)

    def new_team(self):
        name = simpledialog.askstring("New Team", "Enter your fantasy team name:",
                                      parent=self.root)
        if name is None:
            return
        name = name.strip()
        if not name:
            messagebox.showerror("Invalid name", "Team name cannot be empty.")
            return
        self.team_name = name
        self.selected_players = []
        self.available_points = TOTAL_BUDGET
        self.set_selection_enabled(True)
        self.refresh_player_list()
        self.refresh_team_list()
        self.update_summary()
        self.status.set(f"Team '{name}' created. Select players from the left list.")

    def open_team(self):
        teams = database.get_all_teams()
        if not teams:
            messagebox.showinfo("Open Team", "No saved teams found. Create and save a team first.")
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Open Existing Team")
        dialog.transient(self.root)
        dialog.grab_set()
        ttk.Label(dialog, text="Choose a saved team:").pack(padx=15, pady=10)
        choices = tk.Listbox(dialog, width=35, height=8)
        choices.pack(padx=15, pady=5)
        for team in teams:
            choices.insert(tk.END, team["name"])
        def load_selected():
            selection = choices.curselection()
            if not selection:
                messagebox.showwarning("Select team", "Please select a team.")
                return
            name = choices.get(selection[0])
            saved = database.get_team(name)
            self.team_name = saved["name"]
            self.selected_players = [p for p in saved["players"].split("|") if p]
            self.available_points = TOTAL_BUDGET - int(saved["value"])
            self.set_selection_enabled(True)
            self.refresh_player_list()
            self.refresh_team_list()
            self.update_summary()
            self.status.set(f"Opened team '{name}'.")
            dialog.destroy()
        ttk.Button(dialog, text="Open", command=load_selected).pack(pady=10)

    def refresh_player_list(self):
        if not hasattr(self, "available_list"):
            return
        self.available_list.delete(0, tk.END)
        if not self.team_name:
            return
        selected = set(self.selected_players)
        for player in database.get_players(self.category.get()):
            if player["name"] not in selected:
                self.available_list.insert(tk.END, f'{player["name"]}  |  {player["value"]} pts')

    def refresh_team_list(self):
        self.team_list.delete(0, tk.END)
        for name in self.selected_players:
            with database.connect() as conn:
                player = conn.execute("SELECT category, value FROM players WHERE name=?",
                                      (name,)).fetchone()
            if player:
                self.team_list.insert(tk.END,
                    f'{name}  |  {player["category"]}  |  {player["value"]} pts')

    def get_player_details(self, display_text):
        name = display_text.split("  |  ")[0]
        with database.connect() as conn:
            return conn.execute("SELECT name, category, value FROM players WHERE name=?",
                                (name,)).fetchone()

    def add_player(self):
        if not self.team_name:
            messagebox.showwarning("Create team", "Please create a new team first.")
            return
        selection = self.available_list.curselection()
        if not selection:
            messagebox.showwarning("Select player", "Please select a player from the left list.")
            return
        player = self.get_player_details(self.available_list.get(selection[0]))
        if len(self.selected_players) >= MAX_PLAYERS:
            messagebox.showerror("Team limit", "A fantasy team can contain only 11 players.")
            return
        category_count = sum(
            1 for name in self.selected_players
            if self.player_category(name) == player["category"]
        )
        limit = CATEGORY_LIMITS[player["category"]]
        if category_count >= limit:
            messagebox.showerror("Category limit",
                f"You can select maximum {limit} player(s) in {player['category']}.")
            return
        if player["value"] > self.available_points:
            messagebox.showerror("Not enough points",
                f"{player['name']} needs {player['value']} points, but only "
                f"{self.available_points} are available.")
            return
        self.selected_players.append(player["name"])
        self.available_points -= player["value"]
        self.refresh_player_list()
        self.refresh_team_list()
        self.update_summary()

    def player_category(self, name):
        with database.connect() as conn:
            row = conn.execute("SELECT category FROM players WHERE name=?", (name,)).fetchone()
            return row["category"] if row else ""

    def remove_player(self):
        selection = self.team_list.curselection()
        if not selection:
            messagebox.showwarning("Select player", "Please select a player from your team list.")
            return
        name = self.team_list.get(selection[0]).split("  |  ")[0]
        with database.connect() as conn:
            row = conn.execute("SELECT value FROM players WHERE name=?", (name,)).fetchone()
        if row:
            self.available_points += row["value"]
        self.selected_players.remove(name)
        self.refresh_player_list()
        self.refresh_team_list()
        self.update_summary()

    def update_summary(self):
        counts = {code: 0 for code in CATEGORY_LIMITS}
        used = 0
        if self.selected_players:
            with database.connect() as conn:
                for name in self.selected_players:
                    row = conn.execute("SELECT category, value FROM players WHERE name=?",
                                       (name,)).fetchone()
                    if row:
                        counts[row["category"]] += 1
                        used += row["value"]
        for code, label in self.category_counts.items():
            label.config(text=f"{CATEGORY_LABELS[code]}: {counts[code]}")
        self.used_label.config(text=f"Points Used: {used}")
        self.available_label.config(text=f"Points Available: {self.available_points}")

    def save_current_team(self):
        if not self.team_name:
            messagebox.showwarning("No team", "Create or open a team before saving.")
            return
        if not self.selected_players:
            messagebox.showwarning("Empty team", "Add at least one player before saving.")
            return
        used = TOTAL_BUDGET - self.available_points
        try:
            database.save_team(self.team_name, self.selected_players, used)
            self.status.set(f"Team '{self.team_name}' saved successfully.")
            messagebox.showinfo("Saved", f"Team '{self.team_name}' has been saved.")
        except Exception as error:
            messagebox.showerror("Database error", f"Could not save team:\n{error}")

    def evaluate_score(self):
        if not self.team_name or not self.selected_players:
            messagebox.showwarning("No team", "Create/open a team and add players first.")
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Evaluate Fantasy Team")
        dialog.geometry("620x460")
        dialog.transient(self.root)
        dialog.grab_set()
        ttk.Label(dialog, text=f"Team: {self.team_name}",
                  font=("Segoe UI", 12, "bold")).pack(pady=(12, 4))
        ttk.Label(dialog, text="Select a match and calculate your team's points.").pack()
        match_var = tk.StringVar()
        matches = database.get_matches()
        match_box = ttk.Combobox(dialog, textvariable=match_var, values=matches,
                                 state="readonly", width=28)
        if matches:
            match_box.current(0)
        match_box.pack(pady=10)

        table_frame = ttk.Frame(dialog, padding=10)
        table_frame.pack(fill="both", expand=True)
        columns = ("player", "score")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        tree.heading("player", text="Player")
        tree.heading("score", text="Fantasy Points")
        tree.column("player", width=330)
        tree.column("score", width=150, anchor="center")
        tree.pack(fill="both", expand=True)
        total_label = ttk.Label(dialog, text="Total Score: —",
                                font=("Segoe UI", 13, "bold"))
        total_label.pack(pady=6)

        def calculate():
            if not match_var.get():
                messagebox.showwarning("Select match", "Please select a match.")
                return
            rows = database.get_match_stats(self.selected_players, match_var.get())
            tree.delete(*tree.get_children())
            for row in rows:
                tree.insert("", tk.END, values=(row["name"], calculate_player_score(row)))
            total_label.config(text=f"Total Score: {calculate_team_score(rows)} points")
            if not rows:
                messagebox.showinfo("No stats", "No player statistics were found for this match.")
        ttk.Button(dialog, text="Calculate Score", command=calculate).pack(pady=(0, 12))
        calculate()

def main():
    database.initialize_database()
    root = tk.Tk()
    FantasyCricketApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
