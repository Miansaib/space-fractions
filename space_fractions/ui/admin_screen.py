"""Admin screen: PIN-protected question management."""

from __future__ import annotations

import tkinter as tk

from space_fractions.admin.admin import Admin
from space_fractions.questions.models import Question
from space_fractions.ui.screen import Screen


class AdminScreen(Screen):
    def __init__(self, app, frame, admin: Admin):
        super().__init__(app, frame)
        self.admin = admin
        self.pin_var = tk.StringVar(value="")
        self.status_label = None
        self.listbox = None
        self.id_var = tk.StringVar(value="")
        self.prompt_var = tk.StringVar(value="")
        self.answer_var = tk.StringVar(value="")
        self.options_vars = [tk.StringVar(value="") for _ in range(4)]
        self.topic_var = tk.StringVar(value="general")

    def build(self) -> None:
        container = tk.Frame(self.frame, bg="#0b1026")
        container.pack(fill="both", expand=True)
        tk.Label(
            container, text="Admin: Update Questions", bg="#0b1026", fg="white",
            font=("Helvetica", 18, "bold"),
        ).pack(pady=(8, 2))

        # PIN entry
        pin_row = tk.Frame(container, bg="#0b1026")
        pin_row.pack(pady=2)
        tk.Label(pin_row, text="Admin PIN:", bg="#0b1026", fg="#ddddff").pack(
            side="left", padx=4
        )
        tk.Entry(pin_row, textvariable=self.pin_var, show="*", width=12).pack(
            side="left", padx=4
        )
        tk.Button(
            pin_row, text="Login", command=self._login, bg="#22335a", fg="white",
        ).pack(side="left", padx=4)

        self.status_label = tk.Label(
            container, text="Enter the admin PIN to continue.",
            bg="#0b1026", fg="#ffcc66", font=("Helvetica", 11),
        )
        self.status_label.pack(pady=2)

        # Question list (shorter to leave room for the editor + buttons)
        self.listbox = tk.Listbox(container, width=90, height=6, bg="#0b1026",
                                  fg="#ffffff", selectbackground="#33508a")
        self.listbox.pack(pady=(4, 2))
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        btn_row = tk.Frame(container, bg="#0b1026")
        btn_row.pack(pady=2)
        tk.Button(
            btn_row, text="Back to Menu", command=self.app.show_menu,
            bg="#5a2233", fg="white",
        ).pack(side="left", padx=4)
        tk.Button(
            btn_row, text="Delete Selected", command=self._delete, bg="#5a2233",
            fg="white",
        ).pack(side="left", padx=4)

        # Editor (two-column layout to keep it compact vertically)
        editor = tk.Frame(container, bg="#0b1026")
        editor.pack(pady=2, fill="x", padx=20)
        self._make_field(editor, 0, 0, "ID", self.id_var)
        self._make_field(editor, 0, 1, "Prompt", self.prompt_var)
        self._make_field(editor, 1, 0, "Option 1", self.options_vars[0])
        self._make_field(editor, 1, 1, "Option 2", self.options_vars[1])
        self._make_field(editor, 2, 0, "Option 3", self.options_vars[2])
        self._make_field(editor, 2, 1, "Option 4", self.options_vars[3])
        self._make_field(editor, 3, 0, "Answer", self.answer_var)
        self._make_field(editor, 3, 1, "Topic", self.topic_var)

        save_row = tk.Frame(container, bg="#0b1026")
        save_row.pack(pady=4)
        tk.Button(
            save_row, text="Add New", command=self._add, bg="#22335a", fg="white",
            width=12,
        ).pack(side="left", padx=6)
        tk.Button(
            save_row, text="Save Changes", command=self._save, bg="#22335a",
            fg="white", width=14,
        ).pack(side="left", padx=6)
        tk.Button(
            save_row, text="Clear Form", command=self._clear_form, bg="#22335a",
            fg="white", width=12,
        ).pack(side="left", padx=6)

    def _make_field(self, parent, row, col, label, var):
        tk.Label(parent, text=label + ":", bg="#0b1026", fg="#ddddff",
                 anchor="e", width=8).grid(row=row, column=col * 2,
                                           sticky="e", pady=1, padx=(0, 2))
        tk.Entry(parent, textvariable=var, width=32).grid(
            row=row, column=col * 2 + 1, sticky="w", padx=(0, 8))

    def _login(self) -> None:
        if self.admin.authenticate(self.pin_var.get(), self.app.admin_pin_hash):
            self.status_label.config(text="Authenticated.", fg="#66ff66")
            self._refresh_list()
        else:
            self.status_label.config(text="Incorrect PIN.", fg="#ff6666")

    def _require_auth(self) -> bool:
        if not self.admin.is_authenticated:
            self.status_label.config(text="Login first.", fg="#ff6666")
            return False
        return True

    def _refresh_list(self) -> None:
        self.listbox.delete(0, "end")
        for q in self.admin.all_questions():
            self.listbox.insert("end", f"{q.id}: {q.prompt} (answer: {q.answer})")

    def _on_select(self, _event=None) -> None:
        selection = self.listbox.curselection()
        if not selection:
            return
        qid = self.listbox.get(selection[0]).split(":", 1)[0]
        question = self.app.repository.get(qid)
        if question is None:
            return
        self.id_var.set(question.id)
        self.prompt_var.set(question.prompt)
        for i, var in enumerate(self.options_vars):
            var.set(question.options[i] if i < len(question.options) else "")
        self.answer_var.set(question.answer)
        self.topic_var.set(question.topic)

    def _collect(self):
        options = [v.get().strip() for v in self.options_vars if v.get().strip()]
        return Question(
            id=self.id_var.get().strip(),
            prompt=self.prompt_var.get().strip(),
            options=options,
            answer=self.answer_var.get().strip(),
            topic=self.topic_var.get().strip() or "general",
        )

    def _add(self) -> None:
        if not self._require_auth():
            return
        question = self._collect()
        if not question.id or not question.prompt or not question.answer:
            self.status_label.config(text="ID, prompt and answer are required.",
                                     fg="#ff6666")
            return
        self.admin.add_question(question)
        self.status_label.config(text=f"Added {question.id}.", fg="#66ff66")
        self._refresh_list()
        self._clear_form()

    def _save(self) -> None:
        if not self._require_auth():
            return
        question = self._collect()
        if not question.id:
            self.status_label.config(text="ID is required.", fg="#ff6666")
            return
        if self.admin.edit_question(question):
            self.status_label.config(text=f"Updated {question.id}.", fg="#66ff66")
        else:
            self.status_label.config(text=f"No question with id {question.id}.",
                                     fg="#ff6666")
        self._refresh_list()

    def _delete(self) -> None:
        if not self._require_auth():
            return
        selection = self.listbox.curselection()
        if not selection:
            self.status_label.config(text="Select a question first.", fg="#ff6666")
            return
        qid = self.listbox.get(selection[0]).split(":", 1)[0]
        self.admin.delete_question(qid)
        self.status_label.config(text=f"Deleted {qid}.", fg="#66ff66")
        self._refresh_list()
        self._clear_form()

    def _clear_form(self) -> None:
        self.id_var.set("")
        self.prompt_var.set("")
        self.answer_var.set("")
        self.topic_var.set("general")
        for var in self.options_vars:
            var.set("")
