
import ast
import math
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

COLORS = {
    "header": "#263D35",
    "background": "#F5F7F1",
    "panel": "#FFFFFF",
    "primary": "#648B75",
    "primary_hover": "#4F735F",
    "light_blue": "#DCE8D9",
    "text": "#263D35",
    "secondary": "#718078",
    "border": "#D7E1D5",
    "success": "#4F8A68",
    "danger": "#C65353",
}

# ============================================================
# SAFE MATHEMATICAL EXPRESSION EVALUATOR
# ============================================================

MATH_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "exp": math.exp,
    "log": math.log,
    "log10": math.log10,
    "abs": abs,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
}

MATH_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def evaluate_function(expression, x):
    """
    Safely evaluates a mathematical expression using AST.
    Supported:
    +, -, *, /, **, %, parentheses, x,
    mathematical functions, pi, and e.
    """

    def evaluate_node(node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid constant.")

        elif isinstance(node, ast.Name):
            if node.id == "x":
                return x

            if node.id in MATH_CONSTANTS:
                return MATH_CONSTANTS[node.id]

            raise ValueError(f"Unknown variable: {node.id}")

        elif isinstance(node, ast.BinOp):
            left = evaluate_node(node.left)
            right = evaluate_node(node.right)

            if isinstance(node.op, ast.Add):
                return left + right

            elif isinstance(node.op, ast.Sub):
                return left - right

            elif isinstance(node.op, ast.Mult):
                return left * right

            elif isinstance(node.op, ast.Div):
                return left / right

            elif isinstance(node.op, ast.Pow):
                if abs(right) > 1000:
                    raise ValueError("Exponent is too large.")
                return left ** right

            elif isinstance(node.op, ast.Mod):
                return left % right

            else:
                raise ValueError("Unsupported operator.")

        elif isinstance(node, ast.UnaryOp):
            value = evaluate_node(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            elif isinstance(node.op, ast.USub):
                return -value

            raise ValueError("Unsupported unary operator.")

        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function.")

            function_name = node.func.id

            if function_name not in MATH_FUNCTIONS:
                raise ValueError(
                    f"Unsupported function: {function_name}"
                )

            if node.keywords:
                raise ValueError("Keyword arguments are not supported.")

            arguments = [
                evaluate_node(argument)
                for argument in node.args
            ]

            return MATH_FUNCTIONS[function_name](*arguments)

        else:
            raise ValueError("Invalid mathematical expression.")

    try:
        parsed = ast.parse(expression, mode="eval")

        result = evaluate_node(parsed.body)

        if isinstance(result, complex):
            raise ValueError("Complex results are not supported.")

        if not math.isfinite(result):
            raise ValueError("Function produced an invalid result.")

        return float(result)

    except ZeroDivisionError:
        raise ValueError("Division by zero occurred.")

    except OverflowError:
        raise ValueError("The function produced an excessively large value.")

    except (ValueError, TypeError) as error:
        raise ValueError(str(error))


# ============================================================
# NUMERICAL INTEGRATION METHODS
# ============================================================

def trapezoidal_rule(expression, a, b, n):

    h = (b - a) / n
    rows = []
    total = 0

    for i in range(n + 1):

        x = a + i * h
        fx = evaluate_function(expression, x)

        coefficient = 1 if i == 0 or i == n else 2
        weighted_value = coefficient * fx

        total += weighted_value

        rows.append({
            "i": i,
            "x": x,
            "fx": fx,
            "coefficient": coefficient,
            "weighted": weighted_value
        })

    result = (h / 2) * total

    return result, h, rows


def simpsons_one_third(expression, a, b, n):

    if n % 2 != 0:
        raise ValueError(
            "Simpson's 1/3 Rule requires an even number of subintervals."
        )

    h = (b - a) / n
    rows = []
    total = 0

    for i in range(n + 1):

        x = a + i * h
        fx = evaluate_function(expression, x)

        if i == 0 or i == n:
            coefficient = 1
        elif i % 2 == 1:
            coefficient = 4
        else:
            coefficient = 2

        weighted_value = coefficient * fx
        total += weighted_value

        rows.append({
            "i": i,
            "x": x,
            "fx": fx,
            "coefficient": coefficient,
            "weighted": weighted_value
        })

    result = (h / 3) * total

    return result, h, rows


def simpsons_three_eighths(expression, a, b, n):

    if n % 3 != 0:
        raise ValueError(
            "Simpson's 3/8 Rule requires n to be a multiple of 3."
        )

    h = (b - a) / n
    rows = []
    total = 0

    for i in range(n + 1):

        x = a + i * h
        fx = evaluate_function(expression, x)

        if i == 0 or i == n:
            coefficient = 1
        elif i % 3 == 0:
            coefficient = 2
        else:
            coefficient = 3

        weighted_value = coefficient * fx
        total += weighted_value

        rows.append({
            "i": i,
            "x": x,
            "fx": fx,
            "coefficient": coefficient,
            "weighted": weighted_value
        })

    result = (3 * h / 8) * total

    return result, h, rows


# ============================================================
# MAIN APPLICATION
# ============================================================

class NumericalIntegrationApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Numerical Integration Calculator")
        self.geometry("1350x850")
        self.minsize(1050, 700)

        self.configure(fg_color=COLORS["background"])

        # Scrollable application container
        self.main_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=COLORS["background"],
            corner_radius=0,
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_hover"]
        )
        self.main_scroll.pack(fill="both", expand=True)

        self.presets = {
            "Polynomial": "x**2 + 2*x + 1",
            "Trigonometric": "sin(x)",
            "Exponential": "exp(x)",
            "Logarithmic": "log(x)",
            "Rational": "1/(x+1)",
            "Custom": ""
        }

        self.method_names = [
            "Trapezoidal Rule",
            "Simpson's 1/3 Rule",
            "Simpson's 3/8 Rule"
        ]

        self.create_header(self.main_scroll)
        self.create_main_layout(self.main_scroll)
        self.create_footer(self.main_scroll)

        self.reset_defaults()

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    def create_header(self, parent):

        header = ctk.CTkFrame(
            parent,
            fg_color=COLORS["header"],
            corner_radius=12,
            height=85
        )
        header.pack(fill="x", padx=18, pady=(15, 10))
        header.pack_propagate(False)

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left", padx=20, pady=12)

        logo = ctk.CTkLabel(
            left,
            text="∫",
            font=("Arial", 34, "bold"),
            text_color="#FFFFFF"
        )
        logo.pack(side="left", padx=(0, 12))

        title_frame = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        title_frame.pack(side="left")

        ctk.CTkLabel(
            title_frame,
            text="NUMERICAL INTEGRATION",
            font=("Arial", 22, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="COMPUTATIONAL METHODS",
            font=("Arial", 11),
            text_color="#C8D2D9"
        ).pack(anchor="w")

        self.status_label = ctk.CTkLabel(
            header,
            text="● Ready",
            font=("Arial", 12, "bold"),
            text_color="#A8DCC3"
        )
        self.status_label.pack(side="right", padx=25)

    # --------------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------------

    def create_main_layout(self, parent):

        main = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        main.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=5
        )

        main.grid_columnconfigure(0, weight=1, uniform="columns")
        main.grid_columnconfigure(1, weight=1, uniform="columns")
        main.grid_rowconfigure(0, weight=1)

        self.create_input_panel(main)
        self.create_results_panel(main)

    # --------------------------------------------------------
    # INPUT PANEL
    # --------------------------------------------------------

    def create_input_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=COLORS["panel"],
            corner_radius=12
        )
        panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8),
            pady=5
        )

        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="INPUT PARAMETERS",
            font=("Arial", 17, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            panel,
            text="Configure your mathematical function and integration settings.",
            font=("Arial", 11),
            text_color=COLORS["secondary"],
            wraplength=450,
            justify="left"
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # Function category

        self.add_label(panel, "Function Category")

        self.category_var = ctk.StringVar(value="Polynomial")

        self.category_menu = ctk.CTkOptionMenu(
            panel,
            variable=self.category_var,
            values=list(self.presets.keys()),
            command=self.change_category,
            fg_color="#EDF2F7",
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=COLORS["text"],
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text"],
            height=38
        )
        self.category_menu.pack(fill="x", padx=20, pady=(0, 12))

        # Function expression

        self.add_label(panel, "Function f(x)")

        self.function_entry = ctk.CTkEntry(
            panel,
            height=40,
            placeholder_text="Example: x**2 + 2*x + 1",
            font=("Consolas", 13),
            border_color=COLORS["border"],
            fg_color="#F3F6F8",
            text_color=COLORS["text"]
        )
        self.function_entry.pack(
            fill="x",
            padx=20,
            pady=(0, 5)
        )

        ctk.CTkLabel(
            panel,
            text="Use ** for powers. Example: x**2, sin(x), sqrt(x)",
            font=("Arial", 10),
            text_color=COLORS["secondary"]
        ).pack(anchor="w", padx=20, pady=(0, 12))

        # Limits

        self.add_label(panel, "Integration Limits")

        limits_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        limits_frame.pack(fill="x", padx=20, pady=(0, 12))

        limits_frame.grid_columnconfigure((0, 1), weight=1)

        self.a_entry = self.create_input_field(
            limits_frame, "Lower limit (a)", 0, 0
        )

        self.b_entry = self.create_input_field(
            limits_frame, "Upper limit (b)", 0, 1
        )

        # Subintervals

        self.add_label(panel, "Number of Subintervals (n)")

        self.n_entry = ctk.CTkEntry(
            panel,
            height=38,
            placeholder_text="Enter a positive integer",
            fg_color="#F3F6F8",
            border_color=COLORS["border"],
            text_color=COLORS["text"]
        )
        self.n_entry.pack(fill="x", padx=20, pady=(0, 12))

        # Method

        self.add_label(panel, "Integration Method")

        self.method_var = ctk.StringVar(
            value="Trapezoidal Rule"
        )

        self.method_menu = ctk.CTkOptionMenu(
            panel,
            variable=self.method_var,
            values=self.method_names,
            fg_color="#E7F2FC",
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=COLORS["primary"],
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=COLORS["text"],
            height=40
        )
        self.method_menu.pack(fill="x", padx=20, pady=(0, 18))

        # Buttons

        self.calculate_button = ctk.CTkButton(
            panel,
            text="Calculate Integral",
            height=43,
            font=("Arial", 13, "bold"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self.calculate
        )
        self.calculate_button.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        self.reset_button = ctk.CTkButton(
            panel,
            text="Reset to Defaults",
            height=38,
            fg_color="#EDF2F7",
            hover_color="#DCE4EA",
            text_color=COLORS["text"],
            command=self.reset_defaults
        )
        self.reset_button.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

    # --------------------------------------------------------
    # INPUT HELPERS
    # --------------------------------------------------------

    def add_label(self, parent, text):

        ctk.CTkLabel(
            parent,
            text=text,
            font=("Arial", 12, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(5, 6))

    def create_input_field(self, parent, label, row, column):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        frame.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=(0, 7) if column == 0 else (7, 0)
        )

        ctk.CTkLabel(
            frame,
            text=label,
            font=("Arial", 11),
            text_color=COLORS["secondary"]
        ).pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(
            frame,
            height=38,
            fg_color="#F3F6F8",
            border_color=COLORS["border"],
            text_color=COLORS["text"]
        )
        entry.pack(fill="x")

        return entry

    def change_category(self, category):

        expression = self.presets[category]

        self.function_entry.delete(0, "end")
        self.function_entry.insert(0, expression)

    # --------------------------------------------------------
    # RESULTS PANEL
    # --------------------------------------------------------

    def create_results_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=COLORS["panel"],
            corner_radius=12
        )
        panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0),
            pady=5
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            panel,
            text="CALCULATION RESULTS",
            font=("Arial", 17, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 15))

        # Result card

        result_card = ctk.CTkFrame(
            panel,
            fg_color=COLORS["light_blue"],
            corner_radius=10
        )
        result_card.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            result_card,
            text="APPROXIMATE INTEGRAL",
            font=("Arial", 11, "bold"),
            text_color=COLORS["primary"]
        ).pack(anchor="w", padx=15, pady=(12, 3))

        self.result_value = ctk.CTkLabel(
            result_card,
            text="0.000000",
            font=("Arial", 28, "bold"),
            text_color=COLORS["primary"]
        )
        self.result_value.pack(anchor="w", padx=15, pady=(0, 10))

        # Details

        details = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        details.pack(fill="x", padx=20, pady=(0, 12))

        details.grid_columnconfigure((0, 1), weight=1)

        self.step_value = self.create_result_detail(
            details, "STEP SIZE (h)", "—", 0, 0
        )

        self.selected_method_value = self.create_result_detail(
            details, "SELECTED METHOD", "—", 0, 1
        )

        # Table title

        ctk.CTkLabel(
            panel,
            text="EVALUATION TABLE",
            font=("Arial", 13, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(5, 8))

        # Table

        table_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground=COLORS["text"],
            fieldbackground="#FFFFFF",
            rowheight=28,
            font=("Arial", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#EDF2F7",
            foreground=COLORS["text"],
            font=("Arial", 10, "bold"),
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[("selected", "#D6EAFE")],
            foreground=[("selected", COLORS["text"])]
        )

        columns = (
            "i",
            "x",
            "fx",
            "coefficient",
            "weighted"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=9
        )

        headings = {
            "i": "i",
            "x": "xᵢ",
            "fx": "f(xᵢ)",
            "coefficient": "Weight",
            "weighted": "Weighted f(x)"
        }

        widths = {
            "i": 35,
            "x": 75,
            "fx": 85,
            "coefficient": 65,
            "weighted": 100
        }

        for column in columns:

            self.table.heading(
                column,
                text=headings[column]
            )

            self.table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_result_detail(
        self, parent, title, value, row, column
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.grid(
            row=row,
            column=column,
            sticky="w",
            padx=(0, 15),
            pady=3
        )

        ctk.CTkLabel(
            frame,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=COLORS["secondary"]
        ).pack(anchor="w")

        label = ctk.CTkLabel(
            frame,
            text=value,
            font=("Arial", 13, "bold"),
            text_color=COLORS["text"]
        )
        label.pack(anchor="w")

        return label

    # --------------------------------------------------------
    # FOOTER AND GRAPH WINDOW
    # --------------------------------------------------------

    def create_footer(self, parent):

        footer = ctk.CTkFrame(
            parent,
            fg_color="transparent",
            height=30
        )
        footer.pack(fill="x", padx=20, pady=(3, 10))

        ctk.CTkLabel(
            footer,
            text="Numerical Integration Calculator",
            font=("Arial", 10),
            text_color=COLORS["secondary"]
        ).pack(side="left")

        ctk.CTkLabel(
            footer,
            text="ECE | Python Desktop Application",
            font=("Arial", 10),
            text_color=COLORS["secondary"]
        ).pack(side="right")

    def show_graph(self, expression, a, b):

        graph_window = ctk.CTkToplevel(self)
        graph_window.title("Function Graph")
        graph_window.geometry("750x520")
        graph_window.configure(fg_color=COLORS["background"])

        ctk.CTkLabel(
            graph_window,
            text="FUNCTION GRAPH",
            font=("Arial", 18, "bold"),
            text_color=COLORS["text"]
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            graph_window,
            text=f"f(x) = {expression}",
            font=("Consolas", 12),
            text_color=COLORS["secondary"]
        ).pack(pady=(0, 10))

        figure, axis = plt.subplots(figsize=(7, 4))

        x_values = np.linspace(a, b, 300)
        y_values = []

        for x in x_values:
            try:
                y_values.append(evaluate_function(expression, x))
            except (ValueError, OverflowError):
                y_values.append(np.nan)

        axis.plot(
            x_values,
            y_values,
            color=COLORS["primary"],
            linewidth=2.5,
            label="f(x)"
        )

        axis.set_xlabel("x")
        axis.set_ylabel("f(x)")
        axis.set_title("Function Visualization")
        axis.grid(True, alpha=0.25)
        axis.legend()

        figure.tight_layout()

        canvas = FigureCanvasTkAgg(
            figure,
            master=graph_window
        )
        canvas.draw()
        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        graph_window.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.close_graph(graph_window, figure)
        )

    def close_graph(self, window, figure):

        plt.close(figure)
        window.destroy()

    # --------------------------------------------------------
    # CALCULATION
    # --------------------------------------------------------

    def calculate(self):

        try:

            expression = self.function_entry.get().strip()

            if not expression:
                raise ValueError("Please enter a mathematical function.")

            a = float(self.a_entry.get())
            b = float(self.b_entry.get())
            n = int(self.n_entry.get())

            if not math.isfinite(a) or not math.isfinite(b):
                raise ValueError("Limits must be finite numbers.")

            if a >= b:
                raise ValueError(
                    "The upper limit must be greater than the lower limit."
                )

            if n <= 0:
                raise ValueError(
                    "The number of subintervals must be positive."
                )

            if n > 10000:
                raise ValueError(
                    "Please use no more than 10,000 subintervals."
                )

            # Validate the expression at the interval endpoints.
            evaluate_function(expression, a)
            evaluate_function(expression, b)

            method = self.method_var.get()

            if method == "Trapezoidal Rule":

                result, h, rows = trapezoidal_rule(
                    expression, a, b, n
                )

            elif method == "Simpson's 1/3 Rule":

                result, h, rows = simpsons_one_third(
                    expression, a, b, n
                )

            elif method == "Simpson's 3/8 Rule":

                result, h, rows = simpsons_three_eighths(
                    expression, a, b, n
                )

            else:
                raise ValueError("Please select an integration method.")

            self.display_results(result, h, rows, method)

            self.status_label.configure(
                text="● Calculation Complete",
                text_color="#A8E6CF"
            )

            self.show_graph(expression, a, b)

        except (ValueError, OverflowError, ZeroDivisionError) as error:

            self.status_label.configure(
                text="● Input Error",
                text_color="#FFB4AB"
            )

            messagebox.showerror(
                "Calculation Error",
                str(error)
            )

        except Exception as error:

            self.status_label.configure(
                text="● Error",
                text_color="#FFB4AB"
            )

            messagebox.showerror(
                "Unexpected Error",
                str(error)
            )

    # --------------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------------

    def display_results(self, result, h, rows, method):

        self.result_value.configure(
            text=f"{result:.6f}"
        )

        self.step_value.configure(
            text=f"{h:.6f}"
        )

        self.selected_method_value.configure(
            text=method
        )

        # Clear old rows

        for item in self.table.get_children():
            self.table.delete(item)

        # Insert new evaluation values

        for row in rows:

            self.table.insert(
                "",
                "end",
                values=(
                    row["i"],
                    f'{row["x"]:.6f}',
                    f'{row["fx"]:.6f}',
                    row["coefficient"],
                    f'{row["weighted"]:.6f}'
                )
            )

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    def reset_defaults(self):

        self.category_var.set("Polynomial")

        self.function_entry.delete(0, "end")
        self.function_entry.insert(
            0, "x**2 + 2*x + 1"
        )

        self.a_entry.delete(0, "end")
        self.a_entry.insert(0, "0")

        self.b_entry.delete(0, "end")
        self.b_entry.insert(0, "2")

        self.n_entry.delete(0, "end")
        self.n_entry.insert(0, "6")

        self.method_var.set("Trapezoidal Rule")

        self.result_value.configure(text="0.000000")
        self.step_value.configure(text="—")
        self.selected_method_value.configure(text="—")

        for item in self.table.get_children():
            self.table.delete(item)

        self.status_label.configure(
            text="● Ready",
            text_color="#A8DCC3"
        )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app = NumericalIntegrationApp()
    app.mainloop()
