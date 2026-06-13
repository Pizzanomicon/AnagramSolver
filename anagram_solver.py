# Anagram Highlighter Application
# Phil Warren 2026
# Designed this to help me figure out how the sign at the Kennedy Center could be made better.

import tkinter as tk  # Import Tkinter for the desktop GUI.
from tkinter import ttk  # Import themed Tkinter widgets.
from collections import Counter  # Import Counter for letter counting.


DEFAULT_SOURCE = "The Donald J. Trump and The John F. Kennedy Memorial Center for the Performing Arts"  # Set the default anagram source phrase.


def normalized_letter(character, case_sensitive=False):  # Define a helper that converts a character into a comparable anagram letter.
    if character.isalpha():  # Check whether the character is a letter.
        if case_sensitive:  # Check whether uppercase and lowercase should be treated as different letters.
            return character  # Return the original letter so case matters.
        else:  # Handle the default case-insensitive mode.
            return character.upper()  # Return uppercase so matching is case-insensitive.
    else:  # Handle punctuation, spaces, and other non-letter characters.
        return None  # Return None so non-letters are ignored.


def count_letters(text, case_sensitive=False):  # Define a helper that counts only letters in a string.
    counts = Counter()  # Create an empty counter for letters.
    for character in text:  # Visit every character in the text.
        letter = normalized_letter(character, case_sensitive)  # Normalize the character according to the case-sensitivity setting.
        if letter is not None:  # Check whether this character should count as a letter.
            counts[letter] += 1  # Add one use of this letter.
    return counts  # Return the completed letter counts.


def format_counts(counts):  # Define a helper that formats counts for display.
    pieces = []  # Create a list of small text fragments.
    for letter in sorted(counts):  # Visit letters alphabetically for readable output.
        amount = counts[letter]  # Read the amount for this letter.
        if amount > 0:  # Include only letters with positive remaining or overused counts.
            pieces.append(f"{letter}×{amount}")  # Add a compact count fragment.
    if len(pieces) == 0:  # Check whether there are no fragments.
        return "None"  # Return a friendly empty-state label.
    else:  # Handle the normal non-empty case.
        return "  ".join(pieces)  # Return the fragments separated by spaces.


class AnagramHighlighterApp:  # Define the main application class.
    def __init__(self, root):  # Initialize the app with the root window.
        self.root = root  # Store the root window.
        self.root.title("Anagram Highlighter")  # Set the window title.
        self.root.geometry("980x760")  # Set a comfortable starting window size.
        self.source_labels = []  # Store label widgets that represent the source phrase.
        self.source_counts = Counter()  # Store the current source letter counts.
        self.case_sensitive_var = tk.BooleanVar(value=False)  # Store whether matching should distinguish uppercase from lowercase.
        self.build_interface()  # Build all interface widgets.
        self.rebuild_source_letters()  # Build the initial source letter display.
        self.update_guess_highlights()  # Highlight the initial empty guess.

    def build_interface(self):  # Build the application interface.
        main_frame = ttk.Frame(self.root, padding=12)  # Create the outer frame with padding.
        main_frame.pack(fill="both", expand=True)  # Make the outer frame fill the whole window.

        title_label = ttk.Label(main_frame, text="Anagram Highlighter", font=("Arial", 18, "bold"))  # Create the title label.
        title_label.pack(anchor="w")  # Place the title at the left edge.

        help_label = ttk.Label(main_frame, text="Edit the source phrase, then type a candidate anagram. Used source letters turn yellow; overused guess letters turn red.")  # Create the help label.
        help_label.pack(anchor="w", pady=(4, 12))  # Place the help label below the title.

        source_label = ttk.Label(main_frame, text="Source phrase:")  # Create the source field label.
        source_label.pack(anchor="w")  # Place the source field label.

        self.source_text = tk.Text(main_frame, height=4, wrap="word", undo=True)  # Create a multiline source text widget.
        self.source_text.pack(fill="x", pady=(2, 10))  # Place the source text widget.
        self.case_sensitive_check = ttk.Checkbutton(main_frame, text="Case sensitive", variable=self.case_sensitive_var, command=self.on_case_sensitive_changed)  # Create a checkbox for case-sensitive matching.
        self.case_sensitive_check.pack(anchor="w", pady=(0, 10))  # Place the checkbox below the source phrase field.
        self.source_text.insert("1.0", DEFAULT_SOURCE)  # Insert the default source phrase.
        self.source_text.bind("<<Modified>>", self.on_source_modified)  # Rebuild the source display when the source changes.

        source_display_label = ttk.Label(main_frame, text="Source letters:")  # Create the source letter display label.
        source_display_label.pack(anchor="w")  # Place the source letter display label.

        self.source_canvas = tk.Canvas(main_frame, height=160, highlightthickness=1, highlightbackground="#cccccc")  # Create a canvas for scrolling source letters.
        self.source_canvas.pack(fill="x", pady=(2, 10))  # Place the canvas.

        self.source_scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.source_canvas.yview)  # Create the scrollbar for the canvas.
        self.source_scrollbar.place(in_=self.source_canvas, relx=1.0, rely=0.0, relheight=1.0, anchor="ne")  # Attach the scrollbar to the canvas edge.

        self.source_canvas.configure(yscrollcommand=self.source_scrollbar.set)  # Connect the canvas scroll position to the scrollbar.

        self.source_frame = ttk.Frame(self.source_canvas)  # Create the inner frame that will hold letter labels.
        self.source_canvas_window = self.source_canvas.create_window((0, 0), window=self.source_frame, anchor="nw")  # Put the inner frame inside the canvas.
        self.source_frame.bind("<Configure>", self.on_source_frame_configure)  # Update scroll bounds when the inner frame changes size.
        self.source_canvas.bind("<Configure>", self.on_source_canvas_configure)  # Keep the inner frame width matched to the canvas.

        guess_label = ttk.Label(main_frame, text="Your anagram attempt:")  # Create the guess field label.
        guess_label.pack(anchor="w")  # Place the guess field label.

        self.guess_text = tk.Text(main_frame, height=7, wrap="word", undo=True)  # Create the guess text widget.
        self.guess_text.pack(fill="both", expand=True, pady=(2, 10))  # Place the guess text widget.
        self.guess_text.tag_configure("ok", background="#d9f7d9")  # Configure valid used letters with a pale green background.
        self.guess_text.tag_configure("overused", background="#ffb3b3", foreground="#7a0000")  # Configure overused letters with a red warning style.
        self.guess_text.tag_configure("ignored", foreground="#777777")  # Configure ignored punctuation and spaces with gray text.
        self.guess_text.bind("<<Modified>>", self.on_guess_modified)  # Re-highlight the guess whenever it changes.

        button_frame = ttk.Frame(main_frame)  # Create a small row for buttons.
        button_frame.pack(fill="x", pady=(0, 10))  # Place the button row.

        clear_button = ttk.Button(button_frame, text="Clear guess", command=self.clear_guess)  # Create a button that clears the guess.
        clear_button.pack(side="left")  # Place the clear button on the left.

        copy_remaining_button = ttk.Button(button_frame, text="Copy remaining letters", command=self.copy_remaining_letters)  # Create a button that copies unused letters.
        copy_remaining_button.pack(side="left", padx=(8, 0))  # Place the copy button after the clear button.

        self.status_label = ttk.Label(main_frame, text="", font=("Arial", 12, "bold"))  # Create a status label.
        self.status_label.pack(anchor="w", pady=(4, 4))  # Place the status label.

        self.remaining_label = ttk.Label(main_frame, text="", wraplength=920, justify="left")  # Create a label for remaining letters.
        self.remaining_label.pack(anchor="w", pady=(2, 2))  # Place the remaining label.

        self.overused_label = ttk.Label(main_frame, text="", wraplength=920, justify="left")  # Create a label for overused letters.
        self.overused_label.pack(anchor="w", pady=(2, 2))  # Place the overused label.

    def on_source_frame_configure(self, event):  # Respond when the source letter frame changes size.
        self.source_canvas.configure(scrollregion=self.source_canvas.bbox("all"))  # Update the scrollable canvas area.

    def on_source_canvas_configure(self, event):  # Respond when the canvas changes size.
        self.source_canvas.itemconfigure(self.source_canvas_window, width=event.width)  # Match the inner frame width to the canvas width.

    def on_source_modified(self, event):  # Handle changes to the source phrase.
        if self.source_text.edit_modified():  # Check whether the source text was actually modified.
            self.source_text.edit_modified(False)  # Reset the modified flag.
            self.rebuild_source_letters()  # Recreate the source letter labels.
            self.update_guess_highlights()  # Recalculate the guess against the new source.

    def on_guess_modified(self, event):  # Handle changes to the guess text.
        if self.guess_text.edit_modified():  # Check whether the guess text was actually modified.
            self.guess_text.edit_modified(False)  # Reset the modified flag.
            self.update_guess_highlights()  # Recalculate the guess highlights.

    def get_source_text(self):  # Read the current source phrase.
        return self.source_text.get("1.0", "end-1c")  # Return the text without Tkinter's automatic trailing newline.

    def get_guess_text(self):  # Read the current guess text.
        return self.guess_text.get("1.0", "end-1c")  # Return the text without Tkinter's automatic trailing newline.

    def rebuild_source_letters(self):  # Rebuild the visual grid of source letters.
        for child in self.source_frame.winfo_children():  # Visit every existing source-letter widget.
            child.destroy()  # Remove the old widget.
        self.source_labels = []  # Reset the list of source labels.
        source = self.get_source_text()  # Read the source phrase.
        self.source_counts = count_letters(source, self.case_sensitive_var.get())  # Count source letters using the current case-sensitivity setting.
        columns = 36  # Choose how many source characters to show per row.
        for index, character in enumerate(source):  # Walk through each source character.
            letter = normalized_letter(character, self.case_sensitive_var.get())  # Normalize this source character using the current case-sensitivity setting.
            display_character = character  # Start with the original display character.
            if character == " ":  # Check whether the character is a space.
                display_character = "·"  # Display spaces as visible dots.
            label = tk.Label(self.source_frame, text=display_character, width=2, height=1, relief="ridge", font=("Consolas", 13))  # Create a visible box for the character.
            row = index // columns  # Calculate the row for this character.
            column = index % columns  # Calculate the column for this character.
            label.grid(row=row, column=column, padx=1, pady=1, sticky="nsew")  # Place the label in the grid.
            self.source_labels.append((character, letter, label))  # Store the original character, normalized letter, and label widget.

    def update_guess_highlights(self):  # Update all highlights and count labels.
        guess = self.get_guess_text()  # Read the current guess.
        typed_counts = count_letters(guess, self.case_sensitive_var.get())  # Count typed letters using the current case-sensitivity setting.
        usable_counts = Counter()  # Create a counter for letters that fit inside the source supply.
        overused_counts = Counter()  # Create a counter for letters that exceed the source supply.
        for letter in typed_counts:  # Visit each typed letter.
            source_amount = self.source_counts[letter]  # Read how many source copies exist.
            typed_amount = typed_counts[letter]  # Read how many typed copies exist.
            if typed_amount <= source_amount:  # Check whether the guess stays within the source supply.
                usable_counts[letter] = typed_amount  # Mark all typed copies as usable.
            else:  # Handle letters that were typed too many times.
                usable_counts[letter] = source_amount  # Mark only the source amount as usable.
                overused_counts[letter] = typed_amount - source_amount  # Mark the surplus as overused.

        remaining_counts = Counter()  # Create a counter for unused source letters.
        for letter in self.source_counts:  # Visit each source letter.
            remaining_counts[letter] = self.source_counts[letter] - usable_counts[letter]  # Subtract usable typed letters from source letters.

        self.update_source_label_styles(typed_counts)  # Update the source grid to show consumed letters.
        self.update_guess_text_tags(guess)  # Update the guess field to show overused letters.
        self.update_status_labels(remaining_counts, overused_counts)  # Update summary labels.

    def update_source_label_styles(self, typed_counts):  # Update source character boxes based on the current guess.
        remaining_typed_counts = Counter(typed_counts)  # Copy typed counts so source boxes can consume them visually.
        for character, letter, label in self.source_labels:  # Visit each source label.
            if letter is None:  # Check whether this source character is punctuation or spacing.
                label.configure(background="#eeeeee", foreground="#888888")  # Dim ignored non-letter source characters.
            else:  # Handle real source letters.
                if remaining_typed_counts[letter] > 0:  # Check whether this source letter has been used by the guess.
                    label.configure(background="#ffe88a", foreground="#000000")  # Highlight used source letters in yellow.
                    remaining_typed_counts[letter] -= 1  # Consume one visual copy of this source letter.
                else:  # Handle source letters not yet used.
                    label.configure(background="#ffffff", foreground="#000000")  # Show unused source letters normally.

    def update_guess_text_tags(self, guess):  # Apply color tags inside the guess text widget.
        self.guess_text.tag_remove("ok", "1.0", "end")  # Remove previous valid-letter tags.
        self.guess_text.tag_remove("overused", "1.0", "end")  # Remove previous overused-letter tags.
        self.guess_text.tag_remove("ignored", "1.0", "end")  # Remove previous ignored-character tags.
        seen_counts = Counter()  # Track how many times each letter has appeared in the guess so far.
        for index, character in enumerate(guess):  # Visit every character in the guess.
            start_index = f"1.0+{index}c"  # Compute the Tkinter start index for this character.
            end_index = f"1.0+{index + 1}c"  # Compute the Tkinter end index for this character.
            letter = normalized_letter(character, self.case_sensitive_var.get())  # Normalize the guess character using the current case-sensitivity setting.
            if letter is None:  # Check whether this guess character is punctuation or spacing.
                self.guess_text.tag_add("ignored", start_index, end_index)  # Mark non-letters as ignored.
            else:  # Handle real guess letters.
                seen_counts[letter] += 1  # Count this occurrence of the letter.
                if seen_counts[letter] <= self.source_counts[letter]:  # Check whether this occurrence is allowed.
                    self.guess_text.tag_add("ok", start_index, end_index)  # Mark this letter as valid.
                else:  # Handle a letter occurrence beyond the available supply.
                    self.guess_text.tag_add("overused", start_index, end_index)  # Mark this letter as overused.

    def update_status_labels(self, remaining_counts, overused_counts):  # Update the textual summary below the guess.
        remaining_total = sum(remaining_counts.values())  # Count how many source letters remain unused.
        overused_total = sum(overused_counts.values())  # Count how many invalid surplus letters were typed.
        if overused_total > 0:  # Check whether the guess uses illegal extra letters.
            self.status_label.configure(text="Overused letters found.", foreground="#a00000")  # Show an error status.
        else:  # Handle guesses with no overused letters.
            if remaining_total == 0:  # Check whether all source letters have been used.
                self.status_label.configure(text="Exact anagram! No source letters remain.", foreground="#006000")  # Show a success status.
            else:  # Handle valid partial anagrams.
                self.status_label.configure(text="Valid partial anagram. You may leave letters out.", foreground="#704c00")  # Show a partial-success status.
        self.remaining_label.configure(text=f"Remaining letters: {format_counts(remaining_counts)}")  # Show remaining source letters.
        self.overused_label.configure(text=f"Overused letters: {format_counts(overused_counts)}")  # Show overused guess letters.

    def clear_guess(self):  # Clear the guess field.
        self.guess_text.delete("1.0", "end")  # Delete all guess text.
        self.update_guess_highlights()  # Refresh highlights after clearing.

    def copy_remaining_letters(self):  # Copy unused letters to the clipboard.
        guess = self.get_guess_text()  # Read the current guess.
        typed_counts = count_letters(guess)  # Count typed guess letters.
        remaining_counts = Counter()  # Create a counter for remaining letters.
        for letter in self.source_counts:  # Visit each source letter.
            used_amount = typed_counts[letter]  # Read how many times the guess used this letter.
            if used_amount > self.source_counts[letter]:  # Check whether usage exceeds source supply.
                used_amount = self.source_counts[letter]  # Cap usage at the source supply.
            remaining_counts[letter] = self.source_counts[letter] - used_amount  # Calculate remaining copies.
        remaining_letters = []  # Create a list for remaining letters.
        for letter in sorted(remaining_counts):  # Visit remaining letters alphabetically.
            amount = remaining_counts[letter]  # Read the amount left.
            for copy_index in range(amount):  # Repeat the letter once for each remaining copy.
                remaining_letters.append(letter)  # Add this remaining letter to the output list.
        clipboard_text = "".join(remaining_letters)  # Join remaining letters into a simple string.
        self.root.clipboard_clear()  # Clear the existing clipboard.
        self.root.clipboard_append(clipboard_text)  # Put the remaining letters onto the clipboard.
        self.root.update()  # Ask Tkinter to keep the clipboard contents available.
    
    def on_case_sensitive_changed(self):  # Handle changes to the case-sensitivity checkbox.
        self.rebuild_source_letters()  # Recount and redraw the source letters using the new case rule.
        self.update_guess_highlights()  # Recalculate the guess highlights using the new case rule.

def main():  # Define the script entry point.
    root = tk.Tk()  # Create the Tkinter root window.
    app = AnagramHighlighterApp(root)  # Create the anagram highlighter application.
    root.mainloop()  # Run the Tkinter event loop.


if __name__ == "__main__":  # Run the app only when this file is executed directly.
    main()  # Start the program.
