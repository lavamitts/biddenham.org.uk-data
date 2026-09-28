import curses
import json
import os


def select_docx_file(folder_path, extension: str = None):
    # Get all .docx (etc.) files in the directory
    if extension is not None:
        extension = extension.replace(".", "")
    try:
        if extension:
            files = [f for f in os.listdir(folder_path) if f.endswith(f".{extension}") and os.path.isfile(os.path.join(folder_path, f))]
        else:
            files = [f for f in os.listdir(folder_path) if f != ".DS_Store" and os.path.isfile(os.path.join(folder_path, f))]

        if files:
            files = sorted([f for f in os.listdir(folder_path) if f.endswith(f".{extension}") and "$" not in f and os.path.isfile(os.path.join(folder_path, f))], reverse=True)

    except Exception as e:
        print(f"Error accessing folder: {e}")
        return None

    if not files:
        print("No matching files found in the specified folder.")
        return None

    def menu(stdscr):
        # Hide the blinking text cursor
        curses.curs_set(0)

        # Initialize color support and use the terminal's default background
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()

        # Keep track of which file is currently highlighted and scroll position
        current_row = 0
        scroll_offset = 0

        while True:
            stdscr.clear()
            height, width = stdscr.getmaxyx()

            # Handle very small terminal windows gracefully
            if height < 6 or width < 20:
                stdscr.addstr(0, 0, "Terminal window is too small.")
                stdscr.refresh()
                key = stdscr.getch()
                if key == 27:
                    return None
                continue

            # Display instructions and folder path safely within width limits
            instructions = "Use Up/Down arrows to navigate, Enter to select, Esc to exit."
            if width > len(instructions):
                stdscr.addstr(0, 0, instructions[: width - 1], curses.A_REVERSE)

            folder_display = f"Folder: {folder_path}"
            if width > len(folder_display):
                stdscr.addstr(1, 0, folder_display[: width - 1])

            # Calculate available rows for file listing
            header_offset = 3
            max_display_rows = height - header_offset - 1
            if max_display_rows < 1:
                max_display_rows = 1

            # Adjust scroll offset to keep the current row visible
            if current_row < scroll_offset:
                scroll_offset = current_row
            elif current_row >= scroll_offset + max_display_rows:
                scroll_offset = current_row - max_display_rows + 1

            # Draw the visible subset of files
            for i in range(max_display_rows):
                file_idx = scroll_offset + i
                if file_idx >= len(files):
                    break

                filename = files[file_idx]

                # Truncate filename if it exceeds the terminal width
                max_len = width - 4
                if max_len > 0 and len(filename) > max_len:
                    filename = filename[: max_len - 3] + "..."

                row_pos = header_offset + i
                if file_idx == current_row:
                    stdscr.attron(curses.A_STANDOUT)
                    stdscr.addstr(row_pos, 2, filename)
                    stdscr.attroff(curses.A_STANDOUT)
                else:
                    stdscr.addstr(row_pos, 2, filename)

            stdscr.refresh()

            # Wait for user input
            key = stdscr.getch()

            # Handle navigation and selection
            if key == curses.KEY_UP:
                current_row = (current_row - 1) % len(files)
            elif key == curses.KEY_DOWN:
                current_row = (current_row + 1) % len(files)
            elif key == curses.KEY_PPAGE:  # Page up
                current_row = max(0, current_row - max_display_rows)
            elif key == curses.KEY_NPAGE:  # Page down
                current_row = min(len(files) - 1, current_row + max_display_rows)
            elif key in [curses.KEY_ENTER, 10, 13]:  # Enter keys
                return files[current_row]
            elif key == 27:  # Escape key
                return None

    # Run the curses application safely
    return curses.wrapper(menu)


def find_file(root_folder, target_filename):
    # Ensure the path is expanded if using tilde or relative paths
    root_folder = os.path.expanduser(root_folder)

    # Check if the directory actually exists
    if not os.path.exists(root_folder):
        return f"Error: The path {root_folder} does not exist."

    # Walk through the directory tree
    for root, dirs, files in os.walk(root_folder):
        if target_filename in files:
            # Join the current directory path with the filename
            return (
                True,
                os.path.join(root, target_filename),
            )

    return (
        False,
        "File not found.",
    )


def read_file_content(file_path: str, encoding: str = "utf-8") -> str:
    """Reads the entire content of a file and returns it as a string."""
    with open(file_path, "r", encoding=encoding) as file:
        return file.read()


def load_json_if_exists(filepath):
    """
    Check if a file exists and return JSON content if it does.
    Returns None if the file doesn't exist.
    """

    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    return None
