import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    from PIL import Image, ImageChops, ImageTk
except ImportError:
    # Preview thumbnails and Auto Combine's sprite check need Pillow: pip install pillow
    Image = None
    ImageChops = None
    ImageTk = None

def resource_path(relative_path):
    """Get path to a bundled resource, works both in dev and compiled .exe"""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

# ---------------- Sims-style Theme Constants ----------------

SIMS_FONT = ("Comic Sans MS", 10, "bold")
DARK_BLUE = "#000052"
BUTTON_BLUE = "#2d74ae"
TEXT_COLOUR = "#ffffff"
WARNING_COLOUR = "#ff6b6b"

# ---------------- Recolour Combiner Main Code ----------------

class ReColbinerApp:

    # ---------------- Instruction Window Text ----------------

    HELP_TEXT = (
        "RECOLBINER - v1.0.0\n\n"
        "The Sims 1 Recolour Combining Tool\n"
        "\n"
        "Combine several Custom Content IFF files into one Multi-Object file "
        "that cycles through the graphics of the originals in game. "
        "Basically giving us proxy-recolour functionality for the Sims 1.\n\n"
        "Fewer files, fewer ID conflicts, and a lot more room in your Downloads "
        "folder for more CC.\n"
        "\n"
        "Full notes, known limitations, and bug reporting info are on my Patreon:\n\n"
        "https://www.patreon.com/cw/FeralMoonwytch\n"
        "\n"
        "------------------------------\n"
        "INSTRUCTIONS\n"
        "------------------------------\n"
        "1. Backup your Downloads folder. Whole thing, make a copy "
        "somewhere else, just in case.\n"
        "2. Select the folder where the CC to combine is located.\n"
        "3. Choose the save path for your new combined files. It defaults "
        "to the folder you're in. You can create a new folder for your "
        "combined items to keep them quarantined from your original CC.\n"
        "4. Select the items you want to combine from the list. The "
        "first item you choose will be the Main File. Hold CTRL to "
        "select multiple, or drag down the list.\n"
        "5. Update the catalogue name and new file name if you desire.\n"
        "6. Hit Combine - Repeat steps 4-6 until all your desired files "
        "are combined.\n"
        "7. From your Downloads folder you must, at minimum, move out "
        "all the files that were Main Files. Your new Multi-Object items "
        "have inherited those files' GUIDs and will conflict with them.\n"
        "8. Boot the game and test your new objects.\n"
        "9. To cycle the graphic, re-select and place the object in "
        "Build Mode. Once the desired colour is reached it can be "
        "safely moved around in Buy Mode without changing again.\n"
        "10. Download even more custom content.\n"
        "\n"
        "------------------------------\n"
        "AUTO COMBINE\n"
        "------------------------------\n"
        "Instead of picking files by hand, select your folder and save "
        "path, then hit Auto Combine.\n"
        "\n"
        "Every file in the folder is checked from the top down. Files that "
        "have the same structure and near-identical sprite shapes as an "
        "earlier file are treated as its recolours and combined into one "
        "Multi-Object file. Items with no recolours in the folder are left alone. "
        "Files already made by ReColbiner are skipped. The same notes on Main File "
        "GUIDs apply (Step 7).\n"
        "\n"
        "Similarity is how closely the sprite shapes must match.\n"
        "1 = Identical Shape\n"
        "Lower = More Forgiving\n"
        "0 = Any Accepted\n"
        "Max Group Files is the most files Auto Combine puts into one Multi. "
        "Both settings reset to their defaults each time the program is opened.\n"
        "\n"
        "------------------------------\n"
        "APPEND\n"
        "------------------------------\n"
        "Append Functionality has been added as of version 1.0.0. Only items "
        "made by that version or later will be compatible to append onto.\n"
        "\n"
        "1. Select the Multi-Object file made by ReColbiner first to assign it as "
        "the Main File. The Combine button then changes to Append Files.\n"
        "2. Select new recolours after it that you wish to add into the Multi file. "
        "For best results they should be recolours of the same item type the Multi "
        "was made from.\n"
        "3. Hit Append Files.\n"
        "\n"
        "The Multi is updated in place - The Save Path, New File Name "
        "and Catalogue Name boxes are ignored, and no new file is "
        "created. The Multi's txt file, if there is one, is updated "
        "with the new file names. Make a backup of the Multi first if "
        "you want to keep the old version.\n"
        "\n"
        "------------------------------\n"
        "LICENCE - USAGE TERMS\n"
        "------------------------------\n"
        "ReColbiner is and always will be free to download and use. "
        "Please don't pay anyone for it or resell it.\n"
        "\n"
        "ReColbiner is currently in the process of transitioning to an "
        "open-source project on GitHub. I'm working towards making the "
        "source code publicly available under the GNU General Public "
        "License v3.0 (GPL-3.0), allowing the community to explore, "
        "learn from, modify and build upon the tool.\n"
        "\n"
        "For any updated unpublished source code the following "
        "guidelines apply:\n\n"
        "- You're welcome to download and use ReColbiner for personal "
        "and commercial purposes.\n"
        "- Please don't repackage or re-host the official releases "
        "elsewhere. Link back to the Patreon page instead, so everyone "
        "can access the latest version and bug fixes.\n"
        "- Any objects or custom content (CC) files you create using "
        "ReColbiner are entirely yours to share, sell (if that's your "
        "thing), or use however you like. These guidelines apply to the "
        "tool itself, not the content you create with it.\n"
        "\n"
        "Once the source code is available on GitHub, the GPL-3.0 "
        "licence will apply, allowing anyone to reuse portions of the "
        "code, fork the project, make modifications and distribute "
        "their own versions, provided they follow the terms of the "
        "licence.\n"
    )

    # ---------------- CTSS (Catalogue String) Constants ----------------

    CATALOG_ENCODING = "cp1252"  # US (lang 1) & International (lang 2) text
    DESC_SUFFIX = "\r\n\r\nTo cycle graphic pick up and place item in Build Mode - Added with ReColbiner"

    # --------------------- App Code --------------------------

    def __init__(self, root_master):
        self.root = root_master

        # -------------- App Attributes ---------------
        self.fileContents_list = []
        self.fileName_list = []
        self.mainIdx = 0
        self.oriCatalogue_name = ""
        self.last_default_file_name = ""
        self.append_mode = False  # True while the Main File is a Multi - The Combine button then appends
        self.combine_failed_on_save = False  # Set by Run_Combine when a failure was about writing the file
        self.save_path = ""

        self.folder_dir = ""
        self.folder_files = []       # All .iff filenames found in the selected folder
        self.prev_selection = set()  # Tracks listbox selection between events

        self.output_has_entries = False  # tracks whether the output panel already has content

        # -------------- Auto Combine Settings (edited in the Help window, reset each session) ---------------
        self.auto_similarity = self.AUTO_SIMILARITY_THRESHOLD  # Last valid value, what Auto Combine actually uses
        self.auto_max_group = self.AUTO_MAX_GROUP_FILES
        self.similarity_var = tk.StringVar(value=f"{self.auto_similarity:g}")  # Text shown in the Help window entries
        self.max_group_var = tk.StringVar(value=str(self.auto_max_group))
        self.help_window = None

        self.root.title("ReColbiner: The Sims 1 Recolour Combiner - Version 1.0.0")
        self.root.iconbitmap(resource_path("recolbiner_C4_dresser.ico"))
        window_width, window_height = 750, 550  # Wide enough for all six buttons plus the help button
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.configure(bg=DARK_BLUE)

        # -------------- Sprite Preview Attributes ---------------

        self.preview_window = None
        self.preview_thumbs_frame = None
        self._preview_photos = []   # Keep references alive so Tkinter doesn't garbage-collect them
        self._preview_cache = {}    # filename -> decoded PIL Image (or None), avoids re-decoding

        # ---------------- Top Button Bar ----------------

        # Button Frame to held buttons at the top of widget
        button_frame = tk.Frame(root_master, bg=DARK_BLUE, bd=4, relief="ridge", padx=5, pady=5)
        button_frame.pack(side="top", fill="x")

        # Help button - pinned to the right edge
        # Packed before button_group so it claims space first (button_group then centers in what remains)
        help_size = 32
        help_btn = tk.Canvas(
            button_frame, width=help_size, height=help_size,
            bg=DARK_BLUE, highlightthickness=0, cursor="hand2"
        )
        pad = 3
        help_btn.create_oval(
            pad, pad, help_size - pad, help_size - pad,
            outline=TEXT_COLOUR, width=2, fill=BUTTON_BLUE
        )
        help_btn.create_text(
            help_size / 2, help_size / 2, text="?",
            font=("Comic Sans MS", 14, "bold"), fill=TEXT_COLOUR
        )
        help_btn.bind("<Button-1>", self.on_help)
        help_btn.pack(side="right", padx=10)

        # Button Group to group main buttons in the centre of Button Frame
        button_group = tk.Frame(button_frame, bg=DARK_BLUE)
        button_group.pack()  # No side/fill = centers itself in button_frame

        select_btn = tk.Button(
            button_group, text="Select Folder", command=self.on_select_folder,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=4, width=10
        )
        select_btn.pack(side="left", padx=5)

        clear_btn = tk.Button(
            button_group, text="Clear Files", command=self.on_clear_files,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=4, width=10
        )
        clear_btn.pack(side="left", padx=5)

        change_save_path_btn = tk.Button(
            button_group, text="Save Path", command=self.on_change_save_path,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=4, width=10
        )
        change_save_path_btn.pack(side="left", padx=5)

        auto_combine_btn = tk.Button(
            button_group, text="Auto Combine", command=self.on_auto_combine,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=4, width=10
        )
        auto_combine_btn.pack(side="left", padx=5)

        # Doubles as the Append button - update_main_file switches its text when the Main File is a Multi
        self.combine_btn = tk.Button(
            button_group, text="Combine Files", command=self.on_combine_files,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=4, width=10
        )
        self.combine_btn.pack(side="left", padx=5)

        # Greyed out while Auto Combine runs, so nothing can change the lists mid-scan
        self.action_buttons = [select_btn, clear_btn, change_save_path_btn, auto_combine_btn, self.combine_btn]

        # ---------------- Panels Frame ----------------

        panels_frame = tk.Frame(root_master, bg=DARK_BLUE, padx=5, pady=5)
        panels_frame.pack(side="top", fill="both", expand=True)

        panels_frame.columnconfigure(0, weight=1, uniform="panels")
        panels_frame.columnconfigure(1, weight=1, uniform="panels")
        panels_frame.rowconfigure(7, weight=1)

        # Top panel: Main file (single-line height, spans both columns)
        main_file_label = tk.Label(
            panels_frame, text="Main File",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        main_file_label.grid(row=0, column=0, columnspan=2, sticky="w", padx=5, pady=(0, 0))

        main_file_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        main_file_container.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=(0, 5))
        main_file_container.columnconfigure(0, weight=1)

        self.main_file_display = tk.Label(
            main_file_container, text="", anchor="w",
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            padx=5, pady=3
        )
        self.main_file_display.grid(row=0, column=0, sticky="ew")

        # Save Path panel: Same dimensions/style as Main File (single-line, spans both columns)
        save_path_label = tk.Label(
            panels_frame, text="Save Path",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        save_path_label.grid(row=2, column=0, columnspan=2, sticky="w", padx=5, pady=(0, 0))

        save_path_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        save_path_container.grid(row=3, column=0, columnspan=2, sticky="ew", padx=5, pady=(0, 5))
        save_path_container.columnconfigure(0, weight=1)

        self.save_path_display = tk.Label(
            save_path_container, text="", anchor="w",
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            padx=5, pady=3
        )
        self.save_path_display.grid(row=0, column=0, sticky="ew")

        # Catalogue Name and New File Name: Editable single-line entries, one per column
        catalogue_label = tk.Label(
            panels_frame, text="Catalogue Name",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        catalogue_label.grid(row=4, column=0, sticky="w", padx=5, pady=(0, 0))

        new_file_name_label = tk.Label(
            panels_frame, text="New File Name",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        new_file_name_label.grid(row=4, column=1, sticky="w", padx=5, pady=(0, 0))

        self.catalogue_name_var = tk.StringVar()
        catalogue_entry_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        catalogue_entry_container.grid(row=5, column=0, sticky="ew", padx=5, pady=(0, 5))
        catalogue_entry_container.columnconfigure(0, weight=1)

        self.catalogue_name_entry = tk.Entry(
            catalogue_entry_container, textvariable=self.catalogue_name_var,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            insertbackground=TEXT_COLOUR, relief="flat", bd=0
        )
        self.catalogue_name_entry.grid(row=0, column=0, sticky="ew", padx=5, pady=3)

        self.new_file_name_var = tk.StringVar()
        new_file_name_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        new_file_name_container.grid(row=5, column=1, sticky="ew", padx=5, pady=(0, 5))
        new_file_name_container.columnconfigure(0, weight=1)

        self.new_file_name_entry = tk.Entry(
            new_file_name_container, textvariable=self.new_file_name_var,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            insertbackground=TEXT_COLOUR, relief="flat", bd=0
        )
        self.new_file_name_entry.grid(row=0, column=0, sticky="ew", padx=5, pady=3)

        # Left panel: Selected files list
        left_label = tk.Label(
            panels_frame, text="Select Files To Combine",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        left_label.grid(row=6, column=0, sticky="w", padx=5, pady=(0, 0))

        left_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        left_container.grid(row=7, column=0, sticky="nsew", padx=5)
        left_container.rowconfigure(0, weight=1)
        left_container.columnconfigure(0, weight=1)

        self.file_listbox = tk.Listbox(
            left_container, selectmode="extended", exportselection=False,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            selectbackground="#ffffff", selectforeground=DARK_BLUE,
            bd=0, highlightthickness=0
        )
        self.file_listbox.grid(row=0, column=0, sticky="nsew")

        left_scrollbar = tk.Scrollbar(
            left_container, orient="vertical", command=self.file_listbox.yview
        )
        left_scrollbar.grid(row=0, column=1, sticky="ns")
        self.file_listbox.configure(yscrollcommand=left_scrollbar.set)

        self.file_listbox.bind("<<ListboxSelect>>", self.on_listbox_select)

        # Right panel: Output
        right_label = tk.Label(
            panels_frame, text="Combined File Output",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        )
        right_label.grid(row=6, column=1, sticky="w", padx=5, pady=(0, 0))

        right_container = tk.Frame(panels_frame, bg=DARK_BLUE, bd=4, relief="ridge")
        right_container.grid(row=7, column=1, sticky="nsew", padx=5)
        right_container.rowconfigure(0, weight=1)
        right_container.columnconfigure(0, weight=1)

        self.output_text = tk.Text(
            right_container, wrap="word", state="disabled", width=1,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            bd=0, highlightthickness=0
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")

        right_scrollbar = tk.Scrollbar(
            right_container, orient="vertical", command=self.output_text.yview
        )
        right_scrollbar.grid(row=0, column=1, sticky="ns")
        self.output_text.configure(yscrollcommand=right_scrollbar.set)


    # ---------------- File Handling Methods ----------

    def Select_Folder(self):
        folder_path = filedialog.askdirectory(title="Select Folder")
        if not folder_path:
            return

        try:
            all_files = os.listdir(folder_path)
        except OSError:
            self.append_output(
                f"Error: Could not open folder '{folder_path}'", is_error=True)
            return

        self.folder_dir = folder_path
        self.folder_files = sorted((
            f for f in all_files
             if f.lower().endswith(".iff") and os.path.isfile(os.path.join(folder_path, f))),
            key=str.lower
        )

        # A new folder means a fresh combine list - old picks no longer apply
        self.fileName_list = []
        self.fileContents_list = []
        self.prev_selection = set()
        self.mainIdx = 0
        self.oriCatalogue_name = ""
        self.last_default_file_name = ""
        self.main_file_display.configure(text="")

        # Default save path to the folder itself - user can still override via Change Save Path
        self.save_path = folder_path
        self.update_save_path_display()

        if not self.folder_files:
            self.append_output(f"No IFF files found in: '{folder_path}'.")


    def Read_File_Contents(self, filename):
        # Reads one file's bytes on demand - only called when it's selected for combining
        # Raises OSError if the file can no longer be read
        # Caller is responsible for catching this and showing a friendly message
        path = os.path.join(self.folder_dir, filename)
        with open(path, "rb") as f:
            return bytearray(f.read())


    def Clear_Files(self):
        self.fileName_list = []
        self.fileContents_list = []
        self.prev_selection = set()
        self.mainIdx = 0
        self.oriCatalogue_name = ""
        self.last_default_file_name = ""
        self.main_file_display.configure(text="")
        self.file_listbox.selection_clear(0, "end")


    def Assign_MainFile(self):
        selected_names = self.get_selected_file_names()
        if len(selected_names) == 1 and selected_names[0] in self.fileName_list:
            idx = self.fileName_list.index(selected_names[0])
            self.mainIdx = idx


    # ---------------- CTSS Catalogue Helpers ----------------

    def Read_Catalogue_Name(self):

        # Walks chunk headers to find the first CTSS chunk in a file's bytes, or None
        headerSize = 64
        chunkHeaderSize = 76
        pos = headerSize
        chunk = bytearray()
        main_fileContents = self.fileContents_list[0]
        while pos < len(main_fileContents):
            if pos + 8 > len(main_fileContents):
                raise ValueError("File ends in the middle of a chunk header - it may be corrupted or truncated.")

            chunkType = bytes(main_fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(main_fileContents[pos + 4:pos + 8], byteorder="big")
            chunkEnd = pos + chunkSize

            if chunkSize <= 0:
                raise ValueError("File contains an invalid chunk size - it may be corrupted.")

            if chunkType == b"CTSS":
                chunk = main_fileContents[pos:chunkEnd]

            pos = chunkEnd

        if not chunk:
            return ""

        # Reads the International Catalogue Name (language code 2) from a CTSS chunk (FD FF format only)
        # Falls back to the US Catalogue Name (language code 1) if no International name pair is present
        # Returns '' if unsupported or not found - never raises error as this is just for populating the display
        ctss_body = chunk[chunkHeaderSize:]
        version = int.from_bytes(ctss_body[0:2], byteorder="little", signed=True)
        if version != -3:
            return ""

        count = int.from_bytes(ctss_body[2:4], byteorder="little")
        offset = 4
        us_name = ""
        us_name_found = False
        for _ in range(count):
            lang = ctss_body[offset]
            offset += 1
            end1 = ctss_body.index(0, offset)
            str1 = bytes(ctss_body[offset:end1])
            offset = end1 + 1
            end2 = ctss_body.index(0, offset)
            offset = end2 + 1

            # Searches for International lang-2 pair
            if lang == 2:
                return str1.decode(self.CATALOG_ENCODING, errors="replace")

            # First lang-1 pair seen is the US Name - remember it in case there's no lang 2 at all
            if lang == 1 and not us_name_found:
                us_name = str1.decode(self.CATALOG_ENCODING, errors="replace")
                us_name_found = True

        # No International pair found in this chunk - fall back to whatever US name we captured
        return us_name

    # ---------------- Sprite Preview Helpers ----------------

    # 0x10 is the direction the base game's own BMP_ catalogue thumbnails face
    # Checked against Maxis IFF files
    # 0x04 is its mirror image, which is why old swatches came out flipped and jumbled
    # Beds are the exception, their catalogue thumbnail faces 0x04
    DGRP_PREVIEW_DIRECTION = 0x10
    DGRP_BED_DIRECTION = 0x04
    BED_BHAV_NAME = b"tweak sleep begin"  # Only ever a BHAV name in bed type items
    DGRP_ZOOMS = (3, 2, 1)  # Zoom 3 has the biggest sprites
    DGRP_PREVIEW_MIN_OPAQUE_PIXELS = 40  # Below this a candidate counts as basically blank
    MAX_PREVIEW_DIMENSION = 200  # Longest side cap in pixels, so big images can't blow out the popup

    # Multi-tile objects: screen distance of ONE tile step, per DGRP zoom level
    # Which way a +1 step along each tile axis points on screen, per view direction
    # Multipliers of DGRP_TILE_STEP: ((x_axis_x, x_axis_y), (y_axis_x, y_axis_y))
    # Each direction is the last one rotated 90 degrees
    # First axis is the OBJD Sub Index high byte, second axis is its low byte
    DGRP_TILE_STEP = {3: (64, 32), 2: (32, 16), 1: (16, 8)}
    DGRP_TILE_AXES = {
        0x10: ((-1, -1), (1, -1)),
        0x04: ((-1, 1), (-1, -1)),
        0x01: ((1, 1), (-1, 1)),
        0x40: ((1, -1), (1, 1)),
    }

    # SPR2 pixel run commands: (bytes per pixel, colour byte offset, alpha byte offset)
    SPR2_PIXEL_FORMATS = {
        0x01: (2, 1, None),  # Z, colour
        0x02: (3, 1, 2),  # Z, colour, alpha
        0x06: (1, 0, None),  # Colour only
    }

    def Get_Preview_Image(self, fileContents):
        """Builds the preview picture from an IFF's DGRP and SPR2 chunks.
        Tries the multi-tile object first (OBJDs sharing a Master ID, tiles placed by Sub Index).
        Then tries each DGRP chunk on its own, in file order.
        Each candidate tries the preferred direction first.
        That is DGRP_PREVIEW_DIRECTION, or DGRP_BED_DIRECTION if a BHAV is named BED_BHAV_NAME.
        If it has fewer than DGRP_PREVIEW_MIN_OPAQUE_PIXELS, the busiest of the other directions wins.
        Falls back to the first SPR2 chunk's largest sprite if no DGRP gives anything usable.
        Returns a PIL Image, or None if Pillow isn't installed or nothing was found."""
        if Image is None:
            return None

        def read(at, size=4, signed=False):
            return int.from_bytes(fileContents[at:at + size], byteorder="little", signed=signed)

        # ---- Chunk table, walked once ----
        # chunks[type][chunk ID] = data start, i.e. just after the 76-byte chunk header
        chunks = {b"SPR2": {}, b"PALT": {}, b"DGRP": {}}
        objds = []  # (Master ID, Sub Index, Base Graphic, Grid X, Grid Y) per OBJD
        pos = 64  # Skip the IFF file header
        while pos + 76 <= len(fileContents):
            chunkType = bytes(fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
            if chunkSize <= 0:
                break
            dataStart = pos + 76
            if chunkType in chunks:
                chunks[chunkType][int.from_bytes(fileContents[pos + 8:pos + 10], byteorder="big")] = dataStart
            elif chunkType == b"OBJD" and chunkSize - 76 >= 24:
                objds.append((
                    read(dataStart + 20, 2),  # Master ID
                    read(dataStart + 22, 2, True),  # Sub Index
                    read(dataStart + 6, 2),  # Base Graphic, a DGRP chunk ID
                    read(dataStart + 23, 1, True),  # Grid X, Sub Index high byte
                    read(dataStart + 22, 1, True),  # Grid Y, Sub Index low byte
                ))
            pos += chunkSize

        # ---- DGRP chunks (version 20003/20004) ----
        # dgrp_images[DGRP chunk ID] = {(direction, zoom): [(SPR2 chunk ID, frame, xoff, yoff, flags), ...]}
        # None for DGRP versions 20000/20001, which are skipped.
        # Every sprite entry is kept, not just the first.
        # Shrubs and plants layer several sprites, sometimes from different SPR2 chunks, per direction.
        # xoff/yoff are the signed Sprite X/Y offsets, relative to the centre of the compiled image.
        # They are NOT the 4-byte float Object X/Y offsets that v20004 adds.
        # flags bit 0x01 means the layer is mirrored.
        dgrp_images = {}
        for graphic_id, dataStart in chunks[b"DGRP"].items():
            version = read(dataStart, 2)
            if version not in (20003, 20004):
                dgrp_images[graphic_id] = None
                continue
            entry_size = 32 if version == 20004 else 24
            p = dataStart + 6
            images = {}
            for _ in range(read(dataStart + 2, 2)):
                direction, zoom, sprite_count = (read(p + i) for i in (0, 4, 8))
                p += 12
                # Per entry: Chunk ID, frame, X offset (signed), Y offset (signed), Z offset (float), flags.
                # v20004 adds float Object X/Y offsets after these, which are skipped.
                images[(direction, zoom)] = [
                    (read(q), read(q + 4), read(q + 8, 4, True), read(q + 12, 4, True), read(q + 20))
                    for q in range(p, p + sprite_count * entry_size, entry_size)
                ]
                p += sprite_count * entry_size
            dgrp_images[graphic_id] = images

        # ---- Candidates: each is a tile list [(tile_x, tile_y, images), ...] ----
        # Multi-tile objects have one OBJD per tile.
        # Shared Master ID, own Sub Index, own Base Graphic (a DGRP chunk ID).
        # Sub Index holds the grid position, high byte one axis and low byte the other.
        # A sofa is 0x000, 0x100, 0x200.
        # The catalogue-only OBJD flagged Sub Index -1 is not a tile.
        # Master ID 0 means a standalone single-tile object.
        candidates = []
        tiles = [o for o in objds if o[1] != -1 and o[0] != 0 and o[2] in dgrp_images]
        if len(tiles) >= 2:
            # Stick to one object: the catalogue OBJD's Master ID if there is one, else the first tile's.
            catalogue_masters = [o[0] for o in objds if o[1] == -1 and o[0] != 0]
            master_id = catalogue_masters[0] if catalogue_masters else tiles[0][0]
            placed = {}
            for tile_master, _sub_index, base_graphic, tile_x, tile_y in tiles:
                if tile_master == master_id:
                    placed.setdefault((tile_x, tile_y), base_graphic)
            multi_tile = [(tile_x, tile_y, dgrp_images[graphic]) for (tile_x, tile_y), graphic in placed.items()]
            # One unreadable tile would make a partial assembly wrong, so skip the whole object.
            if len(multi_tile) >= 2 and all(images is not None for _x, _y, images in multi_tile):
                candidates.append(multi_tile)
        # A single-tile object is just one tile at (0, 0).
        # DGRPs named as an OBJD Base Graphic go first, the rest follow in file order.
        # Other DGRPs can be partial pieces, like the tick marks in the bb_bm adverts.
        base_graphics = {o[2] for o in objds}
        ordered_ids = sorted(dgrp_images, key=lambda graphicID: graphicID not in base_graphics)
        candidates += [[(0, 0, dgrp_images[g])] for g in ordered_ids if dgrp_images[g] is not None]

        # ---- SPR2 sprite lookup, cached so scanning directions reuses shared frames ----
        headers, palettes, sprite_cache = {}, {}, {}

        def get_header(chunk_id):
            """Returns (default palette ID, sprite start offsets) for one SPR2 chunk, or (None, None)."""
            if chunk_id not in headers:
                start = chunks[b"SPR2"][chunk_id]
                hdr_version = read(start)
                if hdr_version == 1000:
                    count, default_palt = read(start + 4), read(start + 8)
                    headers[chunk_id] = (default_palt, [start + read(start + 12 + 4 * i) for i in range(count)])
                elif hdr_version == 1001:
                    default_palt, count = read(start + 4), read(start + 8)
                    starts, cur = [], start + 12
                    for _ in range(count):
                        starts.append(cur + 8)  # Skip this sprite's own Version(4) + Size(4)
                        cur += 8 + read(cur + 4)
                    headers[chunk_id] = (default_palt, starts)
                else:
                    headers[chunk_id] = (None, None)
            return headers[chunk_id]

        def get_sprite(chunk_id, frame_no):
            """Decodes one SPR2 sprite (one zoom/rotation image) into an RGBA PIL Image.
            Returns None for unknown chunks (e.g. old SPR# chunks), bad frames, missing palettes and zero-area sprites.
            The bed parks empty 0x0 frames at huge offsets like (x, -1116), which would blow out the shared canvas."""
            key = (chunk_id, frame_no)
            if key in sprite_cache:
                return sprite_cache[key]
            sprite_cache[key] = None  # Stays None on every early exit below, so failures are cached too
            if chunk_id not in chunks[b"SPR2"]:
                return sprite_cache[key]
            default_palt, sprite_starts = get_header(chunk_id)
            if default_palt not in chunks[b"PALT"] or frame_no >= len(sprite_starts):
                return sprite_cache[key]

            if default_palt not in palettes:
                # PALT data: Version(4) + Colour count(4) + Reserved(8) + that many 3-byte RGB entries.
                base = chunks[b"PALT"][default_palt] + 16
                palettes[default_palt] = [
                    tuple(fileContents[base + 3 * i:base + 3 * i + 3])
                    for i in range(read(chunks[b"PALT"][default_palt] + 4))
                ]
            palette = palettes[default_palt]

            spriteStart = sprite_starts[frame_no]  # Points at the sprite's own Width field
            width, height = read(spriteStart, 2), read(spriteStart + 2, 2)
            if width == 0 or height == 0:
                return sprite_cache[key]
            # Width(2) + Height(2) + Flags(4) + Palette(2) come before the Transparent colour index.
            transparent_idx = read(spriteStart + 10, 2)
            # Row data starts after Transparent colour(2) + Yloc(2) + Xloc(2).
            cur = spriteStart + 16

            pixels = bytearray(width * height * 4)  # RGBA, all zeros = fully transparent
            y = 0
            while y < height and cur + 2 <= len(fileContents):
                rowVal = read(cur, 2)
                rowCmd, rowCount = rowVal >> 13, rowVal & 0x1FFF
                if rowCmd == 0x05:  # Sprite end marker
                    break
                if rowCmd == 0x04:  # Skip N fully-transparent rows in one go
                    y += rowCount
                    cur += 2
                    continue
                if rowCmd != 0x00:  # Unrecognised row command, bail out rather than misread the rest
                    break

                rowEnd = cur + rowCount
                q = cur + 2
                x = 0
                while q < rowEnd and x < width:
                    pixVal = read(q, 2)
                    pixCmd, pixCount = pixVal >> 13, pixVal & 0x1FFF
                    q += 2
                    if pixCmd == 0x03:  # Transparent run, no pixel data follows
                        x += pixCount
                        continue
                    pixel_format = self.SPR2_PIXEL_FORMATS.get(pixCmd)
                    if pixel_format is None:  # Unrecognised pixel command, stop this row early
                        break

                    size, colour_offset, alpha_offset = pixel_format
                    for i in range(min(pixCount, width - x)):
                        colourIdx = fileContents[q + i * size + colour_offset]
                        if colourIdx == transparent_idx:
                            continue
                        # Alpha is stored 0-31, scale up to 0-255
                        alpha = 255 if alpha_offset is None else min(255, fileContents[q + i * size + alpha_offset] * 8)
                        out = (y * width + x + i) * 4
                        pixels[out:out + 4] = bytes((*palette[colourIdx], alpha))
                    x += pixCount
                    q += size * pixCount + (size * pixCount) % 2  # Runs are padded to 2-byte alignment
                cur = rowEnd
                y += 1

            assert Image is not None  # Checked at the top of Get_Preview_Image, but not inside nested functions
            sprite_cache[key] = Image.frombytes("RGBA", (width, height), bytes(pixels))
            return sprite_cache[key]

        # ---- Composite each candidate, preferred direction first ----
        preferred = self.DGRP_BED_DIRECTION if self.BED_BHAV_NAME in fileContents else self.DGRP_PREVIEW_DIRECTION
        directions = [preferred] + [d for d in sorted(self.DGRP_TILE_AXES) if d != preferred]
        for tiles in candidates:
            best_image, best_count = None, 0  # First busiest direction wins
            for direction in directions:
                axes = self.DGRP_TILE_AXES[direction]
                # Zoom 3 first, then 2, then 1.
                # Each tile's layers move by its grid position projected onto the screen.
                # Tiles are drawn back to front, highest on screen first.
                # A layer's stored Y offset is its BOTTOM edge, so its top is yoff - height.
                # X is the left edge as stored.
                # Mirrored layers get flipped pixels but keep their stored offset as given.
                # Offsets in a mirrored direction are already final, reflecting them again swaps tiles.
                # Layers that can't be decoded are skipped rather than failing the whole image.
                layers = []  # (PIL Image, x, y), later layers on top
                for zoom in self.DGRP_ZOOMS:
                    layers.clear()
                    step_x, step_y = self.DGRP_TILE_STEP[zoom]
                    placed = []
                    for tile_x, tile_y, images in tiles:
                        if images.get((direction, zoom)):
                            offset_x = (tile_x * axes[0][0] + tile_y * axes[1][0]) * step_x
                            offset_y = (tile_x * axes[0][1] + tile_y * axes[1][1]) * step_y
                            placed.append((offset_y, offset_x, images[(direction, zoom)]))

                    for offset_y, offset_x, entries in sorted(placed, key=lambda t: t[:2]):
                        for spr_id, frame, xoff, yoff, flags in entries:
                            sprite = get_sprite(spr_id, frame)
                            if sprite is not None:
                                if flags & 0x01:
                                    sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                                layers.append((sprite, xoff + offset_x, yoff - sprite.height + offset_y))
                    if layers:
                        break
                if not layers:
                    continue

                minx = min(x for _img, x, _y in layers)
                miny = min(y for _img, _x, y in layers)
                maxx = max(x + img.width for img, x, _y in layers)
                maxy = max(y + img.height for img, _x, y in layers)
                canvas = Image.new("RGBA", (max(1, maxx - minx), max(1, maxy - miny)), (0, 0, 0, 0))
                for layer_img, x, y in layers:
                    canvas.alpha_composite(layer_img, (x - minx, y - miny))
                # Alpha histogram bucket 0 is fully transparent, everything else counts as opaque.
                opaque_pixel_count = sum(canvas.getchannel("A").histogram()[1:])

                if opaque_pixel_count > best_count:
                    best_image, best_count = canvas, opaque_pixel_count
                if direction == preferred and opaque_pixel_count >= self.DGRP_PREVIEW_MIN_OPAQUE_PIXELS:
                    break  # Preferred direction is good enough, no need to scan the rest
            if best_count >= self.DGRP_PREVIEW_MIN_OPAQUE_PIXELS:
                return best_image

        # Fallback: no usable DGRP, so guess with the first SPR2 chunk's largest sprite.
        if not chunks[b"SPR2"]:
            return None
        first_spr2_id = next(iter(chunks[b"SPR2"]))
        spriteStarts = get_header(first_spr2_id)[1]
        if not spriteStarts:
            return None
        areas = [read(s, 2) * read(s + 2, 2) for s in spriteStarts]
        return get_sprite(first_spr2_id, areas.index(max(areas)))

    @staticmethod
    def Get_Tile_Count(fileContents):
        """Counts how many tiles the object in an IFF covers.
        Multi-tile objects have one OBJD per tile plus a catalogue-only OBJD flagged Sub Index -1.
        So the count is the number of OBJDs minus that one.
        Tiles are counted by unique Sub Index (grid position) in case an OBJD is duplicated.
        Single-tile objects have a single OBJD, so they count as 1.
        Always returns at least 1."""
        sub_indexes = set()
        pos = 64  # Skip the IFF file header
        while pos + 76 <= len(fileContents):
            chunkType = bytes(fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
            if chunkSize <= 0:
                break
            if chunkType == b"OBJD" and chunkSize - 76 >= 24:
                sub_index = int.from_bytes(fileContents[pos + 76 + 22:pos + 76 + 24], byteorder="little", signed=True)
                if sub_index != -1:  # Catalogue-only OBJD is not a tile
                    sub_indexes.add(sub_index)
            pos += chunkSize
        return max(1, len(sub_indexes))

    @staticmethod
    def Get_Tile_Grid(fileContents):
        """Returns (columns, rows) of the object's tile grid, from each OBJD's Sub Index.
        High byte is one axis, low byte is the other. Catalogue-only OBJD (Sub Index -1) is skipped."""
        cells = set()
        pos = 64  # Skip the IFF file header
        while pos + 76 <= len(fileContents):
            chunkType = bytes(fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
            if chunkSize <= 0:
                break
            if chunkType == b"OBJD" and chunkSize - 76 >= 24:
                sub_index = int.from_bytes(fileContents[pos + 76 + 22:pos + 76 + 24], byteorder="little", signed=True)
                if sub_index != -1:
                    cells.add(((sub_index >> 8) & 0xFF, sub_index & 0xFF))
            pos += chunkSize
        if not cells:
            return 1, 1
        return max(c[0] for c in cells) + 1, max(c[1] for c in cells) + 1

    def _get_tile_count(self, filename):
        """Tile label for one currently-selected file (e.g. "2x2"), or None if it couldn't be read."""
        try:
            idx = self.fileName_list.index(filename)
            contents = self.fileContents_list[idx]
            count = self.Get_Tile_Count(contents)
            small, large = sorted(self.Get_Tile_Grid(contents))
            if small * large != count:  # Irregular shape, so a grid label would mislead
                return str(count)
            return f"{small}x{large}"
        # noinspection PyBroadException - a malformed IFF should just mean "no count", never a crash
        except Exception:
            return None

    def _get_dgrp_count(self, filename):
        """Total DGRP chunks in one currently-selected file, or None if it couldn't be read."""
        try:
            contents = self.fileContents_list[self.fileName_list.index(filename)]
            count = 0
            pos = 64  # Skip the IFF file header
            while pos + 8 <= len(contents):
                chunkType = bytes(contents[pos:pos + 4])
                chunkSize = int.from_bytes(contents[pos + 4:pos + 8], byteorder="big")
                if chunkSize <= 0:
                    break
                if chunkType == b"DGRP":
                    count += 1
                pos += chunkSize
            return count
        # noinspection PyBroadException - a malformed IFF should just mean "no count", never a crash
        except Exception:
            return None

    @staticmethod
    def _get_sprite_shape(contents):
        """Dynamic sprite layout of one file, or None if it couldn't be read.
        Returns one sorted tuple of flag numbers per dynamic range, flag = SPR2 ID minus the range's first ID.
        Ranges come from the file's OBJD chunks, and overlapping ranges merge the way the Combine merges them.
        So ((0, 1, 2), (0, 5)) means two ranges, the first with flags 0-2 and the second with flags 0 and 5.
        Static sprites are left out on purpose, the Combine keeps their own shape.
        An empty tuple means the file has no dynamic sprites.
        A Multi made by ReColbiner keeps its ORIGINAL dynamic sprite count in the OBJD's Daily Depreciation [148:150]
        Its Number of Dynamic Sprites [206:208] was overwritten with Number of Graphics, so that count is used instead."""
        try:
            ids = []
            is_multi = False
            objd_ranges: list[tuple[int, int]] = []
            multi_ranges: list[tuple[int, int]] = []
            pos = 64  # Skip the IFF file header
            while pos + 10 <= len(contents):
                chunkType = bytes(contents[pos:pos + 4])
                chunkSize = int.from_bytes(contents[pos + 4:pos + 8], byteorder="big")
                if chunkSize <= 0:
                    break
                if chunkType == b"SPR2":
                    ids.append(int.from_bytes(contents[pos + 8:pos + 10], byteorder="big"))
                elif chunkType == b"BHAV":
                    if bytes(contents[pos + 12:pos + 76]).split(b"\x00")[0] == ReColbinerApp.MULTI_BHAV_NAME:
                        is_multi = True
                elif chunkType == b"OBJD" and chunkSize >= 208:
                    objd_base = int.from_bytes(contents[pos + 204:pos + 206], byteorder="little")
                    objd_count = int.from_bytes(contents[pos + 206:pos + 208], byteorder="little")
                    if objd_base and objd_count:
                        objd_ranges.append((objd_base, objd_count))
                    multi_count = int.from_bytes(contents[pos + 148:pos + 150], byteorder="little")
                    if objd_base and multi_count:
                        multi_ranges.append((objd_base, multi_count))
                pos += chunkSize
            if not ids:
                return None

            if is_multi:
                objd_ranges = multi_ranges

            merged_ranges: list[tuple[int, int]] = []
            for range_start, range_count in sorted(objd_ranges):
                if merged_ranges and range_start < merged_ranges[-1][0] + merged_ranges[-1][1]:
                    range_end = max(merged_ranges[-1][0] + merged_ranges[-1][1], range_start + range_count)
                    merged_ranges[-1] = (merged_ranges[-1][0], range_end - merged_ranges[-1][0])
                else:
                    merged_ranges.append((range_start, range_count))

            return tuple(
                tuple(sorted(i - range_start for i in ids if range_start <= i < range_start + range_count))
                for range_start, range_count in merged_ranges
            )
        # noinspection PyBroadException - a malformed IFF should just mean "no tag", never a crash
        except Exception:
            return None

    def _is_sprite_mismatch(self, filename, main_shape):
        """True if this file has dynamic sprites the Main File's animation won't switch correctly.
        The comparison itself is Dynamic_Shapes_Match, shared with Auto Combine.
        The Main File never mismatches itself, and nothing is flagged if either side couldn't be read."""
        try:
            idx = self.fileName_list.index(filename)
            if idx == self.mainIdx or main_shape is None:
                return False
            file_shape = self._get_sprite_shape(self.fileContents_list[idx])
            return not self.Dynamic_Shapes_Match(main_shape, file_shape)
        # noinspection PyBroadException - a malformed IFF should just mean "no tag", never a crash
        except Exception:
            return False

    def _get_skip_label(self, filename):
        """Short warning tag for one currently-selected file (e.g. "Food"), or None if it can be combined.
        None is also returned if the file couldn't be read."""
        try:
            idx = self.fileName_list.index(filename)
            reason = self.Get_Skip_Reason(self.Get_Match_Signature(self.fileContents_list[idx]))
            return self.SKIP_REASON_LABEL[reason] if reason else None
        # noinspection PyBroadException - a malformed IFF should just mean "no tag", never a crash
        except Exception:
            return None

    def _get_master_name(self, filename):
        """Name of the Master OBJD for one currently-selected file (e.g. "Stair - Retro"), or None.
        Multi-tile objects keep it on the catalogue OBJD, flagged Sub Index -1.
        Single tile objects have no such OBJD, so their first OBJD name is used."""
        try:
            contents = self.fileContents_list[self.fileName_list.index(filename)]
            first_name = None
            pos = 64  # Skip the IFF file header
            while pos + 76 <= len(contents):
                chunkType = bytes(contents[pos:pos + 4])
                chunkSize = int.from_bytes(contents[pos + 4:pos + 8], byteorder="big")
                if chunkSize <= 0:
                    break
                if chunkType == b"OBJD" and chunkSize - 76 >= 24:
                    raw_name = bytes(contents[pos + 12:pos + 76]).split(b"\x00")[0]
                    name = raw_name.decode(self.CATALOG_ENCODING, errors="replace")
                    sub_index = int.from_bytes(contents[pos + 76 + 22:pos + 76 + 24], byteorder="little", signed=True)
                    if sub_index == -1:
                        return name or None
                    if first_name is None:
                        first_name = name
                pos += chunkSize
            return first_name or None
        # noinspection PyBroadException - a malformed IFF should just mean "no name", never a crash
        except Exception:
            return None

    def _get_cached_preview(self, filename):
        """Decodes (and caches) the preview image for one currently-selected file.
        Looks its bytes up in fileContents_list rather than hitting disk again, since
        on_listbox_select already read them in. Returns None (and prints a traceback
        to the console) if decoding failed for some reason."""
        if filename in self._preview_cache:
            return self._preview_cache[filename]

        try:
            idx = self.fileName_list.index(filename)
            contents = self.fileContents_list[idx]
            preview_img = self.Get_Preview_Image(contents)
        # noinspection PyBroadException - deliberately broad: countless things can go wrong
        # decoding an arbitrary/malformed IFF, and any of them should fall back to "no
        # preview" rather than crash the app, so every failure mode needs to land here.
        except Exception:
            import traceback
            traceback.print_exc()  # DEBUG: full traceback printed to the console
            preview_img = None

        self._preview_cache[filename] = preview_img
        return preview_img

    def Refresh_Preview_Panel(self):
        """Rebuilds the preview popup to show one thumbnail per currently-selected file,
        left-to-right in the order they were selected (fileName_list is already kept in
        that order for the Main File logic, so it's reused here as-is). Called whenever
        the listbox selection changes - files added grow the strip, deselected files
        drop back out of it."""
        if self.preview_window is None or not self.preview_window.winfo_exists():
            self.preview_window = tk.Toplevel(self.root)
            self.preview_window.iconbitmap(resource_path("recolbiner_C4_dresser.ico"))
            self.preview_window.title("Thumbnail Preview")
            self.preview_window.configure(bg=DARK_BLUE)
            self.preview_thumbs_frame = tk.Frame(self.preview_window, bg=DARK_BLUE)
            self.preview_thumbs_frame.pack(padx=10, pady=10)

        # Wipe the old set of thumbnail widgets before rebuilding from the current selection
        for child in self.preview_thumbs_frame.winfo_children():
            child.destroy()
        self._preview_photos = []  # Drop old PhotoImage refs now that their widgets are gone

        if Image is None:
            tk.Label(
                self.preview_thumbs_frame, text="Pillow not installed - run: pip install pillow",
                bg=DARK_BLUE, fg=TEXT_COLOUR, font=SIMS_FONT, wraplength=300
            ).grid(row=0, column=0, padx=5, pady=5)
            return
        assert ImageTk is not None  # Set alongside Image in the same try/except at module level

        if not self.fileName_list:
            tk.Label(
                self.preview_thumbs_frame, text="No files selected",
                bg=DARK_BLUE, fg=TEXT_COLOUR, font=SIMS_FONT
            ).grid(row=0, column=0, padx=5, pady=5)
            self.preview_window.title("Thumbnail Preview")
            return

        # Main File's sprite layout, worked out once and compared against every other thumbnail
        main_sprite_shape = None
        if self.fileContents_list and self.mainIdx < len(self.fileContents_list):
            main_sprite_shape = self._get_sprite_shape(self.fileContents_list[self.mainIdx])

        for col, filename in enumerate(self.fileName_list):
            preview_img = self._get_cached_preview(filename)

            cell = tk.Frame(self.preview_thumbs_frame, bg=DARK_BLUE, bd=2, relief="ridge")
            cell.grid(row=0, column=col, padx=5, pady=5, sticky="n")
            tk.Frame(cell, width=100, height=1, bg=DARK_BLUE).pack()  # Forces a minimum frame width

            if preview_img is None:
                thumb_label = tk.Label(
                    cell, text="No preview\n(see console)", bg=DARK_BLUE, fg=TEXT_COLOUR,
                    font=SIMS_FONT, width=12, height=6, wraplength=90
                )
                thumb_label.pack(fill="x")
            else:
                # Only ever shrinks, never enlarges.
                # Longest side is capped at MAX_PREVIEW_DIMENSION.
                shown_img = preview_img
                scale = self.MAX_PREVIEW_DIMENSION / max(preview_img.width, preview_img.height)
                if scale < 1:
                    new_size = (
                        max(1, round(preview_img.width * scale)),
                        max(1, round(preview_img.height * scale)),
                    )
                    shown_img = preview_img.resize(new_size, Image.Resampling.LANCZOS)
                # Blank dark blue margin so the tile count never sits on top of the sprite
                margin_left, margin_top, margin_bottom = 0, 0, 35
                padded_img = Image.new(
                    "RGBA",
                    (shown_img.width + margin_left, shown_img.height + margin_top + margin_bottom),
                    DARK_BLUE
                )
                padded_img.paste(shown_img.convert("RGBA"), (margin_left, margin_top), shown_img.convert("RGBA"))
                photo = ImageTk.PhotoImage(padded_img)
                self._preview_photos.append(photo)  # Keep it alive - Label only holds a weak ref
                thumb_label = tk.Label(cell, image=photo, bg=DARK_BLUE)
                thumb_label.pack(fill="x")

            # Tile count, bottom left of the thumbnail, so like sized items are easy to match up
            tile_count = self._get_tile_count(filename)
            if tile_count is not None:
                tk.Label(
                    thumb_label, text=str(tile_count), bg=DARK_BLUE, fg=TEXT_COLOUR,
                    font=("Comic Sans MS", 14, "bold")
                ).place(relx=0, rely=1, anchor="sw")

            # DGRP count, bottom right of the thumbnail, in line with the tile count
            dgrp_count = self._get_dgrp_count(filename)
            if dgrp_count is not None:
                tk.Label(
                    thumb_label, text=f"DGRP: {dgrp_count}", bg=DARK_BLUE, fg=TEXT_COLOUR,
                    font=("Comic Sans MS", 8, "bold")
                ).place(relx=1, rely=1, anchor="se")

            # Skip tag, top left of the thumbnail - Warns that this item must not be combined
            skip_label = self._get_skip_label(filename)
            if skip_label is not None:
                tk.Label(
                    thumb_label, text=skip_label, bg=DARK_BLUE, fg=WARNING_COLOUR,
                    font=("Comic Sans MS", 8, "bold")
                ).place(relx=0, rely=0, anchor="nw")

            # Sprite mismatch tag, top left under the skip tag (or in its place if there isn't one)
            # Warns that this file has dynamic sprite flags the Main File doesn't so they won't switch correctly
            if self._is_sprite_mismatch(filename, main_sprite_shape):
                tk.Label(
                    thumb_label, text="Sprite Mismatch", bg=DARK_BLUE, fg=WARNING_COLOUR,
                    font=("Comic Sans MS", 8, "bold")
                ).place(relx=0, rely=0, y=(16 if skip_label is not None else 0), anchor="nw")

            # Master OBJD name, above the file name - Shows what the item was cloned from
            master_name = self._get_master_name(filename)
            if master_name is not None:
                tk.Label(
                    cell, text=master_name, bg=DARK_BLUE, fg=TEXT_COLOUR,
                    font=("Comic Sans MS", 8, "bold"), wraplength=300
                ).pack()

            tk.Label(
                cell, text=filename, bg=DARK_BLUE, fg=TEXT_COLOUR,
                font=("Comic Sans MS", 8), wraplength=300
            ).pack()

        self.preview_window.title(f"Thumbnail Preview ({len(self.fileName_list)} selected)")


    # -------------- Auto Combine Methods ----------------------

    AUTO_SIMILARITY_THRESHOLD = 0.85  # DEFAULT minimum sprite silhouette overlap (0-1) to count as a recolour
    AUTO_ALPHA_CUTOFF = 128  # Pixels at least this opaque (0-255) count as part of the silhouette
    AUTO_MAX_GROUP_FILES = 8  # DEFAULT most files Auto Combine puts into one Multi before it starts the next
    # Limits for the two Auto Combine settings in the Help window - Anything outside these is refused with a warning
    # Edit these four to change what users are allowed to enter
    SETTING_SIMILARITY_MIN = 0.0
    SETTING_SIMILARITY_MAX = 1.0
    SETTING_MAX_GROUP_MIN = 2
    SETTING_MAX_GROUP_MAX = 25
    AUTO_FIRST_ID = 100  # First ID the Combine gives a file's chunks
    # Highest DGRP / SPR2 / PALT ID the Combine allows - One limit for every ID check in the Combine and the Append
    # Chunk IDs are unsigned 16-bit, but Number of Graphics and Base Graphic ID are SIGNED 16-bit (max 32767)
    # Number of Graphics must reach the highest ID, and Base Graphic ID takes the highest DGRP ID + 1 when it has no DGRP
    # 30000 leaves some wiggle room under 32767 - Do not raise it above 32766
    AUTO_MAX_CHUNKID = 30000
    MULTI_BHAV_NAME = b"Graphic Set Cycle - RCB"  # Only ever a BHAV name in files ReColbiner has made
    DYNINIT_BHAV_NAME = b"Turn On All Dynamic Sprites - RCB"  # Name of the injected Dynamic Init wrapper and its copies

    # Only these items must also match on function wiring
    # Matched anywhere inside any BHAV or GLOB name - Ignoring upper/lower case
    AUTO_WIRING_ITEMS = (b"PhoneGlobals", b"answer phone", b"I am a Sink", b"Wash Hands")

    # Auto Combine leaves these objects alone - Matched anywhere inside any BHAV name - Ignoring upper/lower case
    # Objects that already cycle through graphics themselves (not made by ReColbiner)
    # Objects sold from shops or carried by Sims which need their own individual OBJD left intact
    # Food items - Objects that make up part of a set for a buffet or food cart that are not purchasable
    # Controller and NPC items - Spawners and lot helpers that aren't placed in buy mode
    # Complex items - Too many moving parts or hardcoded GUIDs to combine safely
    AUTO_SKIP_MULTI_GRAPHIC = (b"change to next graphic", b"cycle graphic", b"random graphic", b"Winter function test", b"change for season")
    AUTO_SKIP_CONTROLLER = (b"main - controller", b"init - controller", b"bar controller")
    AUTO_SKIP_NPC = (b"main-npc", b"Create a servant", b"create me a", b"create dish washer npc", b"init traits", b"Clerk Idle", b"launch robot", b"DRAGON - Cry",  b"CT - Get Fame Type")
    AUTO_SKIP_FOOD_ITEMS = (b"held by person", b"dispose drink", b"Create Food in Hand")
    AUTO_SKIP_SHOP_ITEMS = (b"get from rack", b"get from counter", b"remove carry", b"put away", b"do gift", b"Init Pet Pen", b"Interaction - Buy", b"Opening Behavior", b"RentalShack")
    AUTO_SKIP_COMPLEX = (b"FunHouseGlobals", b"Execute - Metamorphosis", b"Execution - Mummy Trick", b"Move Ball", b"Interaction - Shoot Round")

    # Wording for the manual combine error - Slots into "'file.iff' <text>, and can't be combined."
    SKIP_REASON_TEXT = {
        "already combined": "was already made by ReColbiner",
        "multi object": "holds several separate objects",
        "multi graphic": "already has multiple graphics",
        "controller": "is a controller item that isn't in buy mode",
        "npc": "is an npc spawner or npc",
        "food": "is a food item",
        "shop": "is a shop or carry item",
        "complex": "has too many moving parts or hardcoded GUIDs",
    }

    # Short tags for the preview panel - One per SKIP_REASON_TEXT key
    SKIP_REASON_LABEL = {
        "already combined": "Combined",
        "multi object": "Multi Obj",
        "multi graphic": "Multi Gfx",
        "controller": "Controller",
        "npc": "NPC",
        "food": "Food",
        "shop": "Shop",
        "complex": "Complex",
    }

    @classmethod
    def Get_Match_Signature(cls, fileContents):
        """First pass check - the structure of one IFF, as a dict that two recolours should share exactly.
        Counts the DGRP chunks, and lists the BHAV names, BHAV lines and OBJD Sub Indexes (tile layout) sorted.
        BHAV lines have the GUID blanked, as each recolour has its own.
        Wiring lists which BHAVs the OBJD or OBJf hooks to Init, Main and the other functions.
        It separates objects with identical BHAVs, like Wall and Table Phones.
        Sorted because chunk order inside an IFF is arbitrary.
        'is_multi' flags files ReColbiner already made, which must never be used as a source.
        Raises ValueError if the chunk table is corrupt."""
        if bytes(fileContents[:8]) != b"IFF FILE":
            raise ValueError("Not a valid IFF file.")
        dgrp_count = 0
        bhav_names = []
        bhav_content = []
        glob_names = []
        sub_indexes = []
        master_ids = []
        bhav_shapes = {}  # BHAV ID -> opcode, True target and False target of every line
        function_trees = []  # (slot, check BHAV ID, action BHAV ID) of every function the object runs
        pos = 64  # Skip the IFF file header
        while pos < len(fileContents):
            if pos + 76 > len(fileContents):
                raise ValueError("File ends in the middle of a chunk header.")
            chunkType = bytes(fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
            if chunkSize <= 0:
                raise ValueError("File contains an invalid chunk size - it may be corrupted.")

            if chunkType == b"DGRP":
                dgrp_count += 1
            elif chunkType == b"BHAV":
                # Chunk name is a null padded string at chunk header offset 12
                bhav_name = bytes(fileContents[pos + 12:pos + 76]).split(b"\x00")[0]
                bhav_names.append(bhav_name)
                # Every copy runs the Main File's BHAVs, so the BHAV lines must match too
                # The GUID inside the lines that carry one is blanked, as each recolour has its own
                BHAV_body = bytearray(fileContents[pos + 76:pos + chunkSize])
                if BHAV_body[0:2] == b"\x03\x80":
                    body_start = 13
                    body_lines = int.from_bytes(BHAV_body[9:13], byteorder="little")
                else:
                    body_start = 12
                    body_lines = int.from_bytes(BHAV_body[2:4], byteorder="little")
                shape = []
                for line_pos in range(body_start, body_start + 12 * body_lines, 12):
                    if BHAV_body[line_pos:line_pos + 2] in (b"\x1f\x00", b"\x20\x00", b"\x2a\x00"):
                        BHAV_body[line_pos + 4:line_pos + 8] = b"\x00\x00\x00\x00"
                    # Shape keeps opcode and exits.
                    # Expression lines also keep what they change and how.
                    # Values are ignored.
                    line_shape = bytes(BHAV_body[line_pos:line_pos + 4])
                    if line_shape[0:2] == b"\x02\x00":
                        line_shape += bytes(
                            BHAV_body[line_pos + 4:line_pos + 6] + BHAV_body[line_pos + 9:line_pos + 11])
                    shape.append(line_shape)
                bhav_content.append((bhav_name, bytes(BHAV_body)))
                BHAV_id = int.from_bytes(fileContents[pos + 8:pos + 10], byteorder="big")
                bhav_shapes[BHAV_id] = tuple(shape)
            elif chunkType == b"OBJD" and chunkSize - 76 >= 24:
                sub_indexes.append(
                    int.from_bytes(fileContents[pos + 76 + 22:pos + 76 + 24], byteorder="little", signed=True)
                )
                master_ids.append(
                    int.from_bytes(fileContents[pos + 76 + 20:pos + 76 + 22], byteorder="little")
                )
                # OBJD only owns the functions when 120:122 is zero.
                # Otherwise they live in the OBJf.
                # Main 86 - Init 162 - Placement 164 - User Pickup 166 - Load 170 - User Placement 172 - Pickup 224
                chunk = fileContents[pos:pos + chunkSize]
                if chunk[120:122] == b"\x00\x00":
                    for offset in (86, 162, 164, 166, 170, 172, 224):
                        tree_id = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                        if tree_id:
                            function_trees.append((("OBJD", offset), 0, tree_id))
            elif chunkType == b"OBJf":
                # Entries start at 92 and are 4 bytes each.
                # Check tree first then action tree.
                # Slot 0 is Init and slot 1 is Main.
                chunk = fileContents[pos:pos + chunkSize]
                for offset in range(92, len(chunk) - 3, 4):
                    check_id = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                    tree_id = int.from_bytes(chunk[offset + 2:offset + 4], byteorder="little")
                    if check_id or tree_id:
                        function_trees.append((("OBJf", (offset - 92) // 4), check_id, tree_id))
            elif chunkType == b"GLOB":
                # GLOB name sits in the chunk body, not the header
                glob_names.append(bytes(fileContents[pos + 76:pos + chunkSize]).split(b"\x00")[0])

            pos += chunkSize

        # Master ID 0 means a standalone OBJD, so each one is its own object.
        # Tiles of one multi-tile object share one non-zero Master ID.
        object_count = master_ids.count(0) + len({m for m in master_ids if m != 0})

        # BHAVs in the file are compared by shape.
        # Global and Semi-Global BHAVs can't be read here.
        # Their IDs are compared instead.
        def describe(bhav_id):
            if bhav_id in bhav_shapes:
                return "local", bhav_shapes[bhav_id]
            return "external", bhav_id

        # Other items can safely run any Init from their shared BHAVs
        wiring = []
        item_names = [name.lower() for name in bhav_names + glob_names]
        if any(word.lower() in name for name in item_names for word in cls.AUTO_WIRING_ITEMS):
            wiring = [(slot, describe(check_id), describe(tree_id)) for slot, check_id, tree_id in function_trees]

        return {
            "dgrp": dgrp_count,
            "bhav_names": tuple(sorted(bhav_names)),
            "bhav_content": tuple(sorted(bhav_content)),
            "tiles": tuple(sorted(sub_indexes)),
            "wiring": tuple(sorted(wiring)),
            "is_multi": cls.MULTI_BHAV_NAME in bhav_names,
            "objects": object_count,
            "skip_names": tuple(bhav_names + glob_names),
        }

    @staticmethod
    def Signatures_Match(sig_a, sig_b):
        """True when two Get_Match_Signature results describe the same kind of object."""
        keys = ("dgrp", "bhav_names", "bhav_content", "tiles", "wiring")
        return all(sig_a[key] == sig_b[key] for key in keys)

    @staticmethod
    def Dynamic_Shapes_Match(main_shape: "tuple | None", file_shape: "tuple | None"):
        """True when a copy's dynamic sprites fit the Main File's, from two _get_sprite_shape results.
        Each file's Nth dynamic range is compared with the Main File's Nth range, like the Combine pairs them.
        A copy is fine if every flag it uses also exists in the Main File's range.
        A copy missing some of the Main File's flags is fine, those flags simply do nothing for it.
        A copy with extra flags, or extra ranges the Main File doesn't have, doesn't fit.
        Nothing is rejected if either side couldn't be read.
        Shared by the thumbnail tag and Auto Combine, so both always agree."""
        if main_shape is None or file_shape is None:
            return True

        for main_flags, file_flags in zip(main_shape, file_shape):
            if not set(file_flags) <= set(main_flags):
                return False

        # Ranges past the Main File's count have nothing to follow
        return not any(file_flags for file_flags in file_shape[len(main_shape):])

    @staticmethod
    def Get_Block_Need(fileContents):
        """Largest internal offset this file asks of the Combine's Block Width Scanner.
        That is the widest DGRP or SPR2 ID spread in the file, or its biggest chunk count if that is larger.
        Dynamic sprites add nothing extra.
        A copy that passes Dynamic_Shapes_Match never reaches past the Main File's own sprites."""
        ids = {b"DGRP": [], b"PALT": [], b"SPR2": []}
        pos = 64  # Skip the IFF file header
        while pos + 10 <= len(fileContents):
            chunkType = bytes(fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
            if chunkSize <= 0:
                break
            if chunkType in ids:
                ids[chunkType].append(int.from_bytes(fileContents[pos + 8:pos + 10], byteorder="big"))
            pos += chunkSize

        spans = [max(ids[kind]) - min(ids[kind]) for kind in (b"DGRP", b"SPR2") if ids[kind]]
        return max([len(chunk_ids) for chunk_ids in ids.values()] + spans)

    @staticmethod
    def Get_Block_Width(need: int):
        """Block width the Combine's Block Width Scanner settles on for a largest internal offset."""
        if need < 1:
            return 1
        divisor = 10 if need < 10 else 100 if need < 100 else 1000
        return (need // divisor + 1) * divisor

    @classmethod
    def Get_Skip_Reason(cls, sig):
        """Says why an object must never be combined, from a Get_Match_Signature result.
        Returns a key of SKIP_REASON_TEXT, or None for a plain recolour candidate.
        Shared by Auto Combine and MainFile_Copy so both always agree."""
        # Searches BHAV and GLOB names
        # Words are lowered too, so capitals in the word lists can't stop a match
        lowered = [name.lower() for name in sig["skip_names"]]

        def has_word(words):
            return any(word.lower() in name for name in lowered for word in words)

        if sig["objects"] > 1:
            return "multi object"
        if sig["is_multi"]:
            return "already combined"
        if has_word(cls.AUTO_SKIP_MULTI_GRAPHIC):
            return "multi graphic"
        if has_word(cls.AUTO_SKIP_CONTROLLER):
            return "controller"
        if has_word(cls.AUTO_SKIP_NPC):
            return "npc"
        if any(name.startswith(b"Eat ") for name in sig["skip_names"]):
            return "food"
        if has_word(cls.AUTO_SKIP_FOOD_ITEMS):
            return "food"
        if has_word(cls.AUTO_SKIP_SHOP_ITEMS):
            return "shop"
        if has_word(cls.AUTO_SKIP_COMPLEX):
            return "complex"
        return None

    def Get_Sprite_Mask(self, preview_img):
        """Second pass check - turns a preview picture into a black and white silhouette.
        Colour is thrown away on purpose, as recolours change every colour but keep the shape.
        Cropped to the visible pixels so position on the canvas doesn't matter.
        Returns a PIL 'L' image (255 = solid), or None if there is no usable picture."""
        if preview_img is None or Image is None:
            return None
        alpha = preview_img.convert("RGBA").getchannel("A")
        bbox = alpha.getbbox()
        if not bbox:
            return None
        cutoff = self.AUTO_ALPHA_CUTOFF
        return alpha.crop(bbox).point(lambda a: 255 if a >= cutoff else 0)

    @staticmethod
    def Get_Mask_Similarity(mask_a, mask_b):
        """Overlap of two silhouettes as a 0-1 score (intersection over union).
        1.0 is the identical shape, 0.0 is nothing in common.
        The masks are lined up by their top left corner, so a different size lowers the score instead of being hidden."""
        assert Image is not None and ImageChops is not None  # Masks only exist when Pillow does
        width = int(max(mask_a.width, mask_b.width))
        height = int(max(mask_a.height, mask_b.height))
        canvas_a = Image.new("L", (width, height), 0)
        canvas_b = Image.new("L", (width, height), 0)
        canvas_a.paste(mask_a, (0, 0))
        canvas_b.paste(mask_b, (0, 0))
        intersection = ImageChops.darker(canvas_a, canvas_b).histogram()[255]
        union = ImageChops.lighter(canvas_a, canvas_b).histogram()[255]
        return intersection / union if union else 0.0

    def _pump_ui(self):
        """Lets Tk redraw and keeps the window from freezing during a long scan.
        Returns False if the window was closed in the meantime, so the scan can stop."""
        try:
            self.root.update()
            return True
        except tk.TclError:
            return False

    def Auto_Combine(self):
        """Walks the whole selected folder, top to bottom, and combines every set of recolours it finds.
        Each file not yet used becomes a Main File in turn.
        The files after it are checked against it - structure, dynamic sprites, then sprite shape.
        A group stops growing at the Max Group Files setting (default AUTO_MAX_GROUP_FILES), or sooner if the ID limit leaves no room for another file.
        Files that didn't fit are picked up again as the scan reaches them.
        Matches are loaded into fileName_list / fileContents_list exactly as if they had been selected by hand.
        Then MainFile_Copy runs on them. Items with no recolours are left alone.
        Progress and problems go to the output panel."""
        if Image is None:
            self.append_output("Auto Combine needs Pillow to compare sprites - run: pip install pillow", is_error=True)
            return
        if not self.folder_files:
            self.append_output("No IFF files to scan - select a folder first.", is_error=True)
            return

        # Settings are read once, so editing the Help window mid-scan can't change the rules halfway through
        self.Commit_Similarity(warn=False)
        self.Commit_MaxGroup(warn=False)
        similarity_threshold = self.auto_similarity
        max_group_files = self.auto_max_group

        names = list(self.folder_files)  # Snapshot, so files this run saves into the folder are never rescanned
        self.append_output(
            f"Auto Combine Started - Similarity {similarity_threshold:g}. Max Per-Group {max_group_files}. "
            f"Scanning {len(names)} files..."
        )

        # ---- Pass 1: read every file once ----

        # Structure signature, dynamic sprite layout and the block width each file asks for
        signatures = {}  # filename -> signature dict, or None if the file can't be used
        dynamic_shapes = {}  # filename -> dynamic sprite layout from _get_sprite_shape
        block_needs: dict[str, int] = {}  # filename -> largest internal offset the file asks of the Block Width Scanner
        already_multi = 0
        files_unusable = 0  # Files that couldn't be read or parsed
        for name in names:
            if not self._pump_ui():
                return
            try:
                contents = self.Read_File_Contents(name)
                signatures[name] = self.Get_Match_Signature(contents)
                dynamic_shapes[name] = self._get_sprite_shape(contents)
                block_needs[name] = self.Get_Block_Need(contents)
            except OSError:
                self.append_output(f"Could not read: '{name}' - skipped.", is_error=True)
                signatures[name] = None
                files_unusable += 1
                continue
            except ValueError as e:
                self.append_output(f"'{name}' skipped: {e}", is_error=True)
                signatures[name] = None
                files_unusable += 1
                continue
            if signatures[name]["is_multi"]:
                already_multi += 1
                signatures[name] = None

        # ---- Skip objects that aren't plain recolour candidates ----

        # Food objects all carry BHAVs starting with "Eat " (Eat a Pizza Slice, Eat Regular Meal, ...).
        # Multi graphic objects not made by ReColbiner and shop items are spotted by words inside their BHAV names
        # Any file caught here is dropped from the scan, so it's never a Main File or a recolour
        skipped = {"multi object": 0, "multi graphic": 0, "controller": 0, "npc": 0, "food": 0, "shop": 0, "complex": 0}
        for name in names:
            sig = signatures[name]
            if sig is None:
                continue
            reason = self.Get_Skip_Reason(sig)
            if reason is None:
                continue
            signatures[name] = None
            skipped[reason] += 1

        if skipped["multi object"]:
            self.append_output(
                f"{skipped['multi object']} item(s) skipped - they hold several separate objects in one file."
            )
        if skipped["multi graphic"]:
            self.append_output(
                f"{skipped['multi graphic']} item(s) skipped - they already have multiple graphics "
                f"('cycle graphic' / 'random graphic' BHAV)."
            )
        if skipped["controller"]:
            self.append_output(f"{skipped['controller']} controller item(s) skipped - item not in buy mode")
        if skipped["npc"]:
            self.append_output(f"{skipped['npc']} npc item(s) skipped - item not in buy mode")
        if skipped["food"]:
            self.append_output(f"{skipped['food']} food item(s) skipped - they may spawn unique extra objects")
        if skipped["shop"]:
            self.append_output(
                f"{skipped['shop']} shop and carry item(s) skipped - they may spawn unique extra objects"
            )
        if skipped["complex"]:
            self.append_output(
                f"{skipped['complex']} item(s) skipped - too many moving parts or hardcoded GUIDs to combine."
            )
        files_unusable += sum(skipped.values())  # Keeps the "left alone" count in the summary correct

        # ---- Pass 2: build each group, then combine it ----

        masks = {}  # filename -> silhouette (None if no preview could be built)
        scanned = set()  # filenames whose preview this run put in _preview_cache
        processed = set()  # Main Files and anything combined under one - never revisited
        combined_names = set()  # Every file that ended up inside a saved Multi
        dynamic_skipped = {}  # filename -> Main File whose dynamic sprites it didn't fit
        bhav_skipped = {}  # filename -> Main File whose BHAV lines it didn't match
        no_preview = []
        groups_made = 0
        files_combined = 0
        groups_failed = 0
        files_failed = 0  # Main Files of groups that couldn't be written
        stop_scan = False  # Set when a save failure means every later group would fail too

        def get_mask(filename):
            if filename not in masks:
                preview_img = self._preview_cache.get(filename)
                if filename not in self._preview_cache:
                    try:
                        preview_img = self.Get_Preview_Image(self.Read_File_Contents(filename))
                    # noinspection PyBroadException - a malformed IFF just means "can't compare", never a crash
                    except Exception:
                        preview_img = None
                    # MainFile_Copy builds the catalogue thumbnail from this same cache, so it isn't decoded twice
                    self._preview_cache[filename] = preview_img
                    scanned.add(filename)
                masks[filename] = self.Get_Sprite_Mask(preview_img)
            return masks[filename]

        def room(widest_need: int):
            """Most files one Multi can hold when its widest member asks for this block width."""
            by_ids = (self.AUTO_MAX_CHUNKID - self.AUTO_FIRST_ID) // self.Get_Block_Width(widest_need)
            return min(max_group_files, by_ids)

        for position, main_name in enumerate(names):
            if main_name in processed or signatures[main_name] is None:
                continue
            processed.add(main_name)

            # Candidates - Later files with the same structure and dynamic sprites that fit the Main File's
            candidates = []
            for other in names[position + 1:]:
                if other in processed or signatures[other] is None:
                    continue
                if not self.Signatures_Match(signatures[main_name], signatures[other]):
                    if (signatures[main_name]["bhav_names"] == signatures[other]["bhav_names"]
                            and signatures[main_name]["bhav_content"] != signatures[other]["bhav_content"]):
                        bhav_skipped.setdefault(other, main_name)
                    continue
                if self.Dynamic_Shapes_Match(dynamic_shapes[main_name], dynamic_shapes[other]):
                    candidates.append(other)
                else:
                    dynamic_skipped.setdefault(other, main_name)
            if not candidates:
                continue

            # Group - Candidates are added in folder order while the group has room and the sprite shape matches
            if not self._pump_ui():
                return
            main_mask = get_mask(main_name)
            if main_mask is None:
                no_preview.append(main_name)
                continue

            group = [main_name]
            need = block_needs[main_name]  # Widest block any member needs, the Block Width Scanner's answer
            for other in candidates:
                if len(group) >= max_group_files:
                    break
                if len(group) + 1 > room(max(need, block_needs[other])):
                    continue  # This file would widen the blocks too far, a later file may still fit
                if not self._pump_ui():
                    return
                other_mask = get_mask(other)
                if other_mask is None:
                    no_preview.append(other)
                    continue
                if self.Get_Mask_Similarity(main_mask, other_mask) >= similarity_threshold:
                    group.append(other)
                    need = max(need, block_needs[other])
            if len(group) == 1:
                continue
            processed.update(group)

            # ---- Load the group into the lists and hand over to MainFile_Copy ----
            try:
                group_contents = [self.Read_File_Contents(name) for name in group]
            except OSError:
                self.append_output(f"Could not read a file in the group for '{main_name}' - group skipped.", is_error=True)
                groups_failed += 1
                files_failed += len(group)
                continue

            self.fileName_list = [main_name]
            self.fileContents_list = [group_contents[0]]
            self.update_main_file()  # Sets Main File, Catalogue Name and New File Name from the lone main file
            self.fileName_list.extend(group[1:])
            self.fileContents_list.extend(group_contents[1:])

            result = self.Run_Combine()
            if result is not None:
                groups_made += 1
                files_combined += len(group)
                combined_names.update(group)
                self.append_output(f"Auto Combined {len(group)} files (Main File: {main_name}) saved to: {result}")
            else:
                groups_failed += 1
                self.append_output(f"Auto Combine could not combine the group for '{main_name}'.", is_error=True)
                if self.combine_failed_on_save:
                    # Not about the files, so every later group would fail the same way
                    files_failed += len(group)
                    stop_scan = True
                    self.append_output("Auto Combine stopped - fix the save path and run it again.", is_error=True)
                else:
                    # Main File drops out, the rest get their chance as the scan reaches them
                    files_failed += 1
                    processed.difference_update(group[1:])

            # Done with this group - free its previews and lists
            for name in group:
                self._preview_cache.pop(name, None)
                scanned.discard(name)
            self.fileName_list = []
            self.fileContents_list = []

            if stop_scan:
                break

        # Anything this run decoded but never combined doesn't need to stay in memory
        for name in scanned:
            self._preview_cache.pop(name, None)

        # ---- Summary ----

        bhav_left_out = sorted(name for name in bhav_skipped if name not in combined_names)
        if bhav_left_out:
            self.append_output(
                "BHAVs differ from the Main File's, so these were left alone: "
                + ", ".join(f"{name} (Main File: {bhav_skipped[name]})" for name in bhav_left_out)
            )
        left_out = sorted(name for name in dynamic_skipped if name not in combined_names)
        if left_out:
            self.append_output(
                "Dynamic sprites differ too much from the Main File's, so these were left alone: "
                + ", ".join(f"{name} (Main File: {dynamic_skipped[name]})" for name in left_out)
            )
        if no_preview:
            self.append_output(
                "Sprites couldn't be compared, so these were left alone: " + ", ".join(sorted(set(no_preview)))
            )

        leftover = len(names) - files_combined - files_failed - already_multi - files_unusable
        summary = (
            f"Auto Combine finished - {groups_made} combined file(s) made from {files_combined} originals. "
            f"{leftover} file(s) had no recolours and were left alone."
        )
        if already_multi:
            summary += f" {already_multi} ReColbiner file(s) skipped."
        if groups_failed:
            summary += f" {groups_failed} group(s) failed - see errors above."
        self.append_output(summary)


    # -------------- Combine Files Method ----------------------

    def MainFile_Copy(self):

        # -------------- Main File Copy Variable ----------------------

        main_fileContents = self.fileContents_list[self.mainIdx]
        headerSize = 64
        chunkHeaderSize = 76
        max_chunkID = 30000
        pos = headerSize

        # Header version 2.0 does not require rsmp
        TS1_IFFheader = (
            "49 46 46 20 46 49 4C 45 20 32 2E 30 3A 54 59 50"
            "45 20 46 4F 4C 4C 4F 57 45 44 20 42 59 20 53 49"
            "5A 45 00 20 4A 41 4D 49 45 20 44 4F 4F 52 4E 42"
            "4F 53 20 26 20 4D 41 58 49 53 20 31 39 39 36 00"
        )

        Main_copiedContent = bytearray.fromhex(TS1_IFFheader.replace(" ", ""))

        modifiedChunk_Types = {b"BHAV", b"BMP_", b"CTSS", b"DGRP", b"SPR2", b"OBJD", b"OBJf", b"PALT", b"TTAB", b"rsmp"}

        # -------------- Injectable BHAV Chunks ----------------------

        # BHAV that starts from Attribute 8 (zero) instead of My Graphic
        # Iterates through graphics by a step of 1000 - Updated with Attribute 8
        BHAV_cycleHEX = (
            "42 48 41 56 00 00 01 78 1B BC 00 10 47 72 61 70"
            "68 69 63 20 53 65 74 20 43 79 63 6C 65 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 18 00"
            "16 00 04 00 05 00 00 00 02 00 01 FF 13 00 01 00"
            "00 02 06 07 02 00 02 FD 00 00 0B 00 00 05 0A 03"
            "02 00 03 FD 00 00 08 00 00 05 19 00 02 00 04 FD"
            "00 00 E8 03 00 03 19 07 02 00 05 06 00 00 04 00"
            "74 0E 19 15 02 00 06 FD 00 00 00 00 00 05 19 07"
            "02 00 07 12 41 00 00 00 00 00 15 07 02 00 08 FD"
            "01 00 00 00 00 05 19 19 02 00 09 FD 01 00 08 00"
            "00 04 19 00 02 00 0A FD 01 00 24 00 00 05 08 15"
            "02 00 0B FD 01 00 08 00 00 03 08 00 02 00 0C FD"
            "00 00 08 00 00 05 08 00 02 00 0D FD 02 00 00 00"
            "00 05 19 1B 02 00 0E FD 00 00 01 00 00 03 08 19"
            "02 00 0F FD 00 00 02 00 00 05 1B 19 02 00 10 FD"
            "00 00 01 00 00 04 08 19 02 00 11 FD 00 00 01 00"
            "00 03 08 07 02 00 0C 12 00 00 01 00 00 01 08 08"
            "02 00 13 FD 03 00 00 00 00 05 19 03 02 00 14 FD"
            "03 00 08 00 00 04 19 00 02 00 15 FD 00 00 00 00"
            "00 05 03 19 02 00 16 FD 00 00 03 00 00 03 03 19"
            "02 00 17 FD 08 00 00 00 00 05 00 19 07 00 FE FF"
            "00 00 00 00 00 05 00 00"
        )

        # BHAV to turn all dynamic sprites on for objects that have dynamic sprites
        BHAV_dynInitHEX = (
            "42 48 41 56 00 00 01 48 1B 58 00 10 54 75 72 6E"
            "20 4F 6E 20 41 6C 6C 20 44 79 6E 61 6D 69 63 20"
            "53 70 72 69 74 65 73 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 14 00"
            "00 00 04 00 00 00 00 00 02 00 01 FE 00 00 0B 00"
            "00 05 0A 03 02 00 02 FE 41 00 00 00 00 00 15 07"
            "02 00 03 FE 24 00 00 00 00 00 15 07 02 00 04 FE"
            "00 00 FB FF 00 05 19 07 02 00 05 FE 01 00 37 00"
            "00 05 19 07 02 00 06 FE 02 00 00 00 00 05 19 07"
            "02 00 07 FE 03 00 00 00 00 05 19 08 02 00 08 FE"
            "00 00 00 00 00 05 08 19 02 00 09 0A 00 00 00 00"
            "00 01 08 07 02 00 0A FE 00 00 00 00 00 05 08 07"
            "02 00 0B 0F 00 00 01 00 00 01 08 19 02 00 0C 0D"
            "00 00 02 00 00 02 08 19 02 00 0A FE 00 00 24 00"
            "00 03 08 15 02 00 0E FE 00 00 01 00 00 05 1B 07"
            "02 00 0A FE 00 00 01 00 00 03 08 07 02 00 10 FE"
            "00 00 E8 03 00 03 19 07 02 00 11 FE 01 00 E8 03"
            "00 03 19 07 02 00 12 FE 02 00 E8 03 00 03 19 07"
            "02 00 07 13 01 00 41 00 00 01 19 15 02 00 FE FE"
            "00 00 03 00 00 05 08 19"
        )

        # BHAV to ensure the My in My Graphic is referencing an object and not a Sim
        # True means the object is not a Sim - False means it is - Stack Object ID is put back on every path
        # The Attribute Retainers no longer call it - They do the same check internally - It is only written if needsObjectNotSim is set
        # 0: Local 0 := Stack Object ID - Nothing changed yet so a failure returns False
        # 1: Stack Object ID := Me - False goes to the restore
        # 2: OBJD[9] check - True (not a Sim) goes to line 3 - False (Sim) goes to line 4
        # 3: Stack Object ID := Local 0 - Returns True
        # 4: Stack Object ID := Local 0 - Returns False
        BHAV_objectNotSimHEX = (
            "42 48 41 56 00 00 00 94 1B 59 00 10 43 68 65 63"
            "6B 20 49 73 20 4F 62 6A 65 63 74 20 4E 6F 74 20"
            "53 69 6D 20 2D 20 52 43 42 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 05 00"
            "00 00 01 00 01 00 00 00 02 00 01 FF 00 00 00 00"
            "00 05 19 0A 02 00 02 04 00 00 0B 00 00 05 0A 03"
            "02 00 03 04 09 00 02 00 00 10 15 07 02 00 FE FE"
            "00 00 00 00 00 05 0A 19 02 00 FF FF 00 00 00 00"
            "00 05 0A 19"
        )

        # Attribute Retainers - Add, Strip and Refresh BHAVs that replace the inserted Attribute 8 lines - Default IDs 7002 to 7007
        # Attribute 8 is a placeholder updated with BHAV_Attribute by the BHAV Attribute Helper Updater
        # Sim check - OBJD[9] test on the Stack Object - Same test Check Is Object Not Sim uses - True means the object is not a Sim - Sims have no Attribute 8 so they are skipped
        # The My versions point Stack Object ID at Me for the Sim check then put it back - Local 0 holds the original Stack Object ID and every path ends on the restore line
        # The Stack versions test the Stack Object directly - No Local needed and Stack Object ID is never touched

        # 7002 Add My Attr - RCB
        # 0: Local 0 := Stack Object ID - Nothing changed yet so a failure returns True
        # 1: Stack Object ID := Me - False goes to the restore
        # 2: Sim check - False (Sim) goes to the restore
        # 3: My Graphic < My Attribute 8 - False skips the add
        # 4: My Graphic += My Attribute 8
        # 5: Stack Object ID := Local 0 - Always returns True
        BHAV_addMyAttrHEX = (
            "42 48 41 56 00 00 00 A0 1B 5A 00 10 41 64 64 20"
            "4D 79 20 41 74 74 72 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 01 00 01 00 00 00 02 00 01 FE 00 00 00 00"
            "00 05 19 0A 02 00 02 05 00 00 0B 00 00 05 0A 03"
            "02 00 03 05 09 00 02 00 00 10 15 07 02 00 04 05"
            "00 00 08 00 00 01 03 00 02 00 05 05 00 00 08 00"
            "00 03 03 00 02 00 FE FE 00 00 00 00 00 05 0A 19"
        )

        # 7003 Add Stack Attr - RCB
        # 0: Sim check on the Stack Object - False (Sim) returns True
        # 1: Stack Graphic < Stack Attribute 8 - False returns True
        # 2: Stack Graphic += Stack Attribute 8
        BHAV_addStackAttrHEX = (
            "42 48 41 56 00 00 00 7C 1B 5B 00 10 41 64 64 20"
            "53 74 61 63 6B 20 41 74 74 72 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 03 00"
            "00 00 00 00 01 00 00 00 02 00 01 FE 09 00 02 00"
            "00 10 15 07 02 00 02 FE 00 00 08 00 00 01 04 01"
            "02 00 FE FE 00 00 08 00 00 03 04 01"
        )

        # 7004 Strip My Attr - RCB
        # 0-2: Same save, set to Me and Sim check as Add My Attr
        # 3: My Graphic < My Attribute 8 - True skips the subtract (already plain)
        # 4: My Graphic -= My Attribute 8
        # 5: Stack Object ID := Local 0 - Always returns True
        BHAV_stripMyAttrHEX = (
            "42 48 41 56 00 00 00 A0 1B 5C 00 10 53 74 72 69"
            "70 20 4D 79 20 41 74 74 72 20 2D 20 52 43 42 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 01 00 01 00 00 00 02 00 01 FE 00 00 00 00"
            "00 05 19 0A 02 00 02 05 00 00 0B 00 00 05 0A 03"
            "02 00 03 05 09 00 02 00 00 10 15 07 02 00 05 04"
            "00 00 08 00 00 01 03 00 02 00 05 05 00 00 08 00"
            "00 04 03 00 02 00 FE FE 00 00 00 00 00 05 0A 19"
        )

        # 7005 Strip Stack Attr - RCB
        # 0: Sim check on the Stack Object - False (Sim) returns True
        # 1: Stack Graphic < Stack Attribute 8 - True returns True (already plain)
        # 2: Stack Graphic -= Stack Attribute 8
        BHAV_stripStackAttrHEX = (
            "42 48 41 56 00 00 00 7C 1B 5D 00 10 53 74 72 69"
            "70 20 53 74 61 63 6B 20 41 74 74 72 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 03 00"
            "00 00 00 00 01 00 00 00 02 00 01 FE 09 00 02 00"
            "00 10 15 07 02 00 FE 02 00 00 08 00 00 01 04 01"
            "02 00 FE FE 00 00 08 00 00 04 04 01"
        )

        # 7006 Refresh (retain my graphic) - RCB
        # 0-4: Same save, set to Me, Sim check and add as Add My Attr - Every False path goes to the restore, a failure on line 0 goes straight to the Refresh
        # 5: Stack Object ID := Local 0
        # 6: Refresh My - Runs for Sims too, only the add is skipped for them
        BHAV_refreshMyHEX = (
            "42 48 41 56 00 00 00 AC 1B 5E 00 10 52 65 66 72"
            "65 73 68 20 28 72 65 74 61 69 6E 20 6D 79 20 67"
            "72 61 70 68 69 63 29 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 07 00"
            "00 00 01 00 01 00 00 00 02 00 01 06 00 00 00 00"
            "00 05 19 0A 02 00 02 05 00 00 0B 00 00 05 0A 03"
            "02 00 03 05 09 00 02 00 00 10 15 07 02 00 04 05"
            "00 00 08 00 00 01 03 00 02 00 05 05 00 00 08 00"
            "00 03 03 00 02 00 06 06 00 00 00 00 00 05 0A 19"
            "07 00 FE FE 00 00 00 00 00 00 00 00"
        )

        # 7007 Refresh (retain stack graphic) - RCB
        # 0: Sim check on the Stack Object - False (Sim) skips the add but still Refreshes (line 3)
        # 1: Stack Graphic < Stack Attribute 8 - False skips the add
        # 2: Stack Graphic += Stack Attribute 8
        # 3: Refresh Stack
        BHAV_refreshStackHEX = (
            "42 48 41 56 00 00 00 88 1B 5F 00 10 52 65 66 72"
            "65 73 68 20 28 72 65 74 61 69 6E 20 73 74 61 63"
            "6B 20 67 72 61 70 68 69 63 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 04 00"
            "00 00 00 00 01 00 00 00 02 00 01 03 09 00 02 00"
            "00 10 15 07 02 00 02 03 00 00 08 00 00 01 04 01"
            "02 00 03 FE 00 00 08 00 00 03 04 01 07 00 FE FE"
            "01 00 00 00 00 00 00 00"
        )

        # Private copies of the Globals that set a graphic or a dynamic sprite flag - Pre-edited so calls to them need no inserted lines
        # Attribute 8 is already added inside each copy - Attribute lines are written as 8 and updated with BHAV_Attribute by the Private Global Updater
        # BHAV IDs are placeholders and updated by the Private Global Allocator - Only the Globals the Main File calls are written
        # 277 does not add Attribute 8 itself - It calls the private 260 for every tile so each tile adds its own Attribute 8

        # 256 Set My Graphic - Default ID 7256
        # 0: Calls Priv Check Not Person - True adds Attribute 8 False skips it (Me is a Sim and has no Attribute 8)
        # 1: Param 0 += My Attribute 8
        # 2-3: Original Compare and Assign lines
        # 4: Original Refresh My
        BHAV_privSetMyGraphicHEX = (
            "42 48 41 56 00 00 00 A0 1C 58 00 10 73 65 74 20"
            "67 72 61 70 68 69 63 20 28 4D 6F 64 69 66 69 65"
            "64 20 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 01 00 00 00 00 00 00 5C 1B 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 03 00 00 00 00 FE 02 03 09"
            "5A 1B FE FD FF FF FF FF FF FF FF FF 02 00 04 FD"
            "00 00 00 00 FE 05 03 09 5A 1B 05 FD FF FF FF FF"
            "FF FF FF FF 5E 1B FE FD FF FF FF FF FF FF FF FF"
        )

        # 260 Set Stack Graphic - Default ID 7260
        # 0: Param 0 += Stack Attribute 8
        # 1-2: Original Compare and Assign lines
        # 3: Original Refresh Stack
        BHAV_privSetStackGraphicHEX = (
            "42 48 41 56 00 00 00 A0 1C 5C 00 10 73 65 74 20"
            "6F 62 6A 65 63 74 20 67 72 61 70 68 69 63 20 28"
            "4D 6F 64 69 66 69 65 64 20 47 6C 6F 62 29 20 2D"
            "20 52 43 42 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 01 00 00 00 00 00 00 5D 1B 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 03 00 00 00 00 FE 02 04 09"
            "5B 1B FE FD FF FF FF FF FF FF FF FF 02 00 04 FD"
            "00 00 00 00 FE 05 04 09 5B 1B 05 FD FF FF FF FF"
            "FF FF FF FF 5F 1B FE FD FF FF FF FF FF FF FF FF"
        )

        # 277 Set Multi-Tile Graphic - Default ID 7277
        # Original lines - Line 2 calls the private 260 (Default ID 7260) and is updated by the Private Global Updater
        BHAV_privSetMultiGraphicHEX = (
            "42 48 41 56 00 00 00 94 1C 6D 00 10 73 65 74 20"
            "6D 75 6C 74 69 2D 6F 62 6A 65 63 74 20 67 72 61"
            "70 68 69 63 20 28 4D 6F 64 69 66 69 65 64 20 47"
            "6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 05 00"
            "00 01 01 00 01 00 00 00 02 00 01 FD 00 00 00 00"
            "00 05 19 0A 02 00 02 FD 00 00 00 00 00 05 08 09"
            "5C 1C 03 FD FF FF FF FF FF FF FF FF 1F 00 04 FD"
            "0A 00 00 00 03 00 00 00 02 00 FE 01 00 00 00 00"
            "00 02 19 0A"
        )

        # 308 Set Sprite Flag - Default ID 7308
        # 0: Original Temp 0 := Param 0
        # 1: Temp 0 += Stack Attribute 8 - Temp 0 is the flag index
        # 2-3: Original Compare and Assign lines
        # 4-5: Stack Graphic < Stack Attribute 8 then Stack Graphic += Stack Attribute 8
        # 6: Original Refresh Stack
        # 7: Temp 0 := Param 0 - Puts Temp 0 back to the plain flag number for the calling BHAV
        # Lines 2 and 6 point at 7 instead of returning True
        BHAV_privSetSpriteFlagHEX = (
            "42 48 41 56 00 00 00 AC 1C 8C 00 10 73 65 74 20"
            "73 70 72 69 74 65 20 76 69 73 69 62 69 6C 69 74"
            "79 20 28 4D 6F 64 69 66 69 65 64 20 47 6C 6F 62"
            "29 20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 07 00"
            "00 02 00 00 00 00 00 00 02 00 01 FD 00 00 00 00"
            "00 05 08 09 02 00 02 FD 00 00 08 00 00 03 08 01"
            "02 00 03 04 00 00 01 00 00 02 1B 09 02 00 FE FD"
            "00 00 08 00 00 04 08 01 02 00 05 FD 00 00 01 00"
            "00 05 1B 09 02 00 06 FD 00 00 08 00 00 04 08 01"
            "5F 1B FE FD FF FF FF FF FF FF FF FF"
        )

        # 429 Turn Off All Dyn Sprites - Default ID 7429
        # Original 429 clears flags 0 to Number of Dynamic Sprites - 1 with no Attribute 8 offset, which would also switch off the static sprites of every later set
        # OBJD[0x24] is Daily Depreciation - the Multi keeps the ORIGINAL Number of Dynamic Sprites there
        # OBJD[0x41] is Number of Dynamic Sprites - the Multi sets it to Number of Graphics (sets x block width)
        # 0-1: Return True if the original had no dynamic sprites or the OBJD has no flag count
        # 2-4: Local 0 := 0 (first flag of the set), Temp 0 := Local 0, Local 1 := 0
        # 5-8: Stack Dynamic Sprite Flag [Temp 0] := 0, Temp 0 += 1, Local 1 += 1 - Repeats until Local 1 reaches the original dynamic count
        # 9-10: Local 0 += Block Width (patched by the Private Global Updater) - Next set while Local 0 < Number of Graphics
        # 11-12: Stack Graphic < Stack Attribute 8 then Stack Graphic += Stack Attribute 8
        # 13: Original Refresh Stack
        BHAV_privTurnOffDynSpritesHEX = (
            "42 48 41 56 00 00 00 F4 1D 05 00 10 54 75 72 6E"
            "20 4F 66 66 20 41 6C 6C 20 44 79 6E 20 53 70 72"
            "69 74 65 73 20 2D 20 31 2E 35 20 28 4D 6F 64 69"
            "66 69 65 64 20 47 6C 6F 62 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0D 00"
            "00 00 03 00 01 00 00 00 02 00 01 FE 41 00 00 00"
            "00 00 15 07 02 00 02 FE 24 00 00 00 00 00 15 07"
            "02 00 03 FD 00 00 00 00 00 05 19 08 02 00 04 FD"
            "01 00 00 00 00 05 19 07 02 00 05 FD 02 00 00 00"
            "00 05 19 07 02 00 06 FD 00 00 01 00 00 05 08 19"
            "02 00 07 FD 00 00 00 00 00 05 1B 07 02 00 08 FD"
            "00 00 01 00 00 03 08 07 02 00 06 09 02 00 24 00"
            "00 0B 19 15 02 00 0A FD 01 00 E8 03 00 03 19 07"
            "02 00 04 0B 01 00 41 00 00 01 19 15 02 00 0C FD"
            "00 00 00 00 00 05 08 19 5F 1B FE FD FF FF FF FF"
            "FF FF FF FF"
        )

        # 432 Set Multi-Tile Sprite Flag - Default ID 7432
        # Original lines 0, 2, 3, 4, 5
        # 1: Changes compare objects number of dynamic sprites to daily depreciation where true number stored
        # 6: Temp 0 += Stack Attribute 8 - Runs once per tile after Temp 0 := Param 0
        # 7-8: Stack Graphic < Stack Attribute 8 then Stack Graphic += Stack Attribute 8
        # 9: Original Refresh Stack - Feeds into the original Set to Next line
        # 10: Temp 0 := Param 0 - Puts Temp 0 back to the plain flag number for the calling BHAV
        # Lines 2 (false) and 3 (true) point at 10 instead of returning True
        BHAV_privSetMultiSpriteHEX = (
            "42 48 41 56 00 00 00 C4 1D 08 00 10 53 65 74 20"
            "4D 75 6C 74 69 2D 54 69 6C 65 20 44 79 6E 20 53"
            "70 72 69 74 65 20 2D 20 31 2E 35 20 28 4D 6F 64"
            "69 66 69 65 64 20 47 6C 6F 62 29 20 2D 20 52 43"
            "42 00 00 00 00 00 00 00 00 00 00 00 02 80 09 00"
            "00 02 01 00 02 00 00 00 02 00 01 FD 00 00 00 00"
            "00 05 19 0A 02 00 02 07 24 00 00 00 00 00 15 09"
            "02 00 03 FD 00 00 00 00 00 05 08 09 02 00 04 FD"
            "00 00 08 00 00 03 08 01 02 00 05 FD 00 00 01 00"
            "00 05 1B 09 02 00 06 FD 00 00 08 00 00 04 08 01"
            "5F 1B 07 FD FF FF FF FF FF FF FF FF 1F 00 08 FE"
            "00 00 00 00 83 0A 00 00 02 00 FE 01 00 00 00 00"
            "00 02 0A 19"
        )

        # Light Semi-Global functions copied from core game Globals - IDs are the original semi-global ID minus 2000
        BHAV_lightInitStreetLampsHEX = (
            "42 48 41 56 00 00 00 F4 18 30 00 10 69 6E 69 74"
            "20 2D 20 53 74 72 65 65 74 20 4C 61 6D 70 73 20"
            "28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47"
            "6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0D 00"
            "00 02 00 00 02 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 96 00 00 05 03 07"
            "02 00 01 FD 1C 00 00 00 FF 05 03 07 02 00 04 FD"
            "28 00 0B 00 00 09 03 07 02 00 05 FD 10 00 01 00"
            "00 05 03 07 02 00 06 FD 28 00 08 00 FF 09 03 07"
            "02 00 07 FD 28 00 06 00 FF 0A 03 07 02 00 09 FD"
            "1E 00 01 00 00 05 03 07 07 00 0A FD 00 00 02 00"
            "00 00 00 00 02 00 08 FD 07 00 00 00 00 05 03 09"
            "02 00 0B FD 01 00 00 00 00 05 00 09 02 00 0C FD"
            "02 00 01 00 00 05 00 09 02 00 FE FD 00 00 00 00"
            "00 05 00 07"
        )

        BHAV_lightInitFloorHEX = (
            "42 48 41 56 00 00 00 D0 18 31 00 10 69 6E 69 74"
            "20 2D 20 46 6C 6F 6F 72 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0A 00"
            "00 02 00 00 02 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 96 00 00 05 03 07"
            "02 00 01 FD 1C 00 00 00 FF 05 03 07 02 00 04 FD"
            "28 00 0B 00 00 09 03 07 02 00 05 FD 10 00 01 00"
            "00 05 03 07 02 00 06 FD 01 00 00 00 00 05 00 09"
            "02 00 07 FD 02 00 01 00 00 05 00 09 02 00 09 FD"
            "00 00 00 00 00 05 00 07 07 00 FE FD 00 00 02 00"
            "00 00 00 00 02 00 08 FD 07 00 00 00 00 05 03 09"
        )

        BHAV_lightInitTableHEX = (
            "42 48 41 56 00 00 01 30 18 32 00 10 69 6E 69 74"
            "20 2D 20 54 61 62 6C 65 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 12 00"
            "00 02 00 00 05 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 05 00 00 05 03 07"
            "02 00 01 FD 1C 00 00 00 FF 05 03 07 02 00 04 FD"
            "28 00 0B 00 00 09 03 07 02 00 05 FD 10 00 01 00"
            "00 05 03 07 02 00 06 FD 04 00 84 40 00 0A 03 1A"
            "02 00 07 FD 04 00 83 40 00 09 03 1A 02 00 08 FD"
            "04 00 82 40 00 09 03 1A 02 00 09 FD 01 00 00 00"
            "00 05 00 09 02 00 0A FD 02 00 01 00 00 05 00 09"
            "02 00 0B FD 03 00 00 00 00 05 00 07 02 00 0C FD"
            "00 00 00 00 00 05 00 07 02 00 0D FD 04 00 88 40"
            "00 09 03 1A 02 00 0F FD 04 00 81 40 00 09 03 1A"
            "07 00 10 FD 00 00 02 00 00 00 00 00 02 00 0E FD"
            "07 00 00 00 00 05 03 09 02 00 11 FD 04 00 89 40"
            "00 09 03 1A 02 00 FE FD 08 00 0E 00 00 09 03 07"
        )

        BHAV_lightInitWallHEX = (
            "42 48 41 56 00 00 01 0C 18 33 00 10 69 6E 69 74"
            "20 2D 20 57 61 6C 6C 20 28 4D 6F 64 69 66 69 65"
            "64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0F 00"
            "00 02 00 00 01 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 96 00 00 05 03 07"
            "02 00 01 FD 1C 00 00 00 FF 05 03 07 02 00 04 FD"
            "28 00 0B 00 00 09 03 07 02 00 05 FD 10 00 01 00"
            "00 05 03 07 02 00 06 FD 01 00 00 00 00 05 00 09"
            "02 00 07 FD 02 00 01 00 00 05 00 09 02 00 08 FD"
            "04 00 00 00 00 05 00 07 02 00 09 FD 1E 00 00 00"
            "00 05 03 07 02 00 0A FD 0D 00 03 00 FF 09 03 07"
            "02 00 0B FD 08 00 03 00 FF 09 03 07 02 00 0C FD"
            "3F 00 02 00 00 05 03 07 02 00 0E FD 2A 00 0A 00"
            "00 09 03 07 07 00 FE FD 00 00 02 00 00 00 00 00"
            "02 00 0D FD 07 00 00 00 00 05 03 09"
        )

        BHAV_lightMainNonAnimateHEX = (
            "42 48 41 56 00 00 00 94 18 35 00 10 6D 61 69 6E"
            "20 2D 20 6E 6F 6E 20 2D 20 61 6E 69 6D 61 74 65"
            "64 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 05 00"
            "00 00 00 00 02 00 00 00 02 00 01 FD 00 00 0B 00"
            "00 05 0A 03 18 01 02 FD 96 00 00 00 00 00 00 00"
            "2D 01 04 03 FF FF FF FF FF FF FF FF 06 20 01 FD"
            "FF FF FF FF FF FF FF FF 08 20 01 FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_lightAutoOnInsideHEX = (
            "42 48 41 56 00 00 01 30 18 36 00 10 64 6F 20 61"
            "75 74 6F 20 6F 6E 20 66 6F 72 20 69 6E 73 69 64"
            "65 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 12 00"
            "00 00 01 00 0E 00 00 00 41 01 01 10 FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 00 00 00 00 00 05 19 07"
            "02 00 08 0A 00 00 00 00 00 02 00 07 02 00 04 FD"
            "00 00 00 00 00 05 0A 07 1F 00 05 0C 00 00 00 00"
            "81 0A 00 00 02 00 11 04 1D 00 1D 00 00 02 03 04"
            "02 00 04 07 0B 00 00 00 00 01 0F 07 02 00 0C FD"
            "00 00 01 00 00 03 19 07 02 00 FE 09 00 00 01 00"
            "00 01 19 07 02 00 0F FD 00 00 01 00 00 05 00 07"
            "02 00 0B FE 00 00 01 00 00 01 19 07 02 00 0F FD"
            "00 00 00 00 00 05 00 07 02 00 02 FD 00 00 0B 00"
            "00 05 0A 03 20 00 04 0E 8A 7D 85 C7 00 00 0A 00"
            "02 00 04 06 44 00 01 00 00 02 13 07 07 20 FE FD"
            "FF FF FF FF FF FF FF FF 02 00 FE 09 00 00 01 00"
            "00 02 00 07 02 00 0D 04 41 00 02 00 00 01 13 07"
        )

        BHAV_lightSetGraphicHEX = (
            "42 48 41 56 00 00 00 A0 18 37 00 10 73 65 74 20"
            "67 72 61 70 68 69 63 20 61 6E 64 20 6C 69 67 68"
            "74 69 6E 67 20 66 6F 72 20 6F 6E 2F 6F 66 66 20"
            "28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47"
            "6C 6F 62 29 20 2D 20 52 43 42 00 00 02 80 06 00"
            "00 00 00 00 02 00 00 00 02 00 01 02 00 00 01 00"
            "00 02 00 07 04 01 05 FD 01 00 00 00 00 00 00 00"
            "04 01 04 FD 00 00 00 00 00 00 00 00 13 01 FE FD"
            "FF FF FF FF FF FF FF FF 13 01 FE FD 00 00 00 00"
            "00 00 00 00 02 00 03 FD 00 00 02 00 00 05 08 00"
        )

        BHAV_lightAutoOnOutsideHEX = (
            "42 48 41 56 00 00 00 B8 18 38 00 10 64 6F 20 61"
            "75 74 6F 20 6F 6E 20 66 6F 72 20 6F 75 74 73 69"
            "64 65 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D"
            "69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 08 00"
            "00 00 00 00 14 00 00 00 02 00 01 02 00 00 00 00"
            "FF 02 00 07 02 00 04 07 00 00 11 00 FF 00 06 07"
            "02 00 03 FE 00 00 03 00 FF 0E 06 07 02 00 05 FE"
            "00 00 11 00 FF 01 06 07 02 00 06 FD 00 00 01 00"
            "00 05 00 07 02 00 06 FD 00 00 00 00 00 05 00 07"
            "07 20 FE FD FF FF FF FF FF FF FF FF 02 00 04 FE"
            "00 00 03 00 FF 01 06 07"
        )

        BHAV_lightUserPlaceHEX = (
            "42 48 41 56 00 00 00 A0 18 39 00 10 75 73 65 72"
            "20 70 6C 61 63 65 20 66 75 6E 63 74 69 6F 6E 20"
            "28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47"
            "6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 00 00 04 00 00 00 02 00 01 FD 00 00 0B 00"
            "00 05 0A 03 31 00 05 FD 00 00 00 00 00 00 00 00"
            "2D 01 04 03 FF FF FF FF FF FF FF FF 06 20 FE FD"
            "FF FF FF FF FF FF FF FF 08 20 FE FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 00 00 00 05 00 07"
        )

        BHAV_lightInitCeilingHEX = (
            "42 48 41 56 00 00 01 0C 18 3A 00 10 69 6E 69 74"
            "20 2D 20 63 65 69 6C 69 6E 67 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0F 00"
            "00 02 00 00 03 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 96 00 00 05 03 07"
            "02 00 01 FD 1C 00 00 00 FF 05 03 07 02 00 04 FD"
            "28 00 0B 00 00 09 03 07 02 00 05 FD 10 00 01 00"
            "00 05 03 07 02 00 06 FD 01 00 00 00 00 05 00 09"
            "02 00 07 FD 02 00 01 00 00 05 00 09 02 00 09 FD"
            "00 00 00 00 00 05 00 07 07 00 0A FD 00 00 02 00"
            "00 00 00 00 02 00 08 FD 07 00 00 00 00 05 03 09"
            "02 00 0B FD 08 00 03 00 FF 09 03 07 02 00 0C FD"
            "1E 00 02 00 00 05 03 07 02 00 0D FD 2A 00 02 00"
            "00 0A 03 07 02 00 0E FD 2A 00 03 00 00 0A 03 07"
            "02 00 FE FD 2A 00 09 00 00 0A 03 07"
        )

        BHAV_lightMainAnimateHEX = (
            "42 48 41 56 00 00 00 F4 18 3B 00 10 6D 61 69 6E"
            "20 2D 20 61 6E 69 6D 61 74 65 64 20 28 4D 6F 64"
            "69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29"
            "20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0D 00"
            "00 02 00 00 03 00 00 00 02 00 05 FD 00 00 0B 00"
            "00 05 0A 03 18 01 0C FD FF FF FF FF FF FF FF FF"
            "2D 01 04 03 FF FF FF FF FF FF FF FF 06 20 06 FD"
            "FF FF FF FF FF FF FF FF 08 20 06 FD FF FF FF FF"
            "FF FF FF FF 02 00 06 FD 03 00 00 00 00 05 00 07"
            "02 00 01 FD 00 00 01 00 00 05 08 09 02 00 09 08"
            "03 00 00 00 00 0B 00 09 02 00 09 FD 03 00 00 00"
            "00 05 00 07 02 00 0A FD 00 00 03 00 00 05 08 00"
            "02 00 0B FD 00 00 01 00 00 03 08 07 04 01 02 FD"
            "FF FF FF FF FF FF FF FF 02 00 02 07 00 00 00 00"
            "00 02 00 07"
        )

        # Counter semi-global BHAVs - Copied from CounterGlobals - IDs are the original semi-global ID minus 2000
        # Main (8224) calls Update Just Me (8195) - Dynamic Update (8196) is the OBJf User Placement tree
        # Set Adj, Tweak Prepare Begin and Surface Function compare the graphic - The compare needs the Set offset
        # Prepare Core, Prepare Function, Prepare Loop and Serving Surface Function call them
        BHAV_counterSetAdjHEX = (
            "42 48 41 56 00 00 03 B8 18 32 00 10 73 65 74 20"
            "61 64 6A 20 28 4D 6F 64 69 66 69 65 64 20 53 65"
            "6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 48 00"
            "00 00 05 00 26 00 00 00 02 00 01 FD 00 00 0B 00"
            "00 05 19 03 02 00 02 FD 05 00 00 00 00 05 00 07"
            "02 00 26 FD 00 00 00 00 00 05 0A 07 0B 00 04 FD"
            "00 00 01 03 0B 00 00 00 02 00 2A 26 00 00 01 00"
            "00 02 08 07 0C 00 22 FD 01 00 19 00 01 03 0B 00"
            "02 00 45 FD 05 00 01 00 00 09 00 19 02 00 06 FD"
            "01 00 01 00 00 03 19 07 02 00 09 11 01 00 80 20"
            "00 02 03 1A 02 00 0D 0A 01 00 80 20 00 02 19 1A"
            "02 00 0E 0B 01 00 82 20 00 02 19 1A 02 00 10 0C"
            "01 00 84 20 00 02 19 1A 02 00 0F 20 01 00 86 20"
            "00 02 19 1A 02 00 20 FD 04 00 02 21 00 05 19 1A"
            "02 00 20 FD 04 00 01 21 00 05 19 1A 02 00 20 FD"
            "04 00 00 21 00 05 19 1A 02 00 20 FD 04 00 03 21"
            "00 05 19 1A 02 00 12 16 01 00 82 20 00 02 03 1A"
            "02 00 0F 13 01 00 80 20 00 02 19 1A 02 00 0D 14"
            "01 00 82 20 00 02 19 1A 02 00 0E 15 01 00 84 20"
            "00 02 19 1A 02 00 10 20 01 00 86 20 00 02 19 1A"
            "02 00 17 1B 01 00 84 20 00 02 03 1A 02 00 10 18"
            "01 00 80 20 00 02 19 1A 02 00 0F 19 01 00 82 20"
            "00 02 19 1A 02 00 0D 1A 01 00 84 20 00 02 19 1A"
            "02 00 0E 20 01 00 86 20 00 02 19 1A 02 00 1C 20"
            "01 00 86 20 00 02 03 1A 02 00 0E 1D 01 00 80 20"
            "00 02 19 1A 02 00 10 1E 01 00 82 20 00 02 19 1A"
            "02 00 0F 1F 01 00 84 20 00 02 19 1A 02 00 0D 20"
            "01 00 86 20 00 02 19 1A 02 00 26 07 05 00 04 00"
            "00 08 03 19 02 00 08 FD 04 00 00 00 00 05 19 07"
            "02 00 21 24 01 00 80 20 00 02 19 1A 02 00 21 25"
            "01 00 84 20 00 02 19 1A 02 00 21 23 01 00 82 20"
            "00 02 19 1A 02 00 21 28 01 00 86 20 00 02 19 1A"
            "1F 00 03 FE 00 00 00 00 89 0A 00 00 02 00 35 FD"
            "02 00 00 00 00 05 19 0A 1F 00 29 26 00 00 00 00"
            "88 0A 00 00 02 00 26 35 02 00 00 00 00 02 19 0A"
            "02 00 27 26 1D 00 1D 00 00 02 03 04 02 00 26 FD"
            "01 00 01 00 00 05 04 03 02 00 32 34 01 00 86 20"
            "00 02 19 1A 02 00 30 2E 01 00 80 20 00 02 19 1A"
            "02 00 31 2F 01 00 82 20 00 02 19 1A 02 00 33 2C"
            "01 00 84 20 00 02 19 1A 02 00 20 FD 04 00 00 21"
            "00 05 19 1A 02 00 20 FD 04 00 01 21 00 05 19 1A"
            "02 00 20 FD 04 00 03 21 00 05 19 1A 02 00 20 FD"
            "04 00 02 21 00 05 19 1A 02 00 20 FD 04 00 00 00"
            "00 05 19 07 02 00 05 36 3B 00 12 43 00 02 04 1A"
            "02 00 05 46 3B 00 19 43 00 02 04 1A 02 00 2B 38"
            "04 00 00 21 00 02 19 1A 02 00 2B 26 04 00 01 21"
            "00 02 19 1A 02 00 26 37 00 00 01 00 00 02 04 07"
            "02 00 3B 42 00 00 01 00 00 02 03 07 02 00 3C 3F"
            "04 00 02 21 00 02 19 1A 02 00 3D FD 01 00 01 00"
            "00 05 04 03 02 00 3E FD 01 00 02 00 00 03 04 07"
            "02 00 FD FD 01 00 08 00 00 0C 04 07 02 00 40 FD"
            "04 00 01 21 00 02 19 1A 02 00 FD FD 01 00 01 00"
            "00 05 04 03 02 00 FD 3A 00 00 01 00 00 02 04 07"
            "02 00 44 43 04 00 00 21 00 02 19 1A 02 00 44 FD"
            "04 00 01 21 00 02 19 1A 02 00 FD FD 01 00 01 00"
            "00 05 04 03 02 00 26 47 3B 00 19 43 00 02 04 1A"
            "02 00 05 28 3B 00 2D 43 00 02 04 1A 02 00 26 39"
            "3B 00 2D 43 00 02 04 1A"
        )

        BHAV_counterUpdateJustMeHEX = (
            "42 48 41 56 00 00 02 44 18 33 00 10 75 70 64 61"
            "74 65 20 6A 75 73 74 20 6D 65 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 29 00"
            "00 00 00 00 06 00 00 00 02 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "07 00 FE FD 00 00 00 00 00 00 00 00 02 00 01 04"
            "05 00 00 00 00 02 00 07 02 00 05 06 05 00 01 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 07 08 05 00 04 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 09 0A 05 00 10 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 0B 0C 05 00 40 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 0D 0E 05 00 11 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 0D 0F 05 00 44 00 00 02 00 07 02 00 20 11"
            "05 00 05 00 00 02 00 07 02 00 02 FD 00 00 81 21"
            "00 05 03 1A 02 00 21 12 05 00 14 00 00 02 00 07"
            "02 00 22 13 05 00 50 00 00 02 00 07 02 00 23 14"
            "05 00 41 00 00 02 00 07 02 00 17 15 05 00 15 00"
            "00 02 00 07 02 00 17 16 05 00 54 00 00 02 00 07"
            "02 00 17 26 05 00 51 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 19 FE 05 00 55 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 05 FD 01 00 82 20 00 05 03 1A 02 00 07 FD"
            "01 00 84 20 00 05 03 1A 02 00 09 FD 01 00 86 20"
            "00 05 03 1A 02 00 0B FD 01 00 80 20 00 05 03 1A"
            "02 00 0D FD 01 00 86 20 00 05 03 1A 02 00 0D FD"
            "01 00 80 20 00 05 03 1A 02 00 10 FD 01 00 80 20"
            "00 05 03 1A 02 00 10 FD 01 00 82 20 00 05 03 1A"
            "02 00 10 FD 01 00 84 20 00 05 03 1A 02 00 10 FD"
            "01 00 86 20 00 05 03 1A 02 00 17 FD 01 00 86 20"
            "00 05 03 1A 02 00 17 FD 01 00 80 20 00 05 03 1A"
            "02 00 17 18 05 00 45 00 00 02 00 07 02 00 17 FD"
            "01 00 82 20 00 05 03 1A 02 00 17 FD 01 00 84 20"
            "00 05 03 1A"
        )

        BHAV_counterDynamicUpdateHEX = (
            "42 48 41 56 00 00 02 50 18 34 00 10 64 79 6E 61"
            "6D 69 63 20 75 70 64 61 74 65 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 2A 00"
            "00 00 00 00 04 00 00 00 02 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "07 00 29 FD 00 00 00 00 00 00 00 00 02 00 01 04"
            "05 00 00 00 00 02 00 07 02 00 05 06 05 00 01 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 07 08 05 00 04 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 09 0A 05 00 10 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 0B 0C 05 00 40 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 0D 0E 05 00 11 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 0D 0F 05 00 44 00 00 02 00 07 02 00 20 11"
            "05 00 05 00 00 02 00 07 02 00 02 FD 00 00 81 21"
            "00 05 03 1A 02 00 21 12 05 00 14 00 00 02 00 07"
            "02 00 22 13 05 00 50 00 00 02 00 07 02 00 23 14"
            "05 00 41 00 00 02 00 07 02 00 24 15 05 00 15 00"
            "00 02 00 07 02 00 25 16 05 00 54 00 00 02 00 07"
            "02 00 27 26 05 00 51 00 00 02 00 07 02 00 02 FD"
            "00 00 80 21 00 05 03 1A 02 00 19 FE 05 00 55 00"
            "00 02 00 07 02 00 02 FD 00 00 80 21 00 05 03 1A"
            "02 00 05 FD 01 00 82 20 00 05 03 1A 02 00 07 FD"
            "01 00 84 20 00 05 03 1A 02 00 09 FD 01 00 86 20"
            "00 05 03 1A 02 00 0B FD 01 00 80 20 00 05 03 1A"
            "02 00 0D FD 01 00 82 20 00 05 03 1A 02 00 0D FD"
            "01 00 80 20 00 05 03 1A 02 00 10 FD 01 00 80 20"
            "00 05 03 1A 02 00 10 FD 01 00 82 20 00 05 03 1A"
            "02 00 10 FD 01 00 84 20 00 05 03 1A 02 00 10 FD"
            "01 00 86 20 00 05 03 1A 02 00 17 FD 01 00 86 20"
            "00 05 03 1A 02 00 17 FD 01 00 80 20 00 05 03 1A"
            "02 00 28 18 05 00 45 00 00 02 00 07 02 00 17 FD"
            "01 00 82 20 00 05 03 1A 02 00 17 FD 01 00 84 20"
            "00 05 03 1A 05 20 FE FD FF FF FF FF FF FF FF FF"
        )

        BHAV_counterAlignHEX = (
            "42 48 41 56 00 00 01 6C 18 37 00 10 61 6C 69 67"
            "6E 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 17 00"
            "00 00 02 00 02 00 00 00 02 20 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 04 FD 00 00 0B 00 00 05 19 03"
            "1F 00 03 FE 00 00 00 00 89 0A 00 00 02 00 16 FD"
            "01 00 00 00 00 05 19 0A 02 00 02 FD 00 00 00 00"
            "00 05 0A 07 1F 00 16 02 00 00 00 00 88 0A 00 00"
            "0C 00 07 FD 00 00 08 00 01 03 0B 00 02 00 08 FD"
            "00 00 01 00 00 03 08 07 02 00 09 02 05 00 00 00"
            "00 08 00 08 02 00 0A 0C 00 00 00 00 00 02 04 07"
            "02 00 FE 0B 01 00 01 00 00 02 04 03 02 00 FE FD"
            "01 00 01 00 00 05 03 04 02 00 0D 11 00 00 04 20"
            "00 02 08 1A 02 00 0E 0F 01 00 86 20 00 02 04 1A"
            "02 00 FE FD 01 00 01 00 00 05 03 04 02 00 10 FE"
            "01 00 80 20 00 02 04 1A 02 00 FE FD 01 00 82 20"
            "00 05 03 1A 02 00 12 FE 00 00 06 20 00 02 08 1A"
            "02 00 13 14 01 00 80 20 00 02 04 1A 02 00 FE FD"
            "01 00 01 00 00 05 03 04 02 00 15 FE 01 00 82 20"
            "00 02 04 1A 02 00 FE FD 01 00 84 20 00 05 03 1A"
            "02 00 06 05 3B 00 12 43 00 02 04 1A"
        )

        BHAV_counterPrepareCoreHEX = (
            "42 48 41 56 00 00 01 A8 18 39 00 10 70 72 65 70"
            "61 72 65 20 63 6F 72 65 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 1C 00"
            "00 01 01 00 04 00 00 00 02 00 1B FD 00 00 00 22"
            "00 05 19 1A 02 00 04 03 00 00 00 00 00 02 14 07"
            "02 00 13 FD 00 00 00 00 00 05 0A 10 02 00 08 FD"
            "00 00 00 00 00 05 09 07 2C 00 17 04 01 00 00 00"
            "00 00 00 00 2C 00 02 05 01 00 00 00 00 02 00 00"
            "02 00 07 FD 00 00 06 00 00 05 09 07 2D 00 01 FF"
            "00 00 00 00 00 00 00 00 2C 00 04 09 03 00 0C 00"
            "00 00 01 00 02 00 0B 08 00 00 00 00 00 02 09 07"
            "02 00 19 08 00 00 64 00 00 02 09 07 2B 00 1A FF"
            "00 00 00 00 00 00 00 00 02 00 0E FD 00 00 64 00"
            "00 07 08 07 02 00 0C FD 00 00 0A 00 00 05 08 12"
            "02 00 0F FD 00 00 00 00 00 03 08 19 1C 00 10 10"
            "2F 01 01 00 44 02 00 00 1C 00 FE FE 2F 01 01 00"
            "45 02 00 00 02 00 12 FD 01 00 00 00 00 05 08 19"
            "02 00 0D FD 01 00 0A 00 00 03 08 07 2C 00 11 14"
            "03 00 0C 00 00 00 01 00 02 00 16 13 00 00 00 00"
            "00 02 09 07 17 00 13 FD 08 00 00 01 02 00 00 00"
            "04 00 15 15 00 00 00 00 00 00 00 00 0B 20 18 FF"
            "FF FF FF FF FF FF FF FF 0C 20 05 FD FF FF FF FF"
            "FF FF FF FF 0D 20 08 FD FF FF FF FF FF FF FF FF"
            "0E 20 19 FD FF FF FF FF FF FF FF FF 0F 20 06 FF"
            "FF FF FF FF FF FF FF FF"
        )

        BHAV_counterPrepareFunctionHEX = (
            "42 48 41 56 00 00 01 00 18 3A 00 10 70 72 65 70"
            "61 72 65 20 66 75 6E 63 74 69 6F 6E 20 28 4D 6F"
            "64 69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62"
            "29 20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0E 00"
            "00 01 01 00 01 00 00 00 02 00 FF 01 01 00 01 00"
            "00 00 01 07 02 00 0D FD 01 00 01 00 00 03 01 07"
            "2C 00 04 02 00 00 00 00 01 00 00 00 02 00 FF 05"
            "02 00 01 00 00 02 01 07 02 00 06 FD 01 00 01 00"
            "00 04 01 07 02 00 0B FD 02 00 01 00 00 05 01 07"
            "02 00 0C FD 02 00 00 00 00 05 01 07 02 00 02 FD"
            "00 00 00 00 00 05 19 07 02 00 02 FD 00 00 01 00"
            "00 05 19 07 02 00 FE FF 00 00 01 00 00 02 19 07"
            "09 20 08 07 FF FF FF FF FF FF FF FF 10 20 0A FD"
            "FF FF FF FF FF FF FF FF 06 10 09 FD FF FF FF FF"
            "FF FF FF FF 06 10 03 FD FF FF FF FF FF FF FF FF"
        )

        BHAV_counterPrepareLoopHEX = (
            "42 48 41 56 00 00 00 DC 18 3B 00 10 70 72 65 70"
            "61 72 65 20 6C 6F 6F 70 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0B 00"
            "00 01 00 00 02 00 00 00 11 20 06 FD FF FF FF FF"
            "FF FF FF FF 2C 00 02 09 02 00 00 00 00 00 00 00"
            "19 01 08 0A 00 00 00 00 00 00 00 00 02 00 09 04"
            "00 00 64 00 00 01 09 07 17 00 05 FD 09 00 00 01"
            "00 00 00 00 17 00 01 FD 03 00 00 01 00 00 00 00"
            "06 00 01 FD 00 02 00 00 00 00 00 00 06 00 FE FD"
            "00 02 01 00 00 00 00 00 06 00 FF FD 00 02 01 00"
            "00 00 00 00 12 20 04 FD FF FF FF FF FF FF FF FF"
            "14 20 07 01 FF FF FF FF FF FF FF FF"
        )

        BHAV_counterTweakPrepareBeginHEX = (
            "42 48 41 56 00 00 01 48 18 41 00 10 74 77 65 61"
            "6B 20 70 72 65 70 61 72 65 20 62 65 67 69 6E 20"
            "28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47"
            "6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 14 00"
            "00 00 03 00 00 00 00 00 02 00 02 FD 1B 00 00 00"
            "00 05 12 07 02 00 05 FD 01 00 03 00 00 05 19 01"
            "02 00 03 FD 00 00 0A 00 00 05 19 12 02 00 09 FD"
            "00 00 02 00 00 07 19 07 02 00 06 FD 1C 00 00 00"
            "00 04 12 19 02 00 07 FD 01 00 02 00 00 07 19 07"
            "02 00 08 FD 1C 00 01 00 00 03 12 19 02 00 04 FD"
            "1C 00 0A 00 00 05 12 07 02 00 0B FD 00 00 1C 00"
            "00 05 01 12 02 00 01 FD 00 00 64 00 00 07 19 07"
            "02 00 0E FD 02 00 00 00 00 05 19 01 02 00 0C FD"
            "00 00 00 00 00 05 0A 10 02 00 0D 0A 01 00 00 00"
            "00 02 01 07 02 00 FE FD 01 00 01 00 00 05 01 07"
            "02 00 0F FD 02 00 04 00 00 07 19 07 02 00 11 10"
            "00 00 03 00 00 0F 04 07 02 00 12 13 00 00 04 00"
            "00 02 04 07 02 00 FE FD 1C 00 02 00 00 05 12 19"
            "02 00 11 FD 02 00 02 00 00 06 19 07 02 00 11 FD"
            "02 00 03 00 00 06 19 07"
        )

        BHAV_counterServingSurfaceFunctionHEX = (
            "42 48 41 56 00 00 00 64 18 47 00 10 73 65 72 76"
            "69 6E 67 20 73 75 72 66 61 63 65 20 66 75 6E 63"
            "74 69 6F 6E 20 28 4D 6F 64 69 66 69 65 64 20 53"
            "65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 01 00"
            "00 04 00 00 01 00 00 00 18 20 FE FF FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_counterSurfaceFunctionHEX = (
            "42 48 41 56 00 00 01 84 18 48 00 10 73 75 72 66"
            "61 63 65 20 66 75 6E 63 74 69 6F 6E 20 28 4D 6F"
            "64 69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62"
            "29 20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 19 00"
            "00 04 02 00 01 00 00 00 02 00 01 FD 00 00 00 00"
            "FF 05 19 0A 02 00 FF 02 02 00 01 00 FF 02 01 07"
            "02 00 04 03 00 00 00 00 00 02 14 07 02 00 14 FF"
            "00 00 00 00 00 02 10 07 02 00 FF 14 00 00 00 00"
            "00 02 10 07 2D 00 06 11 06 00 01 00 01 00 00 00"
            "02 00 07 15 00 00 00 00 00 02 10 07 2C 00 10 08"
            "0B 00 01 00 03 20 01 00 02 00 0A 07 01 00 00 00"
            "00 02 19 07 1C 00 0B 0C 2F 01 01 00 25 02 00 00"
            "02 00 09 FD 00 00 00 00 00 05 0A 14 02 00 0F FD"
            "00 00 00 00 00 05 0A 19 02 00 0D FD 00 00 00 00"
            "00 05 0A 19 2B 00 16 07 00 00 00 00 00 00 00 00"
            "02 00 FE FF 00 00 00 00 00 02 14 07 2B 00 07 07"
            "00 00 00 00 00 00 00 00 02 00 17 FD 00 00 00 00"
            "00 05 0A 19 02 00 12 13 00 00 00 00 00 00 04 07"
            "2D 00 07 18 08 00 01 00 00 00 00 00 2D 00 07 18"
            "06 00 01 00 00 00 00 00 15 20 05 FD FF FF FF FF"
            "FF FF FF FF 16 20 FF FD 32 00 00 00 00 00 00 00"
            "0D 20 07 FD FF FF FF FF FF FF FF FF 16 20 0E FD"
            "00 00 00 00 00 00 00 00 16 20 FF FD 32 00 00 00"
            "00 00 00 00"
        )

        BHAV_counterInitHEX = (
            "42 48 41 56 00 00 00 E8 18 4F 00 10 49 6E 69 74"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0C 00"
            "00 00 00 00 02 00 00 00 0F 01 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 04 FD 1B 00 D0 07 00 05 03 07"
            "02 00 01 FD 1C 00 64 00 FF 05 03 07 02 00 08 FD"
            "00 00 0B 00 FF 05 0A 03 02 00 05 FD 28 00 08 00"
            "FF 09 03 07 02 00 06 FD 05 00 00 00 FF 05 00 07"
            "02 00 07 FD 3F 00 01 00 00 05 03 07 02 00 09 FD"
            "3C 00 01 00 00 05 03 07 06 10 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 0A FD 07 00 01 22 00 05 03 1A"
            "07 00 0B FD 00 00 02 00 00 00 00 00 02 00 FE FD"
            "3B 00 12 43 00 05 03 1A"
        )

        BHAV_counterMainHEX = (
            "42 48 41 56 00 00 00 88 18 50 00 10 4D 61 69 6E"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 04 00"
            "00 04 00 00 08 00 00 00 02 00 01 FD 00 00 0B 00"
            "00 05 0A 03 03 20 02 FD FF FF FF FF FF FF FF FF"
            "06 10 03 FD FF FF FF FF FF FF FF FF 18 01 FE FD"
            "20 4E 00 00 00 00 00 00"
        )

        # Phone semi-global BHAVs - Copied from PhoneGlobals - IDs are the original semi-global ID minus 2000
        # Main (8284) calls Ring (8277) and Set Graphic By State (8198) - Both set the graphic
        # Anim Pick Up, Anim Hang Up, Auto Call Cab and Talk To Plug In are called by Pay Booth's own BHAVs
        # They are only copied so their calls reach the private Set Graphic By State
        # Interactions in the TTAB call the anim BHAVs - Those reach Set Graphic By State
        # Call Service (8307) is called by the Call Maid, Gardener, Repairman and Butler interactions
        BHAV_phoneAnimAnswerPickUpHEX = (
            "42 48 41 56 00 00 01 54 18 31 00 10 61 6E 69 6D"
            "20 2D 20 61 6E 73 77 65 72 20 70 69 63 6B 20 75"
            "70 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 15 00"
            "00 02 02 00 01 00 00 00 02 00 01 FF 00 00 00 00"
            "00 02 14 07 02 00 02 09 04 00 00 01 00 02 01 1A"
            "2C 00 FE 0A 01 00 00 00 00 20 01 00 17 00 01 FD"
            "1C 00 00 00 00 00 00 00 02 00 13 FD 00 00 02 00"
            "00 05 01 07 06 00 0E FD 01 02 00 00 00 00 00 00"
            "06 00 0E FD 00 02 00 00 00 00 00 00 02 00 08 0F"
            "04 00 01 01 00 02 01 1A 2C 00 FE 0A 23 00 00 00"
            "00 20 01 00 02 00 02 07 04 00 02 01 00 02 01 1A"
            "02 00 04 0D 00 00 00 00 00 02 19 07 02 00 0C FE"
            "04 00 04 01 00 02 01 1A 2C 00 FE 0A 25 00 00 00"
            "00 20 01 00 02 00 01 01 00 00 66 00 00 02 19 07"
            "17 00 12 FD 04 00 00 00 02 00 00 00 02 00 10 11"
            "04 00 05 01 00 02 01 1A 2C 00 FE 0A 24 00 00 00"
            "00 20 01 00 02 00 10 0B 04 00 03 01 00 02 01 1A"
            "05 20 01 01 FF FF FF FF FF FF FF FF 06 20 14 FD"
            "FF FF FF FF FF FF FF FF 07 20 05 06 FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneAnimHangUpHEX = (
            "42 48 41 56 00 00 01 48 18 34 00 10 61 6E 69 6D"
            "20 2D 20 68 61 6E 67 20 75 70 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 14 00"
            "00 04 01 00 02 00 00 00 02 00 01 09 04 00 00 01"
            "00 02 01 1A 2C 00 FE 0A 01 00 00 00 00 22 01 00"
            "17 00 11 FD 1C 00 00 00 00 00 00 00 02 00 12 FD"
            "00 00 00 00 00 05 01 07 06 00 02 FD 01 02 01 00"
            "00 00 00 00 06 00 02 FD 00 02 01 00 00 00 00 00"
            "02 00 07 0B 04 00 01 01 00 02 01 1A 2C 00 FE 0A"
            "0A 00 00 00 00 20 01 00 2C 00 FE 0A 0D 00 00 00"
            "00 20 01 00 02 00 01 06 04 00 02 01 00 02 01 1A"
            "02 00 03 0E 00 00 00 00 00 02 19 07 02 00 08 10"
            "04 00 03 01 00 02 01 1A 02 00 0D FE 04 00 04 01"
            "00 02 01 1A 2C 00 FE 0A 15 00 00 00 00 20 01 00"
            "02 00 0F 00 00 00 66 00 00 02 19 07 17 00 00 FD"
            "03 00 00 00 02 00 00 00 02 00 08 0C 04 00 05 01"
            "00 02 01 1A 05 20 00 00 FF FF FF FF FF FF FF FF"
            "06 20 13 FD FF FF FF FF FF FF FF FF 07 20 04 05"
            "FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneSetGraphicByStateHEX = (
            "42 48 41 56 00 00 00 AC 18 36 00 10 73 65 74 20"
            "67 72 61 70 68 69 63 20 62 79 20 73 74 61 74 65"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 07 00"
            "00 00 00 00 00 00 00 00 02 00 03 01 00 00 00 00"
            "00 02 01 07 02 00 02 05 00 00 01 00 00 02 01 07"
            "04 01 FE FD 01 00 00 00 00 00 00 00 04 01 FE FD"
            "00 00 00 00 00 00 00 00 04 01 FE FD 02 00 00 00"
            "00 00 00 00 02 00 06 04 00 00 03 00 00 02 01 07"
            "04 01 FE FD 00 00 00 00 00 00 00 00"
        )

        BHAV_phoneAnimPickUpHEX = (
            "42 48 41 56 00 00 01 B4 18 3B 00 10 61 6E 69 6D"
            "20 2D 20 70 69 63 6B 20 75 70 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 1D 00"
            "00 02 02 00 01 00 00 00 02 00 04 FF 00 00 00 00"
            "00 02 14 07 2C 00 06 0E 01 00 01 00 00 20 01 00"
            "02 00 19 FD 00 00 02 00 00 05 01 07 02 00 02 05"
            "00 00 03 00 00 02 01 07 02 00 0A FD 00 00 00 00"
            "00 05 19 07 02 00 02 FD 00 00 01 00 00 03 19 07"
            "02 00 FE 1C 00 00 02 00 00 02 19 07 02 00 0A FD"
            "00 00 01 00 00 03 19 07 06 00 1B FD 00 02 00 00"
            "00 00 00 00 06 00 1B FD 01 02 00 00 00 00 00 00"
            "02 00 01 0F 04 00 00 01 00 02 01 1A 02 00 0C 10"
            "04 00 01 01 00 02 01 1A 2C 00 06 0E 0B 00 01 00"
            "00 20 01 00 2C 00 06 0E 0E 00 01 00 00 20 01 00"
            "02 00 03 13 01 00 00 00 00 02 19 07 02 00 01 0B"
            "04 00 02 01 00 02 01 1A 02 00 0D 18 04 00 03 01"
            "00 02 01 1A 02 00 12 FE 04 00 04 01 00 02 01 1A"
            "2C 00 06 0E 16 00 01 00 00 20 01 00 02 00 17 15"
            "01 00 67 00 00 02 19 07 17 00 0A FD 01 00 00 00"
            "02 00 00 00 02 00 16 0A 01 00 66 00 00 02 19 07"
            "17 00 0A FD 04 00 00 00 02 00 00 00 02 00 0A 14"
            "00 00 01 00 FF 02 01 07 02 00 0D 11 04 00 05 01"
            "00 02 01 1A 06 20 1A FD FF FF FF FF FF FF FF FF"
            "07 20 09 08 FF FF FF FF FF FF FF FF 05 20 07 0A"
            "FF FF FF FF FF FF FF FF 04 20 FF FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneInteractionAnswerPhoneHEX = (
            "42 48 41 56 00 00 02 14 18 40 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 41 6E 73 77 65 72"
            "20 70 68 6F 6E 65 20 28 4D 6F 64 69 66 69 65 64"
            "20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43"
            "42 00 00 00 00 00 00 00 00 00 00 00 02 80 25 00"
            "00 04 02 00 02 00 00 00 02 00 08 FD 00 00 00 00"
            "00 05 19 0A 02 00 19 03 00 00 01 00 FF 02 01 07"
            "2C 00 24 02 00 00 00 00 00 00 00 00 2C 00 1B 03"
            "00 00 00 00 00 00 00 00 02 00 05 FD 03 00 00 00"
            "00 05 01 07 02 00 01 FD 05 00 00 02 00 05 01 1A"
            "02 00 1E FD 00 00 00 00 00 05 0A 19 02 00 0D FD"
            "00 00 00 00 00 05 0A 19 02 00 09 18 06 00 8F 01"
            "00 00 01 1A 02 00 18 FD 11 00 01 00 00 05 03 07"
            "02 00 04 FD 11 00 00 00 00 05 03 07 02 00 FF FD"
            "11 00 00 00 00 05 03 07 02 00 07 FD 01 00 00 00"
            "00 05 19 08 02 00 20 0E 01 00 00 00 00 02 19 07"
            "02 00 0F 10 01 00 01 00 00 02 19 07 02 00 15 FD"
            "05 00 01 02 00 05 01 1A 02 00 11 14 01 00 02 00"
            "00 02 19 07 02 00 17 23 01 00 02 00 00 02 19 07"
            "2C 00 22 12 13 00 00 00 03 00 00 00 02 00 06 FD"
            "01 00 00 00 00 05 19 07 02 00 11 1F 01 00 03 00"
            "00 02 19 07 02 00 21 FD 08 00 85 02 00 05 01 1A"
            "02 00 1C FD 08 00 8C 02 00 05 01 1A 17 00 12 FD"
            "4F 01 00 00 00 00 00 00 11 20 0A 0B FF FF FF FF"
            "FF FF FF FF 01 20 1A 03 FF FF FF FF FF FF FF FF"
            "13 20 16 FD FF FF FF FF FF FF FF FF 12 20 FF FD"
            "FF FF FF FF FF FF FF FF 0F 20 1D FD 01 00 00 00"
            "00 00 00 00 14 20 0C 13 FF FF FF FF FF FF FF FF"
            "15 20 11 FD FF FF FF FF FF FF FF FF 0F 20 11 FD"
            "01 00 00 00 00 00 00 00 0F 20 21 FD 01 00 00 00"
            "00 00 00 00 0C 20 11 FD FF FF FF FF FF FF FF FF"
            "12 20 23 FD FF FF FF FF FF FF FF FF 04 20 02 02"
            "FF FF FF FF FF FF FF FF 12 20 FE FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneAutoCallCabHEX = (
            "42 48 41 56 00 00 03 1C 18 4D 00 10 41 75 74 6F"
            "20 43 61 6C 6C 20 43 61 62 20 28 4D 6F 64 69 66"
            "69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D"
            "20 52 43 42 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 3B 00"
            "00 04 02 00 1E 00 00 00 02 00 02 FD 01 00 00 00"
            "00 05 19 07 02 00 1A 2F 14 00 03 00 00 08 06 07"
            "02 00 03 FD 00 00 00 00 00 05 19 0A 11 20 07 FF"
            "FF FF FF FF FF FF FF FF 2C 00 0F 04 00 00 00 00"
            "00 00 00 00 2C 00 0E 05 00 00 00 00 00 00 00 00"
            "30 00 FF FD 01 00 00 00 00 00 00 00 02 00 0A FD"
            "03 00 00 00 00 05 01 07 02 00 0C FD 05 00 00 00"
            "00 05 01 07 19 01 11 10 00 00 00 00 00 00 00 00"
            "02 00 2A FD 0B 00 00 00 00 05 01 07 1F 00 08 08"
            "53 18 F3 A6 84 01 00 0B 0B 20 0D 05 FF FF FF FF"
            "FF FF FF FF 02 20 09 FD FF FF FF FF FF FF FF FF"
            "12 20 06 FD FF FF FF FF FF FF FF FF 12 20 FE FD"
            "FF FF FF FF FF FF FF FF 1E 20 22 11 FF FF FF FF"
            "FF FF FF FF 04 20 04 FD FF FF FF FF FF FF FF FF"
            "0F 00 FE FD FF FF FF FF FF FF FF FF 1F 00 08 08"
            "4A DF A9 AB 84 01 00 0B 1F 00 1D 2F 53 18 F3 A6"
            "84 01 00 0B 1F 00 1F 29 86 9D A7 EA 84 01 00 0B"
            "02 00 26 31 07 00 00 00 00 10 01 07 02 00 15 FD"
            "0B 00 00 00 00 05 01 07 02 00 19 29 07 00 00 00"
            "00 10 01 07 02 00 1C FD 01 00 01 00 00 05 19 07"
            "02 00 14 FD 0B 00 00 00 00 05 01 07 02 00 17 29"
            "14 00 06 00 00 08 06 07 02 00 08 FD 00 00 00 00"
            "00 05 0A 19 02 00 16 FD 00 00 0B 00 00 05 0A 01"
            "02 00 1B FD 00 00 00 00 00 05 0A 19 02 00 18 FD"
            "00 00 0B 00 00 05 0A 01 02 00 21 FD 00 00 00 00"
            "00 05 0A 19 02 00 24 FD 00 00 0B 00 00 05 0A 01"
            "02 00 23 04 01 00 00 00 00 10 19 07 02 00 20 FD"
            "00 00 00 00 00 05 08 0A 02 00 25 FD 08 00 00 00"
            "00 05 01 07 02 00 04 FD 00 00 00 00 00 05 0A 08"
            "02 00 08 FD 00 00 00 00 00 05 0A 19 1F 00 1C 1C"
            "86 9D A7 EA 84 01 00 0B 02 00 27 FD 0B 00 00 00"
            "00 05 01 07 02 00 28 FD 00 00 00 00 00 05 0A 19"
            "41 01 01 39 FF FF FF FF FF FF FF FF 1F 00 32 1E"
            "4A DF A9 AB 84 01 00 0B 02 00 2B FD 0B 00 00 00"
            "00 05 01 07 02 00 2E 1E 07 00 00 00 00 10 01 07"
            "02 00 30 FD 01 00 01 00 00 05 19 07 02 00 2C 1E"
            "14 00 04 00 00 08 06 07 02 00 08 FD 00 00 00 00"
            "00 05 0A 19 02 00 2F FD 00 00 00 00 00 05 0A 19"
            "02 00 2D FD 00 00 0B 00 00 05 0A 01 40 01 0B 34"
            "FF FF FF FF FF FF FF FF A8 01 13 35 FF FF FF FF"
            "FF FF FF FF D5 01 36 37 FF FF FF FF FF FF FF FF"
            "1F 00 08 08 86 9D A7 EA 84 01 00 0B DF 01 38 12"
            "FF FF FF FF FF FF FF FF 1F 00 08 08 02 81 1F C6"
            "84 01 00 0B EC 01 3A 33 FF FF FF FF FF FF FF FF"
            "1F 00 08 08 14 73 19 99 84 01 00 0B"
        )

        BHAV_phoneTalkToPlugInHEX = (
            "42 48 41 56 00 00 01 CC 18 4E 00 10 74 61 6C 6B"
            "20 74 6F 20 70 6C 75 67 20 69 6E 20 28 4D 6F 64"
            "69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29"
            "20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 1F 00"
            "00 04 09 00 03 00 00 00 02 00 02 FD 02 00 00 00"
            "00 05 19 0A 02 00 17 FD 00 00 02 00 00 03 08 07"
            "02 00 05 FD 05 00 00 00 00 05 19 07 02 00 06 FD"
            "00 00 02 00 00 05 0A 19 19 01 FF 18 00 00 00 00"
            "00 00 00 00 02 00 03 FD 08 00 0B 00 00 05 19 01"
            "08 00 16 FD 0A 00 01 00 03 00 07 00 02 00 08 FD"
            "00 00 08 00 00 05 0A 19 1C 00 0C 0A 2F 01 01 00"
            "3D 02 00 00 02 00 FE FD 00 00 02 00 00 05 0A 19"
            "02 00 09 FD 01 00 00 00 00 05 19 07 02 00 0D FD"
            "00 00 02 00 00 05 0A 19 02 00 0B FD 00 00 00 00"
            "00 05 19 08 02 00 1A 0E 00 00 00 00 00 02 19 07"
            "02 00 0F 11 00 00 01 00 00 02 19 07 02 00 10 FD"
            "05 00 01 02 00 05 01 1A 02 00 1B FD 08 00 85 02"
            "00 05 01 1A 02 00 1C 12 00 00 03 00 00 02 19 07"
            "02 00 14 1D 01 00 02 00 00 02 19 07 2C 00 1D 13"
            "13 00 00 00 03 00 00 00 17 00 13 FD 4F 01 00 00"
            "00 00 00 00 2C 00 1E 15 00 00 00 00 00 00 00 00"
            "08 00 01 FD 00 00 08 00 04 00 07 00 1F 20 04 FD"
            "FF FF FF FF FF FF FF FF 09 20 19 FD FF FF FF FF"
            "FF FF FF FF 0C 20 07 FD FF FF FF FF FF FF FF FF"
            "0F 20 1B FD 01 00 00 00 00 00 00 00 0C 20 12 FD"
            "FF FF FF FF FF FF FF FF 0F 20 12 FD 01 00 00 00"
            "00 00 00 00 04 20 15 FD FF FF FF FF FF FF FF FF"
            "12 20 FE FD FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallFireDepartmentHEX = (
            "42 48 41 56 00 00 01 84 18 70 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 46"
            "69 72 65 20 44 65 70 61 72 74 6D 65 6E 74 20 28"
            "4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47 6C"
            "6F 62 29 20 2D 20 52 43 42 00 00 00 02 80 19 00"
            "00 00 02 00 01 00 00 00 41 20 0D FD FF FF FF FF"
            "FF FF FF FF 02 00 05 FD 00 00 00 00 00 05 19 0A"
            "02 00 18 FD 00 00 00 00 00 05 0A 19 30 00 FE FD"
            "01 00 00 00 00 00 00 00 02 00 0E FD 00 00 85 00"
            "00 05 08 1A 02 00 0F FD 01 00 03 00 00 05 19 01"
            "02 00 11 FD 00 00 80 01 00 05 08 1A 02 00 04 FD"
            "11 00 00 00 00 05 03 07 02 00 FF FD 11 00 00 00"
            "00 05 03 07 19 01 17 0C 00 00 00 00 00 00 00 00"
            "19 01 17 06 00 00 00 00 00 00 00 00 02 00 01 FD"
            "05 00 01 02 00 05 01 1A 02 00 12 FD 08 00 84 02"
            "00 05 01 1A 11 20 07 08 FF FF FF FF FF FF FF FF"
            "42 20 0B FD FF FF FF FF FF FF FF FF 0B 20 10 02"
            "FF FF FF FF FF FF FF FF 02 20 0A FD FF FF FF FF"
            "FF FF FF FF 1F 20 09 FD FF FF FF FF FF FF FF FF"
            "09 20 13 FD FF FF FF FF FF FF FF FF 0F 20 14 FD"
            "01 00 00 00 00 00 00 00 25 20 15 FD FF FF FF FF"
            "FF FF FF FF 0F 20 16 FD 02 00 00 00 00 00 00 00"
            "43 20 17 FD FF FF FF FF FF FF FF FF 04 20 02 FD"
            "FF FF FF FF FF FF FF FF 12 20 03 FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneInteractionCallPoliceDepartmentHEX = (
            "42 48 41 56 00 00 01 84 18 77 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 50"
            "6F 6C 69 63 65 20 44 65 70 61 72 74 6D 65 6E 74"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 02 80 19 00"
            "00 00 02 00 01 00 00 00 11 20 05 FF FF FF FF FF"
            "FF FF FF FF 02 00 0F FD 00 00 00 00 00 05 19 0A"
            "02 00 18 FD 00 00 00 00 00 05 0A 19 24 00 08 FD"
            "00 00 3D 00 00 00 3C 04 30 00 FE FD 01 00 00 00"
            "00 00 00 00 02 00 0E FD 00 00 84 00 00 05 08 1A"
            "02 00 01 FD 01 00 03 00 00 05 19 01 02 00 03 FD"
            "00 00 01 00 00 05 0A 19 02 00 15 FD 00 00 00 00"
            "00 05 0A 19 02 00 11 FD 00 00 80 01 00 05 08 1A"
            "19 01 17 09 00 00 00 00 00 00 00 00 19 01 17 12"
            "00 00 00 00 00 00 00 00 02 00 13 FD 08 00 83 02"
            "00 05 01 1A 02 00 13 FD 08 00 80 02 00 05 01 1A"
            "42 20 06 FD FF FF FF FF FF FF FF FF 0B 20 10 02"
            "FF FF FF FF FF FF FF FF 02 20 0A FD FF FF FF FF"
            "FF FF FF FF 1F 20 0B FD FF FF FF FF FF FF FF FF"
            "20 20 0C 0D FF FF FF FF FF FF FF FF 09 20 14 FD"
            "FF FF FF FF FF FF FF FF 0F 20 07 FD 01 00 00 00"
            "00 00 00 00 0F 20 16 FD 02 00 00 00 00 00 00 00"
            "44 20 17 FD FF FF FF FF FF FF FF FF 04 20 02 FD"
            "FF FF FF FF FF FF FF FF 12 20 04 FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneRingHEX = (
            "42 48 41 56 00 00 01 0C 18 85 00 10 72 69 6E 67"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0F 00"
            "00 00 02 00 00 00 00 00 02 00 0D FE 00 00 01 00"
            "00 02 01 07 02 00 0B 04 00 00 01 00 00 02 01 07"
            "8F 01 01 FD 00 00 01 00 00 00 00 00 17 00 0E FD"
            "14 00 00 01 02 00 00 00 30 00 FE FD 00 00 00 00"
            "00 00 00 00 02 00 06 FD 00 00 00 00 00 05 19 07"
            "02 00 07 FD 01 00 03 00 00 05 19 07 02 00 08 FD"
            "00 00 01 00 00 05 03 19 07 00 09 FD 00 00 00 00"
            "00 00 00 00 18 01 0A FD 02 00 00 00 00 00 00 00"
            "02 00 07 01 01 00 08 00 00 0B 19 07 20 00 03 0C"
            "B5 BB E0 86 0B 00 03 00 17 00 0E FD 0D 00 00 01"
            "02 00 00 00 02 00 02 FD 06 00 00 00 00 05 01 07"
            "02 00 05 FD 06 00 01 00 00 03 01 07"
        )

        BHAV_phoneMainHEX = (
            "42 48 41 56 00 00 00 F4 18 8C 00 10 6D 61 69 6E"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0D 00"
            "00 04 00 00 04 00 00 00 02 00 06 FD 00 00 0B 00"
            "00 05 0A 03 01 00 05 FD 0D 00 00 00 00 00 00 00"
            "02 00 03 FD 03 00 00 00 00 05 01 07 02 00 0B FD"
            "00 00 0B 00 00 05 0A 03 02 00 02 07 07 00 01 00"
            "00 02 01 07 02 00 07 FD 07 00 00 00 00 05 01 07"
            "5A 20 04 FD FF FF FF FF FF FF FF FF 06 20 0A FD"
            "FF FF FF FF FF FF FF FF 55 20 09 FD FF FF FF FF"
            "FF FF FF FF 06 20 06 FD FF FF FF FF FF FF FF FF"
            "41 01 08 06 FF FF FF FF FF FF FF FF 02 00 0C FD"
            "00 00 00 00 00 05 01 07 05 20 01 01 FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneInitCommonHEX = (
            "42 48 41 56 00 00 00 A0 18 9B 00 10 69 6E 69 74"
            "20 63 6F 6D 6D 6F 6E 20 28 4D 6F 64 69 66 69 65"
            "64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 00 00 01 00 00 00 0F 01 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 1C 00 00 00 FF 05 03 07"
            "02 00 03 FD 3B 00 01 00 00 05 03 07 02 00 04 FD"
            "28 00 08 00 00 09 03 07 02 00 05 FD 28 00 03 00"
            "00 0A 03 07 1C 20 FE FD FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInitTableTopHEX = (
            "42 48 41 56 00 00 00 AC 18 9C 00 10 69 6E 69 74"
            "20 54 61 62 6C 65 20 74 6F 70 20 28 4D 6F 64 69"
            "66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20"
            "2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 07 00"
            "00 00 00 00 02 00 00 00 6B 20 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 1B 00 05 00 00 05 03 07"
            "02 00 03 FD 04 00 82 40 00 09 03 1A 02 00 04 FD"
            "04 00 84 40 00 0A 03 1A 02 00 05 FD 04 00 83 40"
            "00 09 03 1A 02 00 06 FD 04 00 88 40 00 09 03 1A"
            "02 00 FE FD 08 00 0E 00 00 09 03 07"
        )

        BHAV_phoneInitWallPhoneHEX = (
            "42 48 41 56 00 00 00 A0 18 9D 00 10 69 6E 69 74"
            "20 77 61 6C 6C 20 70 68 6F 6E 65 20 28 4D 6F 64"
            "69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29"
            "20 2D 20 52 43 42 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 00 00 01 00 00 00 6B 20 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 1B 00 05 00 00 05 03 07"
            "02 00 03 FD 1E 00 00 00 00 05 03 07 02 00 04 FD"
            "0D 00 03 00 FF 09 03 07 02 00 05 FD 08 00 03 00"
            "FF 09 03 07 02 00 FE FD 3F 00 02 00 00 05 03 07"
        )

        BHAV_phoneInitPhoneSaveHEX = (
            "42 48 41 56 00 00 00 DC 18 9E 00 10 69 6E 69 74"
            "20 2D 20 50 68 6F 6E 65 20 73 61 76 65 20 28 4D"
            "6F 64 69 66 69 65 64 20 53 65 6D 69 2D 47 6C 6F"
            "62 29 20 2D 20 52 43 42 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0B 00"
            "00 04 00 00 00 00 00 00 0F 01 05 FD FF FF FF FF"
            "FF FF FF FF 02 00 04 FD 1B 00 FA 00 00 05 03 07"
            "02 00 03 FD 21 00 00 00 FF 05 03 07 02 00 01 FD"
            "1C 00 00 00 FF 05 03 07 02 00 06 FD 28 00 08 00"
            "FF 09 03 07 02 00 02 FD 2B 00 02 00 FF 0A 03 07"
            "02 00 09 FD 2B 00 04 00 FF 0A 03 07 02 00 08 FD"
            "00 00 01 00 FF 05 09 07 02 00 0A FD 00 00 00 00"
            "00 05 16 07 02 00 07 FD 00 00 0B 00 00 05 0A 03"
            "02 00 08 FE 00 00 0B 00 00 0B 09 07"
        )

        BHAV_phoneCallServiceHEX = (
            "42 48 41 56 00 00 02 38 18 A3 00 10 43 61 6C 6C"
            "20 53 65 72 76 69 63 65 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 28 00"
            "00 01 02 00 03 00 00 00 11 20 04 FF FF FF FF FF"
            "FF FF FF FF 02 00 12 FD 00 00 00 00 00 05 19 0A"
            "02 00 23 FD 00 00 00 00 00 05 0A 19 30 00 FE FD"
            "01 00 00 00 00 00 00 00 02 00 11 FD 00 00 00 00"
            "00 05 08 09 02 00 22 FD 00 00 00 00 00 05 0A 19"
            "02 00 14 FD 00 00 82 01 00 05 08 1A 02 00 15 FD"
            "05 00 00 02 00 05 01 1A 19 01 05 06 00 00 00 00"
            "00 00 00 00 19 01 05 07 00 00 00 00 00 00 00 00"
            "19 01 05 19 00 00 00 00 00 00 00 00 02 00 1B FD"
            "08 00 87 02 00 05 01 1A 02 00 17 FD 08 00 88 02"
            "00 05 01 1A 02 00 1E 0E 09 00 80 00 00 02 01 1A"
            "02 00 1F 0F 09 00 81 00 00 02 01 1A 02 00 20 24"
            "09 00 83 00 00 02 01 1A 02 00 1D FD 08 00 8C 02"
            "00 05 01 1A 42 20 01 FD FF FF FF FF FF FF FF FF"
            "0B 20 13 02 FF FF FF FF FF FF FF FF 02 20 08 FD"
            "FF FF FF FF FF FF FF FF 1F 20 09 FD FF FF FF FF"
            "FF FF FF FF 09 20 16 FD FF FF FF FF FF FF FF FF"
            "0F 20 0A FD 01 00 00 00 00 00 00 00 0C 20 05 FD"
            "FF FF FF FF FF FF FF FF 2A 20 0C FD FF FF FF FF"
            "FF FF FF FF 30 20 1A 18 FF FF FF FF FF FF FF FF"
            "26 20 10 0B FF FF FF FF FF FF FF FF 0F 20 1C FD"
            "01 00 00 00 00 00 00 00 2B 20 05 FD FF FF FF FF"
            "FF FF FF FF 0F 20 0D FD 01 00 00 00 00 00 00 00"
            "68 20 21 FD FF FF FF FF FF FF FF FF 69 20 21 FD"
            "FF FF FF FF FF FF FF FF 6A 20 21 FD FF FF FF FF"
            "FF FF FF FF 0C 20 05 FD FF FF FF FF FF FF FF FF"
            "04 20 02 FD FF FF FF FF FF FF FF FF 12 20 03 FD"
            "FF FF FF FF FF FF FF FF 02 00 25 26 09 00 86 00"
            "00 02 01 1A 89 20 21 FD FF FF FF FF FF FF FF FF"
            "02 00 27 21 09 00 07 20 00 02 01 1A 8E 20 21 FD"
            "FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallPluginHEX = (
            "42 48 41 56 00 00 01 00 18 A5 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 50"
            "6C 75 67 69 6E 20 28 4D 6F 64 69 66 69 65 64 20"
            "53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 0E 00"
            "00 04 00 00 01 00 00 00 11 20 04 FF FF FF FF FF"
            "FF FF FF FF 2C 00 0A 01 00 00 00 00 00 00 00 00"
            "2C 00 0C 02 00 00 00 00 00 00 00 00 30 00 FF FD"
            "01 00 00 00 00 00 00 00 02 00 07 FD 03 00 00 00"
            "00 05 01 07 02 00 08 FD 05 00 00 00 00 05 01 07"
            "19 01 0B 0D 00 00 00 00 00 00 00 00 02 00 05 FD"
            "0B 00 00 00 00 05 01 09 01 20 09 02 FF FF FF FF"
            "FF FF FF FF 02 20 06 FD FF FF FF FF FF FF FF FF"
            "12 20 FE FD FF FF FF FF FF FF FF FF 04 20 01 FD"
            "FF FF FF FF FF FF FF FF 12 20 03 FD FF FF FF FF"
            "FF FF FF FF 1E 20 01 0B FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallForPartyHEX = (
            "42 48 41 56 00 00 01 B4 18 A7 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 66"
            "6F 72 20 50 61 72 74 79 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 02 80 1D 00"
            "00 00 02 00 01 00 00 00 11 20 04 FF FF FF FF FF"
            "FF FF FF FF 02 00 0E FD 00 00 00 00 00 05 19 0A"
            "02 00 1C FD 00 00 00 00 00 05 0A 19 30 00 FE FD"
            "01 00 00 00 00 00 00 00 02 00 10 FD 00 00 82 00"
            "00 05 08 1A 02 00 18 FD 00 00 03 00 00 05 0A 01"
            "02 00 1B FD 00 00 00 00 00 05 0A 19 02 00 13 FD"
            "00 00 82 01 00 05 08 1A 02 00 0F FD 05 00 00 02"
            "00 05 01 1A 19 01 06 07 00 00 00 00 00 00 00 00"
            "19 01 06 08 00 00 00 00 00 00 00 00 19 01 06 15"
            "00 00 00 00 00 00 00 00 19 01 06 16 00 00 00 00"
            "00 00 00 00 19 01 06 18 00 00 00 00 00 00 00 00"
            "02 00 11 FD 08 00 86 02 00 05 01 1A 02 00 14 FD"
            "08 00 86 02 00 05 01 1A 42 20 01 FD FF FF FF FF"
            "FF FF FF FF 0B 20 12 02 FF FF FF FF FF FF FF FF"
            "02 20 09 FD FF FF FF FF FF FF FF FF 1F 20 0A FD"
            "FF FF FF FF FF FF FF FF 09 20 0B FD FF FF FF FF"
            "FF FF FF FF 0F 20 0C FD 01 00 00 00 00 00 00 00"
            "4B 20 17 FD FF FF FF FF FF FF FF FF 0F 20 0D FD"
            "01 00 00 00 00 00 00 00 62 20 19 FD FF FF FF FF"
            "FF FF FF FF 58 20 1A FD FF FF FF FF FF FF FF FF"
            "0F 20 06 FD 01 00 00 00 00 00 00 00 04 20 02 FD"
            "FF FF FF FF FF FF FF FF 12 20 03 FD FF FF FF FF"
            "FF FF FF FF"
        )

        BHAV_phoneInteractionCallForPizzaHEX = (
            "42 48 41 56 00 00 01 CC 18 A8 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 66"
            "6F 72 20 70 69 7A 7A 61 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 02 80 1F 00"
            "00 00 02 00 01 00 00 00 11 20 04 FF FF FF FF FF"
            "FF FF FF FF 02 00 15 FD 00 00 00 00 00 05 19 0A"
            "02 00 1E FD 00 00 00 00 00 05 0A 19 30 00 FE FD"
            "01 00 00 00 00 00 00 00 02 00 14 FD 00 00 82 00"
            "00 05 08 1A 02 00 0E FD 00 00 03 00 00 05 0A 01"
            "02 00 1D FD 00 00 00 00 00 05 0A 19 02 00 1B FD"
            "00 00 00 00 00 05 0A 19 02 00 17 FD 00 00 82 01"
            "00 05 08 1A 02 00 18 FD 05 00 00 02 00 05 01 1A"
            "19 00 0B 0C 03 19 01 00 01 00 03 00 24 00 07 FD"
            "00 00 2C 00 00 00 2D 04 24 00 0D FD 00 00 08 00"
            "00 00 00 04 02 00 1C FD 00 00 00 00 00 05 0A 19"
            "02 00 0A FD 01 00 28 00 00 05 19 07 19 01 06 08"
            "00 00 00 00 00 00 00 00 19 01 06 09 00 00 00 00"
            "00 00 00 00 19 01 06 19 00 00 00 00 00 00 00 00"
            "19 01 06 1A 00 00 00 00 00 00 00 00 19 01 06 05"
            "00 00 00 00 00 00 00 00 42 20 01 FD FF FF FF FF"
            "FF FF FF FF 0B 20 16 02 FF FF FF FF FF FF FF FF"
            "02 20 0F FD FF FF FF FF FF FF FF FF 1F 20 10 FD"
            "FF FF FF FF FF FF FF FF 09 20 11 FD FF FF FF FF"
            "FF FF FF FF 0F 20 12 FD 01 00 00 00 00 00 00 00"
            "0F 20 13 FD 01 00 00 00 00 00 00 00 3E 20 1C FD"
            "FF FF FF FF FF FF FF FF 0F 20 06 FD 01 00 00 00"
            "00 00 00 00 04 20 02 FD FF FF FF FF FF FF FF FF"
            "12 20 03 FD FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallFriendHEX = (
            "42 48 41 56 00 00 03 4C 18 A9 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 46"
            "72 69 65 6E 64 20 28 4D 6F 64 69 66 69 65 64 20"
            "53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 3F 00"
            "00 04 01 00 0A 00 00 00 02 00 05 1D 00 00 00 00"
            "00 02 09 07 2C 00 14 01 00 00 00 00 00 00 00 00"
            "2C 00 1B 02 00 00 00 00 00 00 00 00 30 00 FF FD"
            "01 00 00 00 00 00 00 00 02 00 06 FD 03 00 00 00"
            "00 05 01 09 0F 00 FF FD 01 00 07 00 00 00 00 00"
            "02 00 1C FD 05 00 00 00 00 05 01 07 19 01 13 0A"
            "00 00 00 00 00 00 00 00 02 00 15 2D 00 00 00 00"
            "00 02 08 07 24 00 0B FD 00 00 C6 00 00 00 00 02"
            "02 00 32 32 14 00 03 00 00 08 06 07 02 00 0D FD"
            "00 00 01 00 00 05 19 07 33 00 1F 1F 05 00 00 09"
            "47 77 64 AB 02 00 0C FD 00 00 00 00 00 05 08 09"
            "02 00 19 FD 00 00 00 00 00 05 19 07 02 00 10 FE"
            "14 00 03 00 00 08 06 07 02 00 FE FE 00 00 00 00"
            "00 10 19 07 56 20 13 FD FF FF FF FF FF FF FF FF"
            "7F 20 0B 13 FF FF FF FF FF FF FF FF 04 20 01 FD"
            "FF FF FF FF FF FF FF FF 12 20 0F FD FF FF FF FF"
            "FF FF FF FF 5E 20 13 13 FF FF FF FF FF FF FF FF"
            "63 20 13 13 FF FF FF FF FF FF FF FF 53 20 16 15"
            "FF FF FF FF FF FF FF FF 80 20 17 0E FF FF FF FF"
            "FF FF FF FF 61 20 16 08 FF FF FF FF FF FF FF FF"
            "02 20 07 FD FF FF FF FF FF FF FF FF 12 20 03 FD"
            "FF FF FF FF FF FF FF FF 0B 20 1A 02 FF FF FF FF"
            "FF FF FF FF 11 20 04 FF FF FF FF FF FF FF FF FF"
            "02 00 22 FD 07 00 01 00 00 05 01 07 02 00 20 FD"
            "00 00 00 00 00 05 08 0A 02 00 21 FD 00 00 00 00"
            "00 05 0A 07 1F 00 1E 22 53 18 F3 A6 84 0A 00 00"
            "02 00 11 FD 00 00 00 00 00 05 0A 08 24 00 24 FD"
            "00 00 C6 00 00 00 00 02 02 00 26 FD 00 00 01 00"
            "00 05 19 07 33 00 29 29 05 00 00 09 47 77 64 AB"
            "02 00 25 FD 00 00 00 00 00 05 08 09 56 20 13 FD"
            "FF FF FF FF FF FF FF FF 02 00 2C FD 07 00 01 00"
            "00 05 01 07 02 00 2A FD 00 00 00 00 00 05 08 0A"
            "02 00 2B FD 00 00 00 00 00 05 0A 07 1F 00 28 2C"
            "4A DF A9 AB 84 0A 00 00 02 00 27 FD 00 00 00 00"
            "00 05 0A 08 83 20 2F FD FF FF FF FF FF FF FF FF"
            "82 20 24 13 FF FF FF FF FF FF FF FF 02 00 12 30"
            "00 00 00 00 00 02 08 07 02 00 2E 3D 00 00 01 00"
            "00 02 08 07 0F 00 31 FD FF FF FF FF FF FF FF FF"
            "02 00 18 17 14 00 04 00 00 08 06 07 24 00 34 FD"
            "00 00 C6 00 00 00 00 02 02 00 36 FD 00 00 01 00"
            "00 05 19 07 33 00 39 39 05 00 00 09 47 77 64 AB"
            "02 00 35 FD 00 00 00 00 00 05 08 09 56 20 13 FD"
            "FF FF FF FF FF FF FF FF 02 00 3C FD 07 00 01 00"
            "00 05 01 07 02 00 3A FD 00 00 00 00 00 05 08 0A"
            "02 00 3B FD 00 00 00 00 00 05 0A 07 1F 00 38 3C"
            "86 9D A7 EA 84 0A 00 00 02 00 37 FD 00 00 00 00"
            "00 05 0A 08 02 00 3E 13 00 00 01 00 00 02 08 07"
            "84 20 34 13 FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallGardenerHEX = (
            "42 48 41 56 00 00 00 70 18 AA 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 47"
            "61 72 64 65 6E 65 72 20 28 4D 6F 64 69 66 69 65"
            "64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 02 80 02 00"
            "00 00 02 00 01 00 00 00 02 00 01 FD 00 00 80 00"
            "00 05 08 1A 73 20 FE FF FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallMaidHEX = (
            "42 48 41 56 00 00 00 70 18 AB 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 4D"
            "61 69 64 20 28 4D 6F 64 69 66 69 65 64 20 53 65"
            "6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 02 00"
            "00 00 02 00 01 00 00 00 02 00 01 FD 00 00 81 00"
            "00 05 08 1A 73 20 FE FF FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallRepairmanHEX = (
            "42 48 41 56 00 00 00 70 18 AC 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 52"
            "65 70 61 69 72 6D 61 6E 20 28 4D 6F 64 69 66 69"
            "65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20"
            "52 43 42 00 00 00 00 00 00 00 00 00 02 80 02 00"
            "00 00 02 00 01 00 00 00 02 00 01 FD 00 00 83 00"
            "00 05 08 1A 73 20 FE FF FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionNewCallFriendHEX = (
            "42 48 41 56 00 00 03 64 18 B5 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 4E 65 77 20 43 61"
            "6C 6C 20 46 72 69 65 6E 64 20 28 4D 6F 64 69 66"
            "69 65 64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D"
            "20 52 43 42 00 00 00 00 00 00 00 00 02 80 41 00"
            "00 04 01 00 08 00 00 00 11 20 08 FF FF FF FF FF"
            "FF FF FF FF 24 00 3F 15 00 00 01 00 00 0A 00 00"
            "02 00 15 06 00 00 00 00 00 02 09 07 2C 00 16 03"
            "00 00 00 00 00 00 00 00 2C 00 1D 04 00 00 00 00"
            "00 00 00 00 30 00 FF FD 01 00 00 00 00 00 00 00"
            "02 00 1C FD 03 00 00 00 00 05 01 09 0F 00 FF FD"
            "01 00 07 00 00 00 00 00 02 00 1E FD 05 00 00 00"
            "00 05 01 07 19 01 15 0C 00 00 00 00 00 00 00 00"
            "02 00 17 2E 00 00 00 00 00 02 08 07 24 00 0D FD"
            "00 00 C6 00 00 00 00 02 02 00 1A 40 14 00 03 00"
            "00 08 06 07 02 00 0F FD 00 00 01 00 00 05 19 07"
            "33 00 20 20 05 00 00 09 47 77 64 AB 02 00 0E FD"
            "00 00 00 00 00 05 08 09 02 00 1B FD 00 00 00 00"
            "00 05 19 07 02 00 12 FE 14 00 03 00 00 08 06 07"
            "02 00 FE FE 00 00 00 00 00 10 19 07 56 20 15 FD"
            "FF FF FF FF FF FF FF FF 7F 20 0D 15 FF FF FF FF"
            "FF FF FF FF 04 20 03 FD FF FF FF FF FF FF FF FF"
            "12 20 11 FD FF FF FF FF FF FF FF FF 5E 20 15 15"
            "FF FF FF FF FF FF FF FF 63 20 15 15 FF FF FF FF"
            "FF FF FF FF 53 20 18 17 FF FF FF FF FF FF FF FF"
            "80 20 19 10 FF FF FF FF FF FF FF FF 61 20 18 0A"
            "FF FF FF FF FF FF FF FF 02 20 09 FD FF FF FF FF"
            "FF FF FF FF 12 20 05 FD FF FF FF FF FF FF FF FF"
            "0B 20 01 04 FF FF FF FF FF FF FF FF 02 00 23 FD"
            "07 00 01 00 00 05 01 07 02 00 21 FD 00 00 00 00"
            "00 05 08 0A 02 00 22 FD 00 00 00 00 00 05 0A 07"
            "1F 00 1F 23 53 18 F3 A6 84 0A 00 00 02 00 13 FD"
            "00 00 00 00 00 05 0A 08 24 00 25 FD 00 00 C6 00"
            "00 00 00 02 02 00 27 FD 00 00 01 00 00 05 19 07"
            "33 00 2A 2A 05 00 00 09 47 77 64 AB 02 00 26 FD"
            "00 00 00 00 00 05 08 09 56 20 15 FD FF FF FF FF"
            "FF FF FF FF 02 00 2D FD 07 00 01 00 00 05 01 07"
            "02 00 2B FD 00 00 00 00 00 05 08 0A 02 00 2C FD"
            "00 00 00 00 00 05 0A 07 1F 00 29 2D 4A DF A9 AB"
            "84 0A 00 00 02 00 28 FD 00 00 00 00 00 05 0A 08"
            "83 20 30 FD FF FF FF FF FF FF FF FF 82 20 25 15"
            "FF FF FF FF FF FF FF FF 02 00 14 31 00 00 00 00"
            "00 02 08 07 02 00 2F 3D 00 00 01 00 00 02 08 07"
            "0F 00 32 FD 01 00 07 00 00 00 00 00 24 00 34 FD"
            "00 00 C6 00 00 00 00 02 02 00 36 FD 00 00 01 00"
            "00 05 19 07 33 00 39 39 05 00 00 09 47 77 64 AB"
            "02 00 35 FD 00 00 00 00 00 05 08 09 56 20 15 FD"
            "FF FF FF FF FF FF FF FF 02 00 3C FD 07 00 01 00"
            "00 05 01 07 02 00 3A FD 00 00 00 00 00 05 08 0A"
            "02 00 3B FD 00 00 00 00 00 05 0A 07 1F 00 38 3C"
            "86 9D A7 EA 84 0A 00 00 02 00 37 FD 00 00 00 00"
            "00 05 0A 08 02 00 3E 15 00 00 02 00 00 02 08 07"
            "84 20 34 15 FF FF FF FF FF FF FF FF 02 00 02 FD"
            "00 00 00 00 00 05 09 08 02 00 1A 19 14 00 04 00"
            "00 08 06 07"
        )

        BHAV_phoneInteractionCallButlerHEX = (
            "42 48 41 56 00 00 00 70 18 BA 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 42"
            "75 74 6C 65 72 20 28 4D 6F 64 69 66 69 65 64 20"
            "53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 02 00"
            "00 00 02 00 01 00 00 00 02 00 01 FD 00 00 86 00"
            "00 05 08 1A 73 20 FE FF FF FF FF FF FF FF FF FF"
        )

        BHAV_phoneInteractionCallMasseuseHEX = (
            "42 48 41 56 00 00 02 68 18 BC 00 10 49 6E 74 65"
            "72 61 63 74 69 6F 6E 20 2D 20 43 61 6C 6C 20 4D"
            "61 73 73 65 75 73 65 20 28 4D 6F 64 69 66 69 65"
            "64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 02 80 2C 00"
            "00 00 03 00 13 00 00 00 11 20 04 FF FF FF FF FF"
            "FF FF FF FF 02 00 27 FD 00 00 00 00 00 05 19 0A"
            "02 00 19 FD 00 00 00 00 00 05 0A 19 30 00 FE FD"
            "01 00 00 00 00 00 00 00 02 00 2A FD 00 00 07 20"
            "00 05 08 1A 02 00 1B FD 00 00 03 00 00 05 0A 01"
            "02 00 18 FD 00 00 00 00 00 05 0A 19 02 00 17 FD"
            "00 00 00 00 00 05 0A 19 02 00 13 FD 00 00 82 01"
            "00 05 08 1A 02 00 14 FD 05 00 00 02 00 05 01 1A"
            "24 00 07 FD 00 00 D9 00 00 00 DB 04 19 01 06 08"
            "00 00 00 00 00 00 00 00 19 01 06 09 00 00 00 00"
            "00 00 00 00 19 01 06 15 00 00 00 00 00 00 00 00"
            "19 01 06 16 00 00 00 00 00 00 00 00 19 01 06 05"
            "00 00 00 00 00 00 00 00 42 20 01 FD FF FF FF FF"
            "FF FF FF FF 0B 20 12 02 FF FF FF FF FF FF FF FF"
            "02 20 0B FD FF FF FF FF FF FF FF FF 1F 20 0C FD"
            "FF FF FF FF FF FF FF FF 09 20 0D FD FF FF FF FF"
            "FF FF FF FF 0F 20 0E FD 01 00 00 00 00 00 00 00"
            "0F 20 0F FD 01 00 00 00 00 00 00 00 0F 20 06 FD"
            "01 00 00 00 00 00 00 00 04 20 02 FD FF FF FF FF"
            "FF FF FF FF 12 20 03 FD FF FF FF FF FF FF FF FF"
            "8F 20 28 FD FF FF FF FF FF FF FF FF 02 00 1C FD"
            "00 00 00 00 00 05 0A 07 1F 00 06 22 C9 4B 14 C1"
            "84 0A 00 00 1F 00 06 23 E2 7A 5E CD 84 0A 00 00"
            "1F 00 06 24 17 4A B6 A2 84 0A 00 00 1F 00 06 29"
            "1D 4C 18 79 84 0A 00 00 1F 00 06 26 D8 4B FB 00"
            "84 0A 00 00 1F 00 06 25 00 4C 60 25 84 0A 00 00"
            "02 00 1D FD 00 00 00 00 00 05 0A 07 02 00 1E FD"
            "00 00 00 00 00 05 0A 07 02 00 21 FD 00 00 00 00"
            "00 05 0A 07 02 00 20 FD 00 00 00 00 00 05 0A 07"
            "02 00 1F FD 00 00 00 00 00 05 0A 07 02 00 11 FD"
            "02 00 03 00 00 05 19 01 02 00 0A FD 00 00 03 00"
            "00 05 0A 01 02 00 2B FD 00 00 00 00 00 05 0A 19"
            "8F 20 01 FD FF FF FF FF FF FF FF FF 94 20 28 FD"
            "FF FF FF FF FF FF FF FF"
        )

        # Sofa semi-global BHAVs - Copied from SofaGlobals - IDs are the original semi-global ID minus 2000
        # Only the Inits are copied - No Sofa semi-global touches the graphic or a dynamic sprite flag
        # Init Common (8207) is called by every other Init
        BHAV_sofaInitCenter3TileHEX = (
            "42 48 41 56 00 00 00 94 18 3A 00 10 69 6E 69 74"
            "20 2D 20 63 65 6E 74 65 72 20 2D 20 33 20 74 69"
            "6C 65 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D"
            "69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 05 00"
            "00 04 00 00 01 00 00 00 0F 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 01 00 00 05 00 07"
            "02 00 FE FD 01 00 03 00 00 05 00 07 02 00 04 FD"
            "0D 00 0C 00 FF 09 03 07 02 00 01 FD 0D 00 0A 00"
            "FF 09 03 07"
        )

        BHAV_sofaInitLeft2TileHEX = (
            "42 48 41 56 00 00 00 A0 18 3B 00 10 69 6E 69 74"
            "20 2D 20 6C 65 66 74 20 2D 20 32 20 74 69 6C 65"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 04 00 00 02 00 00 00 0F 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 00 00 00 05 00 07"
            "02 00 04 FD 01 00 02 00 00 05 00 07 02 00 01 FD"
            "0D 00 0A 00 FF 09 03 07 02 00 05 FD 06 00 00 00"
            "00 05 00 07 02 00 FE FD 07 00 00 00 00 05 00 07"
        )

        BHAV_sofaInitLeft3TileHEX = (
            "42 48 41 56 00 00 00 88 18 3C 00 10 69 6E 69 74"
            "20 2D 20 6C 65 66 74 20 2D 20 33 20 74 69 6C 65"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 04 00"
            "00 04 00 00 01 00 00 00 0F 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 00 00 00 05 00 07"
            "02 00 FE FD 01 00 03 00 00 05 00 07 02 00 01 FD"
            "0D 00 0A 00 FF 09 03 07"
        )

        BHAV_sofaInitRight2TileHEX = (
            "42 48 41 56 00 00 00 88 18 3D 00 10 69 6E 69 74"
            "20 2D 20 72 69 67 68 74 20 2D 20 32 20 74 69 6C"
            "65 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 04 00"
            "00 04 00 00 01 00 00 00 0F 20 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 0D 00 0C 00 FF 09 03 07"
            "02 00 03 FD 00 00 02 00 00 05 00 07 02 00 FE FD"
            "01 00 02 00 00 05 00 07"
        )

        BHAV_sofaInitRight3TileHEX = (
            "42 48 41 56 00 00 00 88 18 3E 00 10 69 6E 69 74"
            "20 2D 20 72 69 67 68 74 20 2D 20 33 20 74 69 6C"
            "65 20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69"
            "2D 47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 04 00"
            "00 04 00 00 01 00 00 00 0F 20 03 FD FF FF FF FF"
            "FF FF FF FF 02 00 02 FD 00 00 02 00 00 05 00 07"
            "02 00 FE FD 01 00 03 00 00 05 00 07 02 00 01 FD"
            "0D 00 0C 00 FF 09 03 07"
        )

        BHAV_sofaInitCommonHEX = (
            "42 48 41 56 00 00 00 C4 18 3F 00 10 69 6E 69 74"
            "20 63 6F 6D 6D 6F 6E 20 28 4D 6F 64 69 66 69 65"
            "64 20 53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52"
            "43 42 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 09 00"
            "00 04 00 00 01 00 00 00 0F 01 01 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 08 00 02 00 FF 09 03 07"
            "02 00 04 FD 1B 00 2C 01 00 05 03 07 02 00 02 FD"
            "1C 00 96 00 FF 05 03 07 02 00 05 FD 28 00 08 00"
            "FF 09 03 07 02 00 06 FD 02 00 00 00 FF 05 00 07"
            "02 00 07 FD 03 00 00 00 FF 05 00 07 02 00 08 FD"
            "04 00 00 20 FF 05 00 1A 02 00 FE FD 05 00 00 20"
            "FF 05 00 1A"
        )

        # Art semi-global BHAVs - Copied from ArtGlobals - IDs are the original semi-global ID minus 2000
        # Init Painting Common (8193) Init - Sculptures Common (8198) is an Init
        BHAV_artInitPaintingCommonHEX = (
            "42 48 41 56 00 00 01 18 18 31 00 10 69 6E 69 74"
            "20 70 61 69 6E 74 69 6E 67 20 63 6F 6D 6D 6F 6E"
            "20 28 4D 6F 64 69 66 69 65 64 20 53 65 6D 69 2D"
            "47 6C 6F 62 29 20 2D 20 52 43 42 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 10 00"
            "00 00 00 00 00 00 00 00 0F 01 09 FD FF FF FF FF"
            "FF FF FF FF 02 00 03 FD 1B 00 64 00 00 05 03 07"
            "02 00 01 FD 1C 00 64 00 FF 05 03 07 02 00 04 FD"
            "1E 00 00 00 00 05 03 07 02 00 05 FD 0D 00 03 00"
            "FF 09 03 07 02 00 06 FD 08 00 03 00 FF 09 03 07"
            "02 00 0F FD 3F 00 02 00 00 05 03 07 02 00 0A FD"
            "07 00 12 00 00 05 03 15 07 00 0D FD 00 00 02 00"
            "00 00 00 00 02 00 02 FD 00 00 0B 00 FF 05 0A 03"
            "02 00 0B FD 07 00 28 00 00 07 03 07 02 00 0C 08"
            "07 00 96 00 00 00 03 07 02 00 08 FD 07 00 96 00"
            "00 05 03 07 02 00 0E FD 00 00 01 00 00 05 00 06"
            "02 00 FE FD 28 00 0E 00 00 09 03 07 02 00 07 FD"
            "2A 00 0A 00 00 09 03 07"
        )

        BHAV_artInitSculpturesCommonHEX = (
            "42 48 41 56 00 00 00 A0 18 36 00 10 69 6E 69 74"
            "20 2D 20 73 63 75 6C 70 74 75 72 65 73 20 63 6F"
            "6D 6D 6F 6E 20 28 4D 6F 64 69 66 69 65 64 20 53"
            "65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 06 00"
            "00 00 00 00 00 00 00 00 0F 01 02 FD FF FF FF FF"
            "FF FF FF FF 02 00 05 FD 1B 00 FA 00 00 05 03 07"
            "02 00 03 FD 08 00 02 00 FF 09 03 07 02 00 04 FD"
            "21 00 00 00 FF 05 03 07 02 00 01 FD 1C 00 00 00"
            "FF 05 03 07 02 00 FE FD 28 00 0E 00 00 09 03 07"
        )

        # Door semi-global BHAVs - Copied from DoorGlobals - IDs are the original semi-global ID minus 2000
        # Init Door is the only Init - It is called from the Door's own BHAVs
        BHAV_doorInitDoorHEX = (
            "42 48 41 56 00 00 00 70 18 31 00 10 49 6E 69 74"
            "20 44 6F 6F 72 20 28 4D 6F 64 69 66 69 65 64 20"
            "53 65 6D 69 2D 47 6C 6F 62 29 20 2D 20 52 43 42"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 02 80 02 00"
            "00 04 00 00 01 00 00 00 02 00 FE FD 17 00 02 00"
            "FF 05 03 07 02 00 FE FD 08 00 03 00 FF 09 03 07"
        )

        # -------------- Variables and Lists ----------------------

        BHAV_mainID = []

        BHAV_cycle = bytearray.fromhex(BHAV_cycleHEX.replace(" ", ""))
        BHAV_dynInit = bytearray.fromhex(BHAV_dynInitHEX.replace(" ", ""))
        BHAV_objectNotSim = bytearray.fromhex(BHAV_objectNotSimHEX.replace(" ", ""))
        BHAV_addMyAttr = bytearray.fromhex(BHAV_addMyAttrHEX.replace(" ", ""))
        BHAV_addStackAttr = bytearray.fromhex(BHAV_addStackAttrHEX.replace(" ", ""))
        BHAV_stripMyAttr = bytearray.fromhex(BHAV_stripMyAttrHEX.replace(" ", ""))
        BHAV_stripStackAttr = bytearray.fromhex(BHAV_stripStackAttrHEX.replace(" ", ""))
        BHAV_refreshMy = bytearray.fromhex(BHAV_refreshMyHEX.replace(" ", ""))
        BHAV_refreshStack = bytearray.fromhex(BHAV_refreshStackHEX.replace(" ", ""))

        # Private Global Hex chunks stored into byte array variable
        BHAV_privSetMyGraphic = bytearray.fromhex(BHAV_privSetMyGraphicHEX.replace(" ", ""))
        BHAV_privSetStackGraphic = bytearray.fromhex(BHAV_privSetStackGraphicHEX.replace(" ", ""))
        BHAV_privSetMultiGraphic = bytearray.fromhex(BHAV_privSetMultiGraphicHEX.replace(" ", ""))
        BHAV_privSetSpriteFlag = bytearray.fromhex(BHAV_privSetSpriteFlagHEX.replace(" ", ""))
        BHAV_privTurnOffDynSprites = bytearray.fromhex(BHAV_privTurnOffDynSpritesHEX.replace(" ", ""))
        BHAV_privSetMultiSprite = bytearray.fromhex(BHAV_privSetMultiSpriteHEX.replace(" ", ""))

        # Original Global ID -> its private copy - Only the Globals that are called get written
        BHAV_privGlobalChunks = {
            256: BHAV_privSetMyGraphic,
            260: BHAV_privSetStackGraphic,
            277: BHAV_privSetMultiGraphic,
            308: BHAV_privSetSpriteFlag,
            429: BHAV_privTurnOffDynSprites,
            432: BHAV_privSetMultiSprite,
        }

        # Semi-Global Hex chunks converted into byte array lists - One per item type - Fromhex skips spaces by itself
        lightChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_lightInitStreetLampsHEX, BHAV_lightInitFloorHEX, BHAV_lightInitTableHEX, BHAV_lightInitWallHEX,
            BHAV_lightMainNonAnimateHEX, BHAV_lightAutoOnInsideHEX, BHAV_lightSetGraphicHEX, BHAV_lightAutoOnOutsideHEX,
            BHAV_lightUserPlaceHEX, BHAV_lightInitCeilingHEX, BHAV_lightMainAnimateHEX,
        )]
        counterChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_counterSetAdjHEX, BHAV_counterUpdateJustMeHEX, BHAV_counterDynamicUpdateHEX, BHAV_counterAlignHEX,
            BHAV_counterPrepareCoreHEX, BHAV_counterPrepareFunctionHEX, BHAV_counterPrepareLoopHEX,
            BHAV_counterTweakPrepareBeginHEX,
            BHAV_counterServingSurfaceFunctionHEX, BHAV_counterSurfaceFunctionHEX, BHAV_counterInitHEX,
            BHAV_counterMainHEX,
        )]
        phoneChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_phoneAnimAnswerPickUpHEX, BHAV_phoneAnimHangUpHEX, BHAV_phoneSetGraphicByStateHEX,
            BHAV_phoneAnimPickUpHEX, BHAV_phoneInteractionAnswerPhoneHEX, BHAV_phoneAutoCallCabHEX,
            BHAV_phoneTalkToPlugInHEX, BHAV_phoneInteractionCallFireDepartmentHEX,
            BHAV_phoneInteractionCallPoliceDepartmentHEX, BHAV_phoneRingHEX, BHAV_phoneMainHEX, BHAV_phoneInitCommonHEX,
            BHAV_phoneInitTableTopHEX, BHAV_phoneInitWallPhoneHEX, BHAV_phoneInitPhoneSaveHEX, BHAV_phoneCallServiceHEX,
            BHAV_phoneInteractionCallPluginHEX, BHAV_phoneInteractionCallForPartyHEX,
            BHAV_phoneInteractionCallForPizzaHEX, BHAV_phoneInteractionCallFriendHEX,
            BHAV_phoneInteractionCallGardenerHEX, BHAV_phoneInteractionCallMaidHEX,
            BHAV_phoneInteractionCallRepairmanHEX, BHAV_phoneInteractionNewCallFriendHEX,
            BHAV_phoneInteractionCallButlerHEX, BHAV_phoneInteractionCallMasseuseHEX,
        )]
        sofaChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_sofaInitCenter3TileHEX, BHAV_sofaInitLeft2TileHEX, BHAV_sofaInitLeft3TileHEX,
            BHAV_sofaInitRight2TileHEX, BHAV_sofaInitRight3TileHEX, BHAV_sofaInitCommonHEX,
        )]
        artChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_artInitPaintingCommonHEX, BHAV_artInitSculpturesCommonHEX,
        )]
        doorChunks = [bytearray.fromhex(chunk_hex) for chunk_hex in (
            BHAV_doorInitDoorHEX,
        )]

        BHAV_cycleID = BHAV_cycle[8:10] # bytearray(b'\x1b\xbc') Big Endian
        BHAV_dynInitID = BHAV_dynInit[8:10]
        BHAV_objectNotSimID = BHAV_objectNotSim[8:10]
        BHAV_addMyAttrID = BHAV_addMyAttr[8:10]
        BHAV_addStackAttrID = BHAV_addStackAttr[8:10]
        BHAV_stripMyAttrID = BHAV_stripMyAttr[8:10]
        BHAV_stripStackAttrID = BHAV_stripStackAttr[8:10]
        BHAV_refreshMyID = BHAV_refreshMy[8:10]
        BHAV_refreshStackID = BHAV_refreshStack[8:10]

        BHAV_semiGlobalID_list = []

        PALT_chunks = []
        SPR2_chunks = []
        DGRP_chunks = []

        mainFile_BHAV = []
        mainFile_CTSS = []
        mainFile_OBJD = []
        mainFile_OBJf = []
        mainFile_BMP = []
        mainFile_TTAB = []

        isLight = False
        isCounter = False
        isPhone = False
        isSofa = False
        isArt = False
        isDoor = False
        isAwning = False
        isFence = False

        isSingleTileObject = False
        isMultiTileObject = False

        needsDynamicInit = False
        needsObjectNotSim = False
        needsAddMyAttr = False
        needsAddStackAttr = False
        needsStripMyAttr = False
        needsStripStackAttr = False
        needsRefreshMy = False
        needsRefreshStack = False

        # -------------- Main File Copy ----------------------

        # Copies all data from main file that won't need to be altered into Main_copiedContent
        # Collects BHAV IDs in a list to check for conflicts with BHAV_cycleID
        # Collects main file OBJD and OBJf in a list for updating later
        while pos < len(main_fileContents):

            if pos + 8 > len(main_fileContents):
                raise ValueError(f"'{self.fileName_list[self.mainIdx]}' File ends in the middle of a chunk header.")

            chunkType = bytes(main_fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(main_fileContents[pos + 4:pos + 8], byteorder="big")
            chunkEnd = pos + chunkSize
            chunk = main_fileContents[pos:chunkEnd]

            if chunkSize <= 0:
                raise ValueError(
                    f"'{self.fileName_list[self.mainIdx]}' Contains an invalid chunk and may be corrupted."
                )

            # Detect global flags - Independent of the copy logic below
            if chunkType == b"GLOB":
                if b"LightGlobals" in chunk:
                    isLight = True
                elif b"CounterGlobals" in chunk:
                    isCounter = True
                elif b"PhoneGlobals" in chunk:
                    isPhone = True
                elif b"SofaGlobals" in chunk:
                    isSofa = True
                elif b"ArtGlobals" in chunk:
                    isArt = True
                elif b"DoorGlobals" in chunk:
                    isDoor = True


            # Awnings and Fence have no GLOB chunk - They are detected by BHAV chunk name instead
            AWNING_BHAV_NAMES = (b"init awnings", b"update all awnings", b"is stack object an awning")
            FENCE_BHAV_NAMES = (b"update all fences", b"is stack object a fence", b"set dynamic pieces for column")

            # Awning detection - Awnings have no GLOB so check the BHAV chunk name (header offset 12, null padded)
            if chunkType == b"BHAV":
                bhavName = bytes(chunk[12:76]).split(b"\x00")[0].lower()
                if any(word in bhavName for word in AWNING_BHAV_NAMES):
                    isAwning = True
                #     raise ValueError(
                #         f"Awning skipped: '{self.fileName_list[self.mainIdx]}' is a Awning, "
                #         f"and awnings can't be combined yet."
                #     )
                # Fences carry dynamic sprite pieces that this combiner can't renumber yet
                if any(word in bhavName for word in FENCE_BHAV_NAMES):
                    isFence = True
                #     raise ValueError(
                #         f"Fence skipped: '{self.fileName_list[self.mainIdx]}' is a fence, "
                #         f"and fences can't be combined yet."
                #     )

            if chunkType not in modifiedChunk_Types:
                Main_copiedContent += chunk
            elif chunkType == b"BHAV":
                BHAVid = bytes(chunk[8:10])
                BHAV_mainID.append(BHAVid)
                mainFile_BHAV.append(chunk)
            elif chunkType == b"CTSS":
                mainFile_CTSS.append(chunk)
            elif chunkType == b"OBJD":
                mainFile_OBJD.append(chunk)
            elif chunkType == b"OBJf":
                mainFile_OBJf.append(chunk)
            elif chunkType == b"BMP_":
                mainFile_BMP.append(chunk)
            elif chunkType == b"TTAB":
                mainFile_TTAB.append(chunk)

            pos = chunkEnd

        # Sofa, Art and Door semi-globals are only Inits - They are only copied if the Multi has Dynamic Sprites
        # Same skips as the Dynamic Init check below - Catalogue-only OBJDs are never placed in the world
        # Done after the chunk loop - The GLOB chunk comes before the OBJD chunks in the file
        for obj_chunk in mainFile_OBJD:
            if obj_chunk[206:208] == b'\x00\x00':
                continue  # No dynamic sprites

            # Catalogue-only OBJD (Sub Index -1) is never placed in the world
            if len(mainFile_OBJD) > 1 and obj_chunk[98:100] == b'\xFF\xFF':
                continue

            needsDynamicInit = True

        if not needsDynamicInit:
            isSofa = False
            isArt = False
            isDoor = False

        # Single tile objects have one OBJD, multi-tile objects need one per tile
        # OBJf count is no use here, some multi-tile objects only carry one
        if len(mainFile_OBJD) == 1:
            isSingleTileObject = True
        else:
            isMultiTileObject = True

        # ----------------- Chunk Getter ---------------------

        # Iterates through every Selected File and creates a nested list of chunks
        # Walks through fileContents to locate wanted types
        # Grabs data to the start of the next marker (or end of data)
        # Within the chunk type list the index of a files chunks will be the index of the file in fileContents_list

        for file_index, fileContents in enumerate(self.fileContents_list):
            file_DGRP = []
            file_PALT = []
            file_SPR2 = []

            pos = headerSize
            while pos < len(fileContents):

                if pos + 8 > len(fileContents):
                    raise ValueError(f"'{self.fileName_list[file_index]}' File ends in the middle of chunk header.")

                chunkType = bytes(fileContents[pos:pos + 4])
                chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
                chunkEnd = pos + chunkSize

                if chunkSize <= 0:
                    raise ValueError(
                        f"'{self.fileName_list[file_index]}' Contains an invalid chunk and may be corrupted."
                    )

                if chunkType == b"DGRP":
                    file_DGRP.append(fileContents[pos:chunkEnd])
                if chunkType == b"PALT":
                    file_PALT.append(fileContents[pos:chunkEnd])
                if chunkType == b"SPR2":
                    file_SPR2.append(fileContents[pos:chunkEnd])

                pos = chunkEnd

            # Every file needs at least one DGRP, PALT and SPR2
            required_chunks = (("DGRP", file_DGRP), ("PALT", file_PALT), ("SPR2", file_SPR2))
            missing_types = [name for name, chunks in required_chunks if not chunks]

            if missing_types:
                raise ValueError(
                    f"'{self.fileName_list[file_index]}' Has no {', '.join(missing_types)} chunks - "
                    f"It isn't a placeable object and can't be combined."
                )

            DGRP_chunks.append(file_DGRP)
            PALT_chunks.append(file_PALT)
            SPR2_chunks.append(file_SPR2)

        # ----------------- Chunk Sorter ---------------------

        # Sorts a files chunks in ascending order by ID 100, 200, 300 etc
        # Chunks can originally be stored in random order withing IFF files - IFFPencil2 sorts them for viewing
        # File Offset Calculator needs each file's DGRP list walked in ascending ID
        # Sorts only the inner per-file chunk list - DGRP_chunks' outer list (file order) untouched

        for file_DGRP in DGRP_chunks:
            file_DGRP.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        for file_PALT in PALT_chunks:
            file_PALT.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        for file_SPR2 in SPR2_chunks:
            file_SPR2.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        # ----------------- DGRP Padder ---------------------

        # Non-main files with fewer DGRP than the Main File get their DGRP list repeated up to the Main File's count
        # Runs after the Chunk Sorter so repeats follow ascending ID order - Sorting afterwards would group the copies
        # Repeats cycle in order - 2 DGRP needing 6 gives D1.1, D2.1, D1.2, D2.2, D1.3, D2.3
        # Every chunk in a padded file takes the matching internal offset of the Main File's DGRP
        # So the copies get unique IDs and land where the Main File's animation expects them
        # Only the Main File's DGRP map is used by the OBJD, so renumbering a non-main file's old IDs is safe
        # Files with the same or more DGRP than the Main File are left exactly as they were

        main_DGRP_count = len(DGRP_chunks[self.mainIdx])

        if main_DGRP_count:
            main_DGRP_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in DGRP_chunks[self.mainIdx]]
            main_DGRP_offsets = [old_id - main_DGRP_ids[0] for old_id in main_DGRP_ids]

            for file_index, file_DGRP in enumerate(DGRP_chunks):
                if file_index == self.mainIdx or not file_DGRP or len(file_DGRP) >= main_DGRP_count:
                    continue

                base_id = int.from_bytes(file_DGRP[0][8:10], byteorder="big")  # Lowest ID - Sorted ascending above
                original_DGRP = list(file_DGRP)
                padded_DGRP = []

                for i in range(main_DGRP_count):
                    # bytearray() makes a true copy so each repeat can carry its own ID
                    chunk = bytearray(original_DGRP[i % len(original_DGRP)])
                    padded_id = base_id + main_DGRP_offsets[i]

                    if padded_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[file_index]}': Padded DGRP ID {padded_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    chunk[8:10] = padded_id.to_bytes(2, byteorder="big")
                    padded_DGRP.append(chunk)

                DGRP_chunks[file_index] = padded_DGRP

        # ----------------- SPR2 Dynamic Sprite Range Scanner ---------------------

        # Reads each file's own OBJD for its Dynamic Sprite Base ID and Number of Dynamic Sprites
        # Every OBJD range is kept, a multi tile object can have a separate range per tile
        # Overlapping ranges merge into one, as tiles with bases 1502 and 1503 share nearly all sprites
        # file_dynamic_ranges[file_index] = [(first ID, count), ...] in ID order, empty if no dynamic sprites
        # Used by the Block Width Scanner and the SPR2 Offset Calculator

        file_dynamic_ranges = []

        for fileContents in self.fileContents_list:
            file_dynamic: list[tuple[int, int]] = []
            pos = headerSize

            while pos + 8 <= len(fileContents):
                chunkType = bytes(fileContents[pos:pos + 4])
                chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")

                if chunkSize <= 0:
                    break

                if chunkType == b"OBJD" and chunkSize >= 208:
                    objd_base = int.from_bytes(fileContents[pos + 204:pos + 206], byteorder="little")
                    objd_count = int.from_bytes(fileContents[pos + 206:pos + 208], byteorder="little")
                    if objd_base and objd_count:
                        file_dynamic.append((objd_base, objd_count))

                pos += chunkSize

            merged_ranges: list[tuple[int, int]] = []

            for range_start, range_count in sorted(file_dynamic):
                if merged_ranges and range_start < merged_ranges[-1][0] + merged_ranges[-1][1]:
                    range_end = max(merged_ranges[-1][0] + merged_ranges[-1][1], range_start + range_count)
                    merged_ranges[-1] = (merged_ranges[-1][0], range_end - merged_ranges[-1][0])
                else:
                    merged_ranges.append((range_start, range_count))

            file_dynamic_ranges.append(merged_ranges)

        # ----------------- Block Width Scanner ---------------------

        # Scans all chunks before mutation and checks the width between any single files multiple DGRP / SPR2 IDs
        # If the distance between IDs is greater than 1000 then the cushion to the next file is increased
        # Measures gap between file's lowest and highest ID - Blockwidth rounds up to clear the biggest gap

        # Default for Blockwidth - Longest amount of chunks is the floor to accomodate IDs for all chunks
        # Main File's dynamic ranges as offsets inside its block
        # Dynamic sprites of every file land at their range's offset plus their flag number
        main_lowest_SPR2 = int.from_bytes(SPR2_chunks[self.mainIdx][0][8:10], byteorder="big")
        main_dynamic_starts = [range_start - main_lowest_SPR2 for range_start, _ in file_dynamic_ranges[self.mainIdx]]
        length_offset = max((len(i) for chunks in (DGRP_chunks, PALT_chunks, SPR2_chunks) for i in chunks))
        shared_blockWidth = 1

        for chunk_list_group in (DGRP_chunks, SPR2_chunks):
            for file_index, file_chunks in enumerate(chunk_list_group):
                if not file_chunks:
                    continue

                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_chunks]
                base_id = old_ids[0]
                internal_offset = max(old_id - base_id for old_id in old_ids)

                # Dynamic sprites land past the Main File's base offset, which can be beyond the file's own spread
                if chunk_list_group is SPR2_chunks:
                    for range_number, (own_start, own_count) in enumerate(file_dynamic_ranges[file_index]):
                        if range_number >= len(main_dynamic_starts):
                            break

                        flags = [i - own_start for i in old_ids if own_start <= i < own_start + own_count]
                        if flags:
                            internal_offset = max(internal_offset, main_dynamic_starts[range_number] + max(flags))

                max_internal_offset = max(internal_offset, length_offset)

                if max_internal_offset < 1:
                    divisor = 1
                elif max_internal_offset < 10:
                    divisor = 10
                elif max_internal_offset < 100:
                    divisor = 100
                else:
                    divisor = 1000

                if max_internal_offset >= shared_blockWidth:
                    shared_blockWidth = ((max_internal_offset // divisor) + 1) * divisor

        # Check to ensure amount of chunks in total combined files will not exceed max_chunkID
        file_count = max(len(DGRP_chunks), len(PALT_chunks), len(SPR2_chunks))
        required_space = 100 + (file_count * shared_blockWidth)
        if required_space > max_chunkID:
            raise ValueError(
                f"Cannot fit {file_count} files at a {shared_blockWidth}-wide block "
                f"each - total space required ({required_space}) exceeds the maximum "
                f"allowed ({max_chunkID}). Reduce the number of files or check for a DGRP, "
                f"PALT, or SPR2 ID with an abnormally large gap in one file."
            )

        # -------------- BHAV ID Allocator ----------------------

        # One place that hands out every BHAV ID ReColbiner adds to the file
        # usedBHAV_ID holds every ID taken so far as ints - Main File BHAVs first, then every allocation adds to it
        # Injected BHAVs try the ID already in their chunk first (7100 / 7000 / 7001) then the first free ID in 5000-8191
        # To add another injected BHAV - Make its bytearray then add one row to BHAV_injected, nothing else here changes

        usedBHAV_ID = {int.from_bytes(i, byteorder="big") for i in BHAV_mainID}

        BHAV_injected = [
            ["cycle", BHAV_cycle],
            ["dynInit", BHAV_dynInit],
            ["objectNotSim", BHAV_objectNotSim],
            ["addMyAttr", BHAV_addMyAttr],
            ["addStackAttr", BHAV_addStackAttr],
            ["stripMyAttr", BHAV_stripMyAttr],
            ["stripStackAttr", BHAV_stripStackAttr],
            ["refreshMy", BHAV_refreshMy],
            ["refreshStack", BHAV_refreshStack],
        ]
        BHAV_injectedID = {}  # key -> allocated ID as 2 byte Big Endian

        for key, injected_chunk in BHAV_injected:
            default_id = int.from_bytes(injected_chunk[8:10], byteorder="big")
            for candidate in [default_id] + list(range(5000, 8192)):  # 5000-8191 inclusive
                if candidate not in usedBHAV_ID:
                    usedBHAV_ID.add(candidate)
                    injected_chunk[8:10] = candidate.to_bytes(2, byteorder="big")
                    BHAV_injectedID[key] = bytes(injected_chunk[8:10])
                    break
            else:
                raise ValueError("No free BHAV ID was available in range 5000-8191.")

        BHAV_cycleID = BHAV_injectedID["cycle"]
        BHAV_dynInitID = BHAV_injectedID["dynInit"]
        BHAV_objectNotSimID = BHAV_injectedID["objectNotSim"]
        BHAV_addMyAttrID = BHAV_injectedID["addMyAttr"]
        BHAV_addStackAttrID = BHAV_injectedID["addStackAttr"]
        BHAV_stripMyAttrID = BHAV_injectedID["stripMyAttr"]
        BHAV_stripStackAttrID = BHAV_injectedID["stripStackAttr"]
        BHAV_refreshMyID = BHAV_injectedID["refreshMy"]
        BHAV_refreshStackID = BHAV_injectedID["refreshStack"]

        if isLight:
            for c in lightChunks:
                BHAV_semiGlobalID_list.append(c[8:10])
        elif isCounter:
            for c in counterChunks:
                BHAV_semiGlobalID_list.append(c[8:10])
        elif isPhone:
            for c in phoneChunks:
                BHAV_semiGlobalID_list.append(c[8:10])
        elif isSofa:
            for c in sofaChunks:
                BHAV_semiGlobalID_list.append(c[8:10])
        elif isArt:
            for c in artChunks:
                BHAV_semiGlobalID_list.append(c[8:10])
        elif isDoor:
            for c in doorChunks:
                BHAV_semiGlobalID_list.append(c[8:10])

        # Semi-Globals keep their default IDs unless any are taken - Then the whole block moves to the first free run in 5000-8191
        if any(int.from_bytes(b, byteorder="big") in usedBHAV_ID for b in BHAV_semiGlobalID_list):
            count = len(BHAV_semiGlobalID_list)
            for start in range(5000, 8192 - count + 1):
                new_id_bytes = [i.to_bytes(2, byteorder="big") for i in range(start, start + count)]
                if not any(int.from_bytes(b, byteorder="big") in usedBHAV_ID for b in new_id_bytes):
                    break
            else:
                raise ValueError(f"No free block of {count} BHAV IDs was available in range 5000-8191.")

            BHAV_semiGlobalID_list = new_id_bytes

        for semiGlobal_ID in BHAV_semiGlobalID_list:
            usedBHAV_ID.add(int.from_bytes(semiGlobal_ID, byteorder="big"))

        # Old semi-global IDs, in the SAME order as lightChunks or counterChunks
        OLD_LIGHT_IDS = [8192, 8193, 8194, 8195, 8197, 8198, 8199, 8200, 8201, 8202, 8203]
        OLD_COUNTER_IDS = [8194, 8195, 8196, 8199, 8201, 8202, 8203, 8209, 8215, 8216, 8223, 8224]
        OLD_PHONE_IDS = [8193, 8196, 8198, 8203, 8208, 8221, 8222, 8256, 8263, 8277, 8284, 8299, 8300, 8301, 8302, 8307, 8309, 8311, 8312, 8313, 8314, 8315, 8316, 8325, 8330, 8332]
        OLD_SOFA_IDS = [8202, 8203, 8204, 8205, 8206, 8207]
        OLD_ART_IDS = [8193, 8198]
        OLD_DOOR_IDS = [8193]

        if isLight:
            assert len(OLD_LIGHT_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_LIGHT_IDS, BHAV_semiGlobalID_list)
            }
        elif isCounter:
            assert len(OLD_COUNTER_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_COUNTER_IDS, BHAV_semiGlobalID_list)
            }
        elif isPhone:
            assert len(OLD_PHONE_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_PHONE_IDS, BHAV_semiGlobalID_list)
            }
        elif isSofa:
            assert len(OLD_SOFA_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_SOFA_IDS, BHAV_semiGlobalID_list)
            }
        elif isArt:
            assert len(OLD_ART_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_ART_IDS, BHAV_semiGlobalID_list)
            }
        elif isDoor:
            assert len(OLD_DOOR_IDS) == len(BHAV_semiGlobalID_list)
            semiGlobalMap = {
                old: int.from_bytes(new, byteorder="big")
                for old, new in zip(OLD_DOOR_IDS, BHAV_semiGlobalID_list)
            }
        else:
            semiGlobalMap = {}

        # ----------------- BHAV Cycle Updater ---------------------

        # Updates the step between cycled graphics within the BHAV chunk to match shared_blockWidth
        # Step Default 1000 - Is stored as 2 byte Little-Endian at location BHAV_cycle[130:132]
        # Checks for Number of Attributes in mainFile_OBJD and updates Attribute location in BHAV_cycle
        # Checks for largest known Attribute and ensures new Attribute does not override objects core Attributes
        # BHAV_Attribute can equal OBJDs largest Attribute as long as numAttributes gets updated to BHAV_Attribute + 1
        # BHAV Attribute IDs start at 0 - Attribute 8 is 9th Attribute - OBJD lists total number of Attributes as 9

        # Check to ensure shared_blockWidth fits within the signed 2 byte space a BHAV parameter allows
        if shared_blockWidth > 0x7FFF:
            raise ValueError(
                f"shared_blockWidth ({shared_blockWidth}) exceeds the signed 2-byte field's "
                f"maximum (32767) used in the graphic-iteration BHAV."
            )

        BHAV_Attribute = 8 # Attribute IDs start at 0 so 9th Attribute is labelled Attribute 8

        for chunk in mainFile_OBJD:
            attribute = int.from_bytes(chunk[chunkHeaderSize + 116:chunkHeaderSize + 118], byteorder="little")
            if attribute >= 9 and attribute > BHAV_Attribute:
                BHAV_Attribute = attribute

        BHAV_cycle[130:132] = shared_blockWidth.to_bytes(2, byteorder="little")
        for pos in (118, 190, 214, 226, 322, 356):
            BHAV_cycle[pos:pos + 2] = BHAV_Attribute.to_bytes(2, byteorder="little")


        # ----------------- BHAV Attribute Retainers Updater ---------------------

        # Updates the Add, Strip and Refresh BHAVs with BHAV_Attribute - IDs were already written by the BHAV ID Allocator
        # Positions are the Attribute 8 data of each Attribute line - 2 byte Little-Endian same as BHAV_cycle
        # The My versions hold their two Attribute lines at lines 3 and 4 (bytes 130 and 142) - Lines 0 to 2 save Stack Object ID, point it at Me and check for a Sim
        # The Stack versions hold them at lines 1 and 2 (bytes 106 and 118) - Line 0 is the Sim check

        BHAV_attributeRetainers = [
            [BHAV_addMyAttr, (130, 142)],
            [BHAV_addStackAttr, (106, 118)],
            [BHAV_stripMyAttr, (130, 142)],
            [BHAV_stripStackAttr, (106, 118)],
            [BHAV_refreshMy, (130, 142)],
            [BHAV_refreshStack, (106, 118)],
        ]

        for helper_chunk, attribute_positions in BHAV_attributeRetainers:
            for attribute_pos in attribute_positions:
                helper_chunk[attribute_pos:attribute_pos + 2] = BHAV_Attribute.to_bytes(2, byteorder="little")

        # ----------------- BHAV SemiGlobal Updater ---------------------

        if isLight:
            for i, chunk in enumerate(lightChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)
        elif isCounter:
            for i, chunk in enumerate(counterChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)
        elif isPhone:
            for i, chunk in enumerate(phoneChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)
        elif isSofa:
            for i, chunk in enumerate(sofaChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)
        elif isArt:
            for i, chunk in enumerate(artChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)
        elif isDoor:
            for i, chunk in enumerate(doorChunks):
                chunk[8:10] = BHAV_semiGlobalID_list[i]
                mainFile_BHAV.append(chunk)

        # ----------------- Private Global Scanner ---------------------

        # Scans every BHAV that will go through the BHAV Changer (Semi-Globals included) for calls to the Globals with a private copy
        # Only called Globals get a private copy - 308 and 432 are only written when something calls them
        # 277 calls 260 for every tile so a private 277 always needs a private 260
        privGlobal_called = set()

        for chunk in mainFile_BHAV:
            if chunk[76:78] == b'\x03\x80':
                scan_lineCount = int.from_bytes(chunk[85:89], byteorder="little")
                scan_pos = 89
            else:
                scan_lineCount = int.from_bytes(chunk[78:80], byteorder="little")
                scan_pos = 88

            for n in range(scan_lineCount):
                scan_opcode = int.from_bytes(chunk[scan_pos + 12 * n:scan_pos + 12 * n + 2], byteorder="little")
                if scan_opcode in BHAV_privGlobalChunks:
                    privGlobal_called.add(scan_opcode)

        # Each private Global calls the Attribute Retainer BHAVs - Flag the ones it needs so they get written
        if 256 in privGlobal_called:
            needsStripMyAttr = needsAddMyAttr = needsRefreshMy = True
        if 260 in privGlobal_called:
            needsStripStackAttr = needsAddStackAttr = needsRefreshStack = True
        if 277 in privGlobal_called:
            needsStripStackAttr = needsAddStackAttr = needsRefreshStack = True
            privGlobal_called.add(260)
        if 308 in privGlobal_called or 429 in privGlobal_called or 432 in privGlobal_called:
            needsRefreshStack = True

        # ----------------- Private Global ID Allocator ---------------------

        # Each private copy tries its default ID first - 7000 + the original Global ID so 308 becomes 7308
        # Semi-Globals default to the 6000 range (6192-6332) so the two never overlap
        # If that ID is taken it falls back to the first free ID in 5000-8191
        # Avoids every BHAV in the Main File, the Cycle and Dynamic Init BHAVs and the Semi-Globals

        privGlobalMap = {}  # Original Global ID -> private copy ID

        for global_id in sorted(privGlobal_called):
            default_id = int.from_bytes(BHAV_privGlobalChunks[global_id][8:10], byteorder="big")
            for candidate in [default_id] + list(range(5000, 8192)):
                if candidate not in usedBHAV_ID:
                    usedBHAV_ID.add(candidate)
                    privGlobalMap[global_id] = candidate
                    break
            else:
                raise ValueError("No free BHAV ID was available in range 5000-8191.")

        # ----------------- Private Global Updater ---------------------

        # Updates each private copy with its allocated ID and BHAV_Attribute
        # Positions are the Attribute 8 data of each inserted Attribute line - 2 byte Little-Endian same as BHAV_cycle
        # Attribute 8 data of each remaining raw Attribute line - Only 308 and 432 still add Attribute 8 themselves
        privGlobal_attributePositions = {
            256: (),
            260: (),
            277: (),
            308: (106, 130, 154),
            429: (),
            432: (130, 154),
        }

        # Call lines to the Attribute Retainer BHAVs - (opcode position, helper ID) - Opcode is 2 byte Little-Endian at the start of the line
        privGlobal_helperCalls = {
            256: ((88, BHAV_stripMyAttrID), (112, BHAV_addMyAttrID), (136, BHAV_addMyAttrID), (148, BHAV_refreshMyID)),
            260: ((88, BHAV_stripStackAttrID), (112, BHAV_addStackAttrID), (136, BHAV_addStackAttrID), (148, BHAV_refreshStackID)),
            277: (),
            308: ((160, BHAV_refreshStackID),),
            429: ((232, BHAV_refreshStackID),),
            432: ((160, BHAV_refreshStackID),),
        }

        for global_id in privGlobalMap:
            BHAV_privGlobalChunks[global_id][8:10] = privGlobalMap[global_id].to_bytes(2, byteorder="big")
            for attribute_pos in privGlobal_attributePositions[global_id]:
                BHAV_privGlobalChunks[global_id][attribute_pos:attribute_pos + 2] = BHAV_Attribute.to_bytes(2, byteorder="little")
            for call_pos, helper_ID in privGlobal_helperCalls[global_id]:
                BHAV_privGlobalChunks[global_id][call_pos:call_pos + 2] = int.from_bytes(helper_ID, byteorder="big").to_bytes(2, byteorder="little")


        # Private 277 calls the private 260 on line 2 - Opcode is 2 byte Little-Endian at the start of the line
        if 277 in privGlobalMap:
            BHAV_privSetMultiGraphic[112:114] = privGlobalMap[260].to_bytes(2, byteorder="little")

        # Private 429 adds the block width to its set start flag - The placeholder 1000 sits at 202
        if 429 in privGlobalMap:
            BHAV_privTurnOffDynSprites[202:204] = shared_blockWidth.to_bytes(2, byteorder="little")



        # ----------------- DGRP Offset Calculator ---------------------

        # Every file's DGRP follows the Main File's numbering pattern - Only the Main File's BHAVs/animations are kept
        # So the Nth DGRP of any file (sorted ascending) takes the same internal offset as the Main File's Nth DGRP
        # Main with offsets 0, 1, 2 gives File 0 at 100, 101, 102 - File 1 at 110, 111, 112 (block width 10) etc
        # Files with more DGRP than the Main File put the extras in the unused offsets of the block (lowest first)
        # Block Width Scanner has already ensured the Main File's offsets and every file's DGRP count fit the block

        main_DGRP_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in DGRP_chunks[self.mainIdx]]
        main_DGRP_offsets = [old_id - main_DGRP_ids[0] for old_id in main_DGRP_ids]
        spare_offsets = [o for o in range(shared_blockWidth) if o not in set(main_DGRP_offsets)]

        DGRP_offsetMaps = []  # DGRP_offsetMaps[file_index][old_DGRP_id] = new_DGRP_id
        largest_DGRP_ID = 0

        for file_index, file_DGRP in enumerate(DGRP_chunks):
            offset_map = {}

            if file_DGRP:
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_DGRP]

                for position, old_id in enumerate(old_ids):
                    if not main_DGRP_offsets:
                        # Main File has no DGRP to copy a pattern from - Fall back to the file's own spacing
                        internal_offset = old_id - old_ids[0]
                    elif position < len(main_DGRP_offsets):
                        internal_offset = main_DGRP_offsets[position]
                    elif position - len(main_DGRP_offsets) < len(spare_offsets):
                        internal_offset = spare_offsets[position - len(main_DGRP_offsets)]
                    else:
                        raise ValueError(
                            f"'{self.fileName_list[file_index]}': {len(old_ids)} DGRP don't fit inside a "
                            f"{shared_blockWidth}-wide block alongside the Main File's DGRP pattern."
                        )

                    if internal_offset >= shared_blockWidth:
                        raise ValueError(
                            f"'{self.fileName_list[file_index]}': DGRP internal offset ({internal_offset}) "
                            f"is too large and would overlap the next file's ID block "
                            f"(offsets must stay under {shared_blockWidth})."
                        )

                    new_id = 100 + (file_index * shared_blockWidth) + internal_offset

                    if new_id > largest_DGRP_ID:
                        largest_DGRP_ID = new_id

                    if new_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[file_index]}': Calculated DGRP ID {new_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    offset_map[old_id] = new_id

            DGRP_offsetMaps.append(offset_map)

        # ----------------- PALT Offset Calculator ---------------------

        # Does not mirror DGRP File Offset Calculator - Simple sequential ID numbering system

        PALT_offsetMaps = []  # PALT_offsetMaps[file_index][old_PALT_id] = new_PALT_id

        for file_index, file_PALT in enumerate(PALT_chunks):
            offset_map = {}

            if file_PALT:
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_PALT]

                for i, old_id in enumerate(old_ids):
                    new_id = 100 + (file_index * shared_blockWidth) + i


                    if new_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[file_index]}': Calculated PALT ID {new_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    offset_map[old_id] = new_id

            PALT_offsetMaps.append(offset_map)

        # ----------------- SPR2 Offset Calculator ---------------------

        # Dynamic sprite flag is SPR2 ID minus Dynamic Base ID
        # A copied dynamic sprite must sit the same distance from the base as in the Main File
        # So each file's dynamic sprites take the Main File's base offset plus their own flag number
        # Every other sprite keeps its own offset from the file's lowest SPR2 ID
        # That keeps the file's own shape, and matches the Main File wherever the two agree
        # Main with offsets 105, 107 and a file with 105, 106, 107 keeps 106 in the gap
        # A sprite whose own offset is already taken by a dynamic sprite moves to a spare offset
        # Spare offsets run lowest first, outside the Main File's dynamic range before inside it
        # Main File needs no special case, its own offsets come out as a pure shift

        main_SPR2_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in SPR2_chunks[self.mainIdx]]
        main_SPR2_shift = (main_SPR2_ids[0] - 100) if main_SPR2_ids else 0  # Dynamic Base ID takes the same shift

        # Main File's dynamic ranges as offsets inside its block, empty if it has no Dynamic Base ID
        # Each file's Nth dynamic range pairs with the Main File's Nth dynamic range
        main_dynamic = file_dynamic_ranges[self.mainIdx]
        main_first_ID = main_SPR2_ids[0]
        main_zones = [range(s - main_first_ID, s - main_first_ID + c) for s, c in main_dynamic]
        main_zone = {offset for zone in main_zones for offset in zone}

        SPR2_offsetMaps = []  # SPR2_offsetMaps[file_index][old_SPR2_id] = new_SPR2_id
        largest_SPR2_offset = 0  # Highest internal offset any file uses - Sets how far the Dynamic Init wrapper loops

        for file_index, file_SPR2 in enumerate(SPR2_chunks):
            offset_map = {}

            if file_SPR2:
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_SPR2]
                own_dynamic = file_dynamic_ranges[file_index]  # Ranges past the Main File's count stay static
                file_name = self.fileName_list[file_index]
                internal_offsets = {}

                # Dynamic sprites first, they keep their flag number
                for range_number, (own_start, own_count) in enumerate(own_dynamic[:len(main_zones)]):
                    for old_id in old_ids:
                        if own_start <= old_id < own_start + own_count:
                            internal_offsets[old_id] = main_zones[range_number].start + (old_id - own_start)

                for old_id, internal_offset in internal_offsets.items():
                    if not 0 <= internal_offset < shared_blockWidth:
                        raise ValueError(
                            f"'{file_name}': Dynamic SPR2 {old_id} would take internal offset {internal_offset}, "
                            f"outside the {shared_blockWidth}-wide block. Its flag is too far from the Dynamic Base ID."
                        )

                if len(set(internal_offsets.values())) < len(internal_offsets):
                    raise ValueError(
                        f"'{file_name}': Two dynamic SPR2 would take the same internal offset. "
                        f"A dynamic range is longer than the Main File's and runs into the next range."
                    )

                taken = set(internal_offsets.values())

                # Everything else keeps its own offset from the file's lowest ID
                # Sprites whose own offset is taken, or too wide for the block, wait for a spare offset
                own_offsets = {old_id: old_id - old_ids[0] for old_id in old_ids if old_id not in internal_offsets}
                displaced = []

                for old_id, own_offset in own_offsets.items():
                    if own_offset < shared_blockWidth and own_offset not in taken:
                        internal_offsets[old_id] = own_offset
                    else:
                        displaced.append(old_id)

                if displaced:
                    unused = [o for o in range(shared_blockWidth)
                              if o not in taken and o not in own_offsets.values()]
                    spare = [o for o in unused if o not in main_zone] + [o for o in unused if o in main_zone]

                    if len(displaced) > len(spare):
                        raise ValueError(
                            f"'{file_name}': {len(old_ids)} SPR2 don't fit inside a "
                            f"{shared_blockWidth}-wide block."
                        )

                    for old_id, internal_offset in zip(displaced, spare):
                        internal_offsets[old_id] = internal_offset

                for old_id in old_ids:
                    internal_offset = internal_offsets[old_id]

                    new_id = 100 + (file_index * shared_blockWidth) + internal_offset

                    if new_id > max_chunkID:
                        raise ValueError(
                            f"'{file_name}': Calculated SPR2 ID {new_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    if internal_offset > largest_SPR2_offset:
                        largest_SPR2_offset = internal_offset

                    offset_map[old_id] = new_id

            SPR2_offsetMaps.append(offset_map)

        # ----------------- PALT Changer ---------------------

        # PALT ID changing - Iterate through list items - ID pulled from PALT_offsetMaps
        # Builds an old-ID ---> new-ID map per file in PALT_IDmaps a list of dictionaries
        # SPR2 can correctly repoint to their original PALT instead of assuming matching list position
        # PALT_IDmaps[file_index][old_PALT_id] = new_PALT_id

        PALT_IDmaps = []

        for file_index, file_PALT in enumerate(PALT_chunks):
            ID_map = {}
            file_offset_map = PALT_offsetMaps[file_index]

            for chunk_index, chunk in enumerate(file_PALT):
                oldPALT_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newPALT_ID = file_offset_map[oldPALT_ID]

                ID_map[oldPALT_ID] = newPALT_ID

                if newPALT_ID > max_chunkID:
                    self.append_output(
                        f"Error: PALT ID {newPALT_ID} out of bounds (max {max_chunkID}) "
                        f"at file_index={file_index}, chunk_index={chunk_index}",
                        is_error=True)
                    return None

                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newPALT_ID.to_bytes(2, byteorder="big")

                Main_copiedContent += chunk

            PALT_IDmaps.append(ID_map)

        # ----------------- SPR2 Changer ---------------------

        # SPR2 ID changing - Iterate through list items - ID pulled from SPR2_offsetMaps
        # Any PALT references inside the SPR2 are remapped through this file's PALT_IDmaps entry
        # So the SPR2 keeps pointing at the PALT palette it originally used
        # SPR2_IDmaps[file_index][old_SPR2_id] = new_SPR2_id

        SPR2_IDmaps = []
        NULL_PALT = 0xA3A3  # "Use default palette" marker - never a real PALT ID, leave untouched

        for file_index, file_SPR2 in enumerate(SPR2_chunks):
            ID_map = {}
            filePALT_map = PALT_IDmaps[file_index] if file_index < len(PALT_IDmaps) else {}
            file_offset_map = SPR2_offsetMaps[file_index]

            for chunk_index, chunk in enumerate(file_SPR2):
                oldSPR2_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newSPR2_ID = file_offset_map[oldSPR2_ID]

                ID_map[oldSPR2_ID] = newSPR2_ID

                if newSPR2_ID > max_chunkID:
                    self.append_output(
                        f"Error: SPR2 ID {newSPR2_ID} out of bounds (max {max_chunkID}) "
                        f"at file_index={file_index}, chunk_index={chunk_index}",
                        is_error=True)
                    return None

                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newSPR2_ID.to_bytes(2, byteorder="big")

                version = int.from_bytes(chunk[chunkHeaderSize:chunkHeaderSize + 4], byteorder='little')

                if version == 1000:
                    sprite_count = int.from_bytes(chunk[chunkHeaderSize + 4:chunkHeaderSize + 8], byteorder='little')
                    offset_table = []
                    offsetT_pos = chunkHeaderSize + 12  # Location of Offset Table

                    # Default PALT ID - 4 byte - remap using the ORIGINAL ID this field held
                    oldDefault_PALT = int.from_bytes(chunk[chunkHeaderSize +8:chunkHeaderSize +12], byteorder="little")
                    newDefault_PALT = filePALT_map.get(oldDefault_PALT, oldDefault_PALT)
                    chunk[chunkHeaderSize + 8:chunkHeaderSize + 12] = newDefault_PALT.to_bytes(4, byteorder="little")

                    # PALT IDs for each sprite - 2 bytes
                    # Minimum 3 Sprites - single rotation. One for each of three zoom level
                    # Maximum 12 Sprites - four cardinal rotation for each of three zoom levels
                    for i in range(sprite_count):
                        offset_table.append(int.from_bytes(chunk[offsetT_pos:offsetT_pos + 4], byteorder='little'))
                        offsetT_pos += 4

                        PALT_IDpos = chunkHeaderSize + offset_table[i] + 8  # Skip Width(2)+Height(2)+Flags(4)
                        oldSprite_PALT = int.from_bytes(chunk[PALT_IDpos:PALT_IDpos + 2], byteorder='little')

                        if oldSprite_PALT == NULL_PALT:
                            newSprite_PALT = NULL_PALT
                        else:
                            newSprite_PALT = filePALT_map.get(oldSprite_PALT, oldSprite_PALT)

                        chunk[PALT_IDpos:PALT_IDpos + 2] = newSprite_PALT.to_bytes(2, byteorder="little")

                elif version == 1001:
                    # Field order is swapped vs 1000: Default palette comes before Sprite count
                    oldDefault_PALT = int.from_bytes(chunk[chunkHeaderSize +4:chunkHeaderSize +8], byteorder="little")
                    newDefault_PALT = filePALT_map.get(oldDefault_PALT, oldDefault_PALT)
                    chunk[chunkHeaderSize + 4:chunkHeaderSize + 8] = newDefault_PALT.to_bytes(4, byteorder="little")

                    sprite_count = int.from_bytes(chunk[chunkHeaderSize + 8:chunkHeaderSize + 12], byteorder='little')

                    # No offset table in 1001
                    # Sprites are walked sequentially using each sprite's own "Sprite size" field
                    # Sprite size (Version 1001) - 4-byte integer specifying the size of sprite in bytes
                    # Sprite size excludes the Sprite version + Sprite size fields (each 4 bytes)
                    # So next sprite = this sprite's start + 8 + size
                    pos = chunkHeaderSize + 12
                    for i in range(sprite_count):
                        sprite_start = pos
                        sprite_size = int.from_bytes(chunk[pos + 4:pos + 8], byteorder='little')

                        # Palette sits after Sprite version(4) + Sprite size(4) + Width(2) + Height(2) + Flags(4)
                        PALT_IDpos = sprite_start + 16
                        oldSprite_PALT = int.from_bytes(chunk[PALT_IDpos:PALT_IDpos + 2], byteorder='little')

                        if oldSprite_PALT == NULL_PALT:
                            newSprite_PALT = NULL_PALT
                        else:
                            newSprite_PALT = filePALT_map.get(oldSprite_PALT, oldSprite_PALT)

                        chunk[PALT_IDpos:PALT_IDpos + 2] = newSprite_PALT.to_bytes(2, byteorder="little")

                        pos = sprite_start + 8 + sprite_size

                else:
                    raise ValueError(f"'{self.fileName_list[file_index]}': Unsupported SPR2 version {version}")

                Main_copiedContent += chunk

            SPR2_IDmaps.append(ID_map)

        # ----------------- DGRP Changer ---------------------

        # DGRP ID changing - Iterate through list items - ID Generated by enumerate counter
        # Builds an old-ID ---> new-ID map per file in DGRP_IDmaps a list of dictionaries
        # So the DGRP keeps pointing at the SPR2 sprite it originally used
        # DGRP_IDmaps[file_index][old_DGRP_id] = new_DGRP_id

        DGRP_IDmaps = []

        for file_index, file_DGRP in enumerate(DGRP_chunks):
            fileSPR2_map = SPR2_IDmaps[file_index] if file_index < len(SPR2_IDmaps) else {}
            file_offset_map = DGRP_offsetMaps[file_index]
            ID_map = {}

            for chunk_index, chunk in enumerate(file_DGRP):

                oldDGRP_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newDGRP_ID = file_offset_map[oldDGRP_ID]

                ID_map[oldDGRP_ID] = newDGRP_ID


                if newDGRP_ID > max_chunkID:
                    self.append_output(
                        f"Error: DGRP ID {newDGRP_ID} out of bounds (max {max_chunkID}) "
                        f"at file_index={file_index}, chunk_index={chunk_index}",
                        is_error=True)
                    return None


                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newDGRP_ID.to_bytes(2, byteorder="big")

                pos = chunkHeaderSize
                version = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                pos += 2

                if version in (20000, 20001):
                    image_count = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                    pos += 2
                elif version in (20003, 20004):
                    image_count = int.from_bytes(chunk[pos:pos + 4], byteorder="little")
                    pos += 4
                else:
                    raise ValueError(f"'{self.fileName_list[file_index]}': Unsupported DGRP version {version}")

                for i in range(image_count):

                    if version in (20000, 20001):
                        sprite_count = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                        pos += 2 + 1 + 1 # Sprite count(2) + Direction flags(1) + Zoom level(1)
                    else:  # 20003, 20004
                        pos += 4 + 4  # Direction flags(4) + Zoom level(4)
                        sprite_count = int.from_bytes(chunk[pos:pos + 4], byteorder="little")
                        pos += 4  # Sprite count(4)

                    for j in range(sprite_count):

                        if version in (20000, 20001):
                            pos += 2  # Type(2)
                            spr_idpos = pos
                            spr_idsize = 2
                            pos += spr_idsize  # SPR chunk ID
                            pos += 2 + 2 + 2 + 2
                            # SPR frame number(2) + Flags(2) + Sprite X offset(2) + Sprite Y offset(2)

                            if version == 20001:
                                pos += 4  # Object Z offset(4)

                        else:  # 20003, 20004
                            spr_idpos = pos
                            spr_idsize = 4
                            pos += spr_idsize  # SPR chunk ID
                            pos += 4 + 4 + 4 + 4 + 4
                            # SPR frame num(4) + Sprite X off(4) + Sprite Y off(4) + Object Z off(4) + Flags(4)

                            if version == 20004:
                                pos += 4 + 4  # Object X offset(4) + Object Y offset(4)

                        oldSPR2_ref = int.from_bytes(chunk[spr_idpos:spr_idpos + spr_idsize], byteorder="little")

                        # For if DRGRP had random value in Sprite ID location that had no corresponding SPR2
                        # This was for items wanting an invisible sprite on that direction - Seen in Cars
                        # New additions of SPR2 may fill that ID number causing random artifacts to show on that DGRP
                        if oldSPR2_ref in fileSPR2_map:
                            newSPR2_ref = fileSPR2_map[oldSPR2_ref]
                        else:
                            newSPR2_ref = 0

                        chunk[spr_idpos:spr_idpos + spr_idsize] = newSPR2_ref.to_bytes(spr_idsize, byteorder="little")

                Main_copiedContent += chunk

            DGRP_IDmaps.append(ID_map)

        # ----------------- Pre-OBJD & OBJf Scanners - BHAV ID Map ---------------

        # Retrieves User Placement BHAV before OBJD and OBJf Mutation
        # OBJD only owns it when 120:122 is zero, otherwise it lives in the OBJf (entry 11 -> [138:140])
        userplacement_BHAVID_Set = set()
        for obj_chunk in mainFile_OBJD:
            if obj_chunk[120:122] == b'\x00\x00':
                userplacement_id = int.from_bytes(obj_chunk[172:174], byteorder="little")
                if userplacement_id != 0:
                    userplacement_BHAVID_Set.add(semiGlobalMap.get(userplacement_id, userplacement_id))
        for obj_chunk in mainFile_OBJf:
            userplacement_id = int.from_bytes(obj_chunk[138:140], byteorder="little")
            if userplacement_id != 0:
                userplacement_BHAVID_Set.add(semiGlobalMap.get(userplacement_id, userplacement_id))


        # Any OBJD with a Dynamic Sprite Count means the "turn on all dynamic sprites" BHAV is added
        # The object's Init BHAV calls it first (see Init call in the BHAV Changer loop)
        # OBJD with 120:122 zero uses its own function table, so its Init is at 162
        # Otherwise it lives in the OBJf (Init 94) - An OBJf belongs to the OBJD sharing its chunk ID
        # Init is looked up after semiGlobalMap so a copied light / counter Init gives its new private ID
        # The set holds every Init of a dynamic sprite object - The BHAV changer only ever finds the ones that are in the file
        dynamicsprite_initBHAVID_Set = set()
        dynamic_objd_ids = set()
        copiedPrivate_BHAV_IDs = {int.from_bytes(c[8:10], byteorder="big") for c in mainFile_BHAV}

        objf_by_id = {}
        for objf_chunk in mainFile_OBJf:
            objf_by_id.setdefault(int.from_bytes(objf_chunk[8:10], byteorder="big"), []).append(objf_chunk)

        for obj_chunk in mainFile_OBJD:
            if obj_chunk[206:208] == b'\x00\x00':
                continue  # No dynamic sprites

            # Catalogue-only OBJD (Sub Index -1) is never placed in the world
            if len(mainFile_OBJD) > 1 and obj_chunk[98:100] == b'\xFF\xFF':
                continue

            needsDynamicInit = True

            dynamic_objd_ids.add(int.from_bytes(obj_chunk[8:10], byteorder="big"))

            if obj_chunk[120:122] == b'\x00\x00':
                init_ids = [int.from_bytes(obj_chunk[162:164], byteorder="little")]
            else:
                objd_id = int.from_bytes(obj_chunk[8:10], byteorder="big")
                init_ids = [int.from_bytes(f[94:96], byteorder="little") for f in objf_by_id.get(objd_id, [])]

            for init_id in init_ids:
                dynamicsprite_initBHAVID_Set.add(semiGlobalMap.get(init_id, init_id))  # 0 = no Init

        # Inits that are not BHAVs in the file (Global, Semi-Global, missing or dangling) get their own copy of the wrapper
        # The copy ends by calling the original Init - IDs are chosen here, before the OBJD / OBJf loops,
        # because those loops repoint the Init slot at the copy
        dynInit_copyMap = {}  # original Init ID -> ID of its wrapper copy
        dynInit_int = int.from_bytes(BHAV_dynInitID, byteorder="big")

        for init_id in sorted(dynamicsprite_initBHAVID_Set - copiedPrivate_BHAV_IDs):
            if init_id == 0:
                dynInit_copyMap[0] = dynInit_int  # No Init to call - The plain wrapper does
                continue
            # Starts just above the wrapper's own ID so the copies stay next to it - Wraps round if the top is full
            for candidate in list(range(dynInit_int + 1, 8192)) + list(range(5000, dynInit_int)):
                if candidate not in usedBHAV_ID:
                    usedBHAV_ID.add(candidate)
                    dynInit_copyMap[init_id] = candidate
                    break
            else:
                raise ValueError("No free BHAV ID was available in range 5000-8191.")

        # Error message checking to ensure Preserved BHAV is a Private BHAV that can be altered
        mainFile_BHAV_IDs = {int.from_bytes(c[8:10], byteorder="big") for c in mainFile_BHAV}
        # A User Placement ID with no BHAV in the file is treated as empty
        # Its slot gets Change Graphic instead
        userplacement_missingSet = set()
        for userplacement_id in sorted(userplacement_BHAVID_Set):
            if not 4096 <= userplacement_id <= 8191:
                raise ValueError(
                    f"'{self.fileName_list[self.mainIdx]}' cannot be combined: its User Placement function "
                    f"(BHAV {userplacement_id}) is a "
                    f"{'global' if userplacement_id < 4096 else 'semi-global'} function. "
                    f"Globals and semi-globals are held by the game, not the object, so the "
                    f"Change Graphic call cannot be added to them. Only object-owned (private) functions "
                    f"in the range 4096-8191 are supported."
                )
            if userplacement_id not in mainFile_BHAV_IDs:
                userplacement_missingSet.add(userplacement_id)
                userplacement_BHAVID_Set.discard(userplacement_id)

        OBJD_TREE_OFFSETS = (
            86, 88, 100, 110, 118, 124, 126, 128, 130, 132, 134, 136, 138, 140, 142,
            162, 164, 166, 170, 172, 176, 180, 182, 186, 194, 196, 200, 224, 232, 236
        )

        # ----------------- TTAB Tree Scan ---------------------

        # Reads every TTAB before the User Placement Copy so any BHAV that an interaction calls can be seen as shared
        # TTAB data starts after the chunk header - Interaction count 2 bytes - Version 2 bytes (Little Endian)
        # Action Tree and Check Tree are always the first two fields of every interaction
        # Versions 7 and 8 are plain Little Endian - 128 bytes per interaction - Action Tree at +0 and Check Tree at +2
        # Versions 9 and 10 have a Compression code byte at byte 4 then ONE bit stream (Most Significant Bit first)
        # so there are no fixed byte locations and the stream has to be read field by field from the start
        # Bit stream field = a 0 bit for a value of 0 - Otherwise a 1 bit then a 2 bit width code then a signed value of that width
        # 2 byte fields use widths 5, 8, 13, 16 - 4 byte fields use widths 6, 11, 21, 32
        # Interaction fields in order: Action, Check, Motive Count, Flags, TTAs Index, Atten Code, Atten Value, Threshold, Join
        # followed by Motive Count x (Min, Max, Personality)

        TTAB_WIDTHS_2 = (5, 8, 13, 16)
        TTAB_WIDTHS_4 = (6, 11, 21, 32)
        TTAB_BASE_FIELDS = 9  # Fields in an interaction before the motive entries
        # Bytes per interaction for the plain Little Endian versions
        # Action Tree is at +0 and Check Tree at +2 in every one of them
        TTAB_FIXED_STRIDE = {2: 44, 3: 44, 5: 60, 7: 128, 8: 128}

        ttabFields_list = []      # Per TTAB chunk - [value, widths] of every field in stream order - None if not a bit stream
        ttabTreeFields_list = []  # Per TTAB chunk - Indexes in its fields of every Action Tree and Check Tree
        ttabTreeIDs = set()       # Every Action Tree and Check Tree the TTABs call - After the semi-global remap

        for chunk in mainFile_TTAB:

            ttabData = chunk[chunkHeaderSize:]
            interactionCount = int.from_bytes(ttabData[0:2], byteorder="little")
            ttabVersion = int.from_bytes(ttabData[2:4], byteorder="little")
            ttabFields = None
            ttabTreeFields = []

            if interactionCount > 0:

                if ttabVersion in TTAB_FIXED_STRIDE:
                    ttabStride = TTAB_FIXED_STRIDE[ttabVersion]
                    if len(ttabData) != 4 + interactionCount * ttabStride:
                        raise ValueError(
                            f"'{self.fileName_list[self.mainIdx]}' has a TTAB chunk with an unexpected size, "
                            f"so its interaction Action and Check Trees could not be read."
                        )
                    for interaction in range(interactionCount):
                        for offset in (chunkHeaderSize + 4 + ttabStride * interaction, chunkHeaderSize + 6 + ttabStride * interaction):
                            treeID = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                            ttabTreeIDs.add(semiGlobalMap.get(treeID, treeID))

                elif ttabVersion in (9, 10):
                    streamBits = "".join(format(byte, "08b") for byte in ttabData[5:])
                    ttabValid = False

                    # Version 10 has an extra 4 byte field that is not confirmed to sit per interaction or per motive
                    # Both layouts are tried - Only the layout whose bit stream ends cleanly on a byte boundary is accepted
                    for unknownPerMotive in ((False, True) if ttabVersion == 10 else (False,)):

                        ttabFields = []      # [value, widths] of every field in stream order
                        ttabTreeFields = []  # Indexes in ttabFields of every Action Tree and Check Tree
                        ttabBitPos = 0
                        interaction = 0
                        fieldNo = 0          # Field number within the current interaction
                        interactionFields = TTAB_BASE_FIELDS
                        ttabValid = True

                        while interaction < interactionCount:

                            # Width table of the field about to be read
                            if fieldNo < 2:
                                ttabWidths = TTAB_WIDTHS_2
                            elif fieldNo < TTAB_BASE_FIELDS:
                                ttabWidths = TTAB_WIDTHS_4
                            elif ttabVersion == 10 and unknownPerMotive and (fieldNo - TTAB_BASE_FIELDS) % 4 == 3:
                                ttabWidths = TTAB_WIDTHS_4
                            elif ttabVersion == 10 and not unknownPerMotive and fieldNo == interactionFields - 1:
                                ttabWidths = TTAB_WIDTHS_4
                            else:
                                ttabWidths = TTAB_WIDTHS_2

                            # Read one field - A 0 bit is a value of 0 - A 1 bit is followed by a 2 bit width code then the value
                            if ttabBitPos >= len(streamBits):
                                ttabValid = False
                                break
                            if streamBits[ttabBitPos] == "0":
                                ttabValue = 0
                                ttabBitPos += 1
                            else:
                                if ttabBitPos + 3 > len(streamBits):
                                    ttabValid = False
                                    break
                                ttabWidth = ttabWidths[int(streamBits[ttabBitPos + 1:ttabBitPos + 3], 2)]
                                if ttabBitPos + 3 + ttabWidth > len(streamBits):
                                    ttabValid = False
                                    break
                                ttabValue = int(streamBits[ttabBitPos + 3:ttabBitPos + 3 + ttabWidth], 2)
                                if ttabValue >> (ttabWidth - 1):
                                    ttabValue -= 1 << ttabWidth  # Two's complement - Values are signed
                                ttabBitPos += 3 + ttabWidth

                            if fieldNo < 2:
                                ttabTreeFields.append(len(ttabFields))
                            ttabFields.append([ttabValue, ttabWidths])

                            # Motive Count is the 3rd field - It sets how many fields are left in this interaction
                            if fieldNo == 2:
                                if not 0 <= ttabValue <= 64:
                                    ttabValid = False
                                    break
                                if ttabVersion == 10 and unknownPerMotive:
                                    interactionFields = TTAB_BASE_FIELDS + ttabValue * 4
                                elif ttabVersion == 10:
                                    interactionFields = TTAB_BASE_FIELDS + ttabValue * 3 + 1
                                else:
                                    interactionFields = TTAB_BASE_FIELDS + ttabValue * 3

                            fieldNo += 1
                            if fieldNo == interactionFields:
                                interaction += 1
                                fieldNo = 0
                                interactionFields = TTAB_BASE_FIELDS

                        # Clean end = 0 to 7 bits of zero padding left over
                        if ttabValid and (len(streamBits) - ttabBitPos >= 8 or "1" in streamBits[ttabBitPos:]):
                            ttabValid = False

                        if ttabValid:
                            break

                    if not ttabValid:
                        raise ValueError(
                            f"'{self.fileName_list[self.mainIdx]}' has a TTAB chunk that could not be read, "
                            f"so its interaction Action and Check Trees could not be read."
                        )

                    for fieldIndex in ttabTreeFields:
                        treeID = ttabFields[fieldIndex][0] & 0xFFFF  # Stream values are signed - Trees are unsigned
                        ttabTreeIDs.add(semiGlobalMap.get(treeID, treeID))

                else:
                    raise ValueError(
                        f"'{self.fileName_list[self.mainIdx]}' has a TTAB chunk of version {ttabVersion}, "
                        f"which is not supported, so its interaction Action and Check Trees could not be read."
                    )

            ttabFields_list.append(ttabFields)
            ttabTreeFields_list.append(ttabTreeFields)

        # ----------------- User Placement Copy ---------------------

        # A User Placement BHAV that is reached any other way would also run Change Graphic there
        # Shared means another BHAV calls it or a tree other than User Placement points at it
        # Shared ones get a copy that only the User Placement slot calls - Everything else keeps the original
        # Every object is handled the same - Single and Multi Tile, OBJD and OBJf
        # IDs are chosen here, before the OBJD / OBJf loops, because those loops repoint the User Placement slot
        placement_copyMap = {}  # original User Placement ID -> ID of its copy
        sharedPlacement_IDs = set()

        for chunk in mainFile_BHAV:
            chunk_id = int.from_bytes(chunk[8:10], byteorder="big")
            lineStart = 89 if chunk[76:78] == b'\x03\x80' else 88
            for linePos in range(lineStart, len(chunk) - 11, 12):
                called_id = int.from_bytes(chunk[linePos:linePos + 2], byteorder="little")
                called_id = semiGlobalMap.get(called_id, called_id)
                if called_id != chunk_id and called_id in userplacement_BHAVID_Set:
                    sharedPlacement_IDs.add(called_id)

        for obj_chunk in mainFile_OBJD:
            if obj_chunk[120:122] == b'\x00\x00':
                for offset in OBJD_TREE_OFFSETS:
                    treeID = int.from_bytes(obj_chunk[offset:offset + 2], byteorder="little")
                    treeID = semiGlobalMap.get(treeID, treeID)
                    if offset != 172 and treeID in userplacement_BHAVID_Set:
                        sharedPlacement_IDs.add(treeID)

        for obj_chunk in mainFile_OBJf:
            entryCount = int.from_bytes(obj_chunk[88:92], byteorder="little")
            for entry in range(min(entryCount, (len(obj_chunk) - 92) // 4)):
                for offset in (92 + 4 * entry, 94 + 4 * entry):
                    treeID = int.from_bytes(obj_chunk[offset:offset + 2], byteorder="little")
                    treeID = semiGlobalMap.get(treeID, treeID)
                    if offset != 138 and treeID in userplacement_BHAVID_Set:
                        sharedPlacement_IDs.add(treeID)

        # Interactions call their Action and Check Trees from the TTAB
        for treeID in ttabTreeIDs:
            if treeID in userplacement_BHAVID_Set:
                sharedPlacement_IDs.add(treeID)

        mainFile_BHAV_byID = {int.from_bytes(c[8:10], byteorder="big"): c for c in mainFile_BHAV}
        for placement_id in sorted(sharedPlacement_IDs):
            for candidate in range(5000, 8192):
                if candidate not in usedBHAV_ID:
                    usedBHAV_ID.add(candidate)
                    break
            else:
                raise ValueError("No free BHAV ID was available in range 5000-8191.")

            placement_copy = bytearray(mainFile_BHAV_byID[placement_id])
            placement_copy[8:10] = candidate.to_bytes(2, byteorder="big")
            mainFile_BHAV.append(placement_copy)
            placement_copyMap[placement_id] = candidate

            # Only the copy takes Change Graphic - The original is left as it was
            userplacement_BHAVID_Set.discard(placement_id)
            userplacement_BHAVID_Set.add(candidate)

        # ----------------- OBJD Changer ---------------------

        # OBJD is only ever taken from the Main File
        # So only the Main File's DGRP map (index 0) is relevant for remapping Base Graphic ID
        # Updates Number of Graphics and Number of Attributes in OBJD chunks
        # Default is 8 Attributes - changing to 9 ensures current graphic always stored in novel Attribute
        # If there are no OBJf chunks update Old Function Table in OBJD with BHAV call

        # OBJD_TREE_OFFSETS = (
        #     86, 88, 100, 110, 118, 124, 126, 128, 130, 132, 134, 136, 138, 140, 142,
        #     162, 164, 166, 170, 172, 176, 180, 182, 186, 194, 196, 200, 224, 232, 236
        # )

        main_file_DGRP_map = DGRP_IDmaps[0] if DGRP_IDmaps else {}
        main_file_SPR2_map = SPR2_IDmaps[0] if SPR2_IDmaps else {}

        numGraphics = len(self.fileContents_list) * shared_blockWidth  # Must be greater than distance from Base ID
        numAttributes = BHAV_Attribute + 1  # BHAV Attribute starts at 0 so Attribute 8 is 9th Attribute

        dynamicBase_IDs = []
        zero = 0

        for chunk_index, chunk in enumerate(mainFile_OBJD):

            if numGraphics > max_chunkID:
                self.append_output(
                    f"Error: Number of Graphics {len(self.fileContents_list)} out of bounds. Try less objects ",
                    is_error=True)
                return None

            old_base_graphic_id = int.from_bytes(chunk[chunkHeaderSize + 6:chunkHeaderSize + 8], byteorder="little")

            if chunk[chunkHeaderSize + 22:chunkHeaderSize + 24] == b"\xFF\xFF" and old_base_graphic_id == 0:
                # Catalogue Only OBJD Some multi-tile objects carry - No matching DGRP - Leave as 0
                new_base_graphic_id = 0
            elif old_base_graphic_id in main_file_DGRP_map:
                new_base_graphic_id = main_file_DGRP_map[old_base_graphic_id]
            # elif old_base_graphic_id not in main_file_DGRP_map and old_base_graphic_id == 128:
            #     # 128 is a common reoccurring value in Base Graphic ID - Research what it signifies
            #     new_base_graphic_id = 128
            else:
                # In cases where old_base_graphic_id was never intentionally mapped to a DGRP
                # Keep it above possible ID range - Max possible ID equals numGraphics - Previously tried 0
                # This prevents leaving the stale ID which may now collide with a reused new ID
                new_base_graphic_id = largest_DGRP_ID + 1

            chunk[chunkHeaderSize + 6:chunkHeaderSize + 8] = new_base_graphic_id.to_bytes(2, byteorder="little")
            chunk[chunkHeaderSize + 116:chunkHeaderSize + 118] = numAttributes.to_bytes(2, byteorder="little")

            old_NumGraphics = chunk[84:86]
            old_NumDynamicSprite = chunk[206:208]

            # Number of Graphics - Replace Initial Depreciation with Number of Graphics
            chunk[84:86] = numGraphics.to_bytes(2, byteorder="little")
            chunk[146:148] = old_NumGraphics

            # Dynamic Sprites - Replace Daily Depreciation with Number of Dynamic Sprites
            if chunk[206:208] != zero.to_bytes(2, byteorder="little"):
                chunk[206:208] = numGraphics.to_bytes(2, byteorder="little")
            chunk[148:150] = old_NumDynamicSprite

            # Dynamic Sprite Base ID - Remapped through the main file's SPR2 map (it is an SPR2 ID)
            # Dynamic Sprite Base ID - Shifted by the same amount as every Main File SPR2 (it is an SPR2 ID)
            # Does not need to match an SPR2 chunk - A base that sits in a gap of the sprite IDs still keeps its distance to them
            old_dynamic_base_id = int.from_bytes(chunk[204:206], byteorder="little")
            if old_dynamic_base_id != 0:
                if old_dynamic_base_id in main_file_SPR2_map:
                    new_dynamic_base_id = main_file_SPR2_map[old_dynamic_base_id]
                else:
                    # Base sits in a gap or outside the sprite IDs - same shift as every sprite, never below 100
                    new_dynamic_base_id = max(1, old_dynamic_base_id - main_SPR2_shift)
                dynamicBase_IDs.append(new_dynamic_base_id)
                chunk[204:206] = new_dynamic_base_id.to_bytes(2, byteorder="little")

            if chunk[120:122] == zero.to_bytes(2, byteorder="little"):
                # Potential second prerequisite - not_useOBJfTable = 0
                # chunk[120:122] == not_useOBJfTable.to_bytes(2, byteorder="little")

                # Remap any Old Function Table tree that points at a copied semi-global
                # Main 86 - Init 162 - Placement 164 - User Pickup 166 - Load 170 - User Placement 172 - Pickup 224
                for offset in OBJD_TREE_OFFSETS:
                    treeID = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                    if treeID in semiGlobalMap:
                        chunk[offset:offset + 2] = semiGlobalMap[treeID].to_bytes(2, byteorder="little")

                init_id = int.from_bytes(chunk[162:164], byteorder="little")
                if old_NumDynamicSprite != zero.to_bytes(2, byteorder="little") and init_id in dynInit_copyMap:
                    chunk[162:164] = dynInit_copyMap[init_id].to_bytes(2, byteorder="little")

                # Must be placed after remap in order to get updated userplacement BHAV ID
                # Only the User Placement slot is repointed at its copy - Any other caller keeps the original
                placement_id = int.from_bytes(chunk[172:174], byteorder="little")
                if placement_id in placement_copyMap:
                    chunk[172:174] = placement_copyMap[placement_id].to_bytes(2, byteorder="little")

                # Change Graphic is only put in the User Placement slot when the object had none
                # A slot pointing at a BHAV missing from the file counts as none
                # Otherwise the slot keeps the original (or copy) BHAV and that BHAV calls Change Graphic
                if chunk[172:174] == zero.to_bytes(2, byteorder="little") or placement_id in userplacement_missingSet:
                    BHAV_int = int.from_bytes(BHAV_cycleID, byteorder="big")  # Returns int value of BHAV_cycleID eg.7100
                    BHAV_IDle = BHAV_int.to_bytes(2, byteorder="little")  # bytes(b'\xbc\x1b') Little Endian
                    chunk[172:174] = BHAV_IDle


            # # FOR PERSONAL USE - Uncomment Me
            # # Price changing script - Will mass change prices of all combined items to set value
            # chunk[112:114] = b"\x01\x00"  # Rocks Price $1
            # chunk[144:146] = b"\x01\x00"  # Rocks Sale
            # chunk[146:148] = b"\x01\x00"  # Rocks Deprecation
            # chunk[148:150] = b"\x01\x00"  # Rocks Deprecation
            # chunk[150:152] = b"\x01\x00"  # Rocks Deprecation
            # chunk[152:154] = b"\x01\x00"  # Rocks Deprecation
            # # Category changing script - Will mass change category of all combined items to set category
            # # Build: 00 None - 01 Door - 02 Window - 03 Stair - 04 Plants - 05 Fireplace - 06 Column Fence - 07 Pool
            # chunk[214:216] = b"\x04\x00"
            # # Buy: Room Flags
            # # 01 Kitchen - 02 Bedroom - 04 Bathroom - 08 Family - 10 Outside - 20 Dining - 40 Misc - 80 Study
            # chunk[154:156] = b"\x00\x00"
            # # Buy: Function Flags
            # # 01 Seating - 02 Surfaces - 04 Appliances - 08 Electronics - 10 Plumbing - 20 Decorative - 40 General - 80 Lighting
            # chunk[156:158] = b"\x00\x00"
            # # Buy: Sub-Function - Category Flags (HD+)
            # #
            # chunk[264:266] = b"\x00\x00"
            # # Buy: Unknown HD Value 1 (HD For Hot Date?)
            # #
            # chunk[266:268] = b"\x00\x00"

            Main_copiedContent += chunk

        # ----------------- OBJf Changer ---------------------

        # Updating OBJf to call BHAV on user placement
        # Bytes 138 and 139 are location of User Placement Tree
        # OBJf data in Little Endian - BHAV_cycleID in Big Endian - Converts to Little Endian

        for chunk in mainFile_OBJf:

            # Remap any OBJf entry check tree or action tree that points at a copied semi-global
            # OBJf entries start at 92 and are 4 bytes each - Check tree first then action tree
            entryCount = int.from_bytes(chunk[88:92], byteorder="little")
            for entry in range(min(entryCount, (len(chunk) - 92) // 4)):
                for offset in (92 + 4 * entry, 94 + 4 * entry):
                    treeID = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                    if treeID in semiGlobalMap:
                        chunk[offset:offset + 2] = semiGlobalMap[treeID].to_bytes(2, byteorder="little")

            init_id = int.from_bytes(chunk[94:96], byteorder="little")
            if int.from_bytes(chunk[8:10], byteorder="big") in dynamic_objd_ids and init_id in dynInit_copyMap:
                chunk[94:96] = dynInit_copyMap[init_id].to_bytes(2, byteorder="little")

            # Must be placed after remap in order to get updated userplacement BHAV ID
            # Only the User Placement slot is repointed at its copy - Any other caller keeps the original
            placement_id = int.from_bytes(chunk[138:140], byteorder="little")
            if placement_id in placement_copyMap:
                chunk[138:140] = placement_copyMap[placement_id].to_bytes(2, byteorder="little")

            # Change Graphic is only put in the User Placement slot when the object had none
            # A slot pointing at a BHAV missing from the file counts as none
            if chunk[138:140] == zero.to_bytes(2, byteorder="little") or placement_id in userplacement_missingSet:
                BHAV_int = int.from_bytes(BHAV_cycleID, byteorder="big")  # Returns int value of BHAV_cycleID eg.7100
                BHAV_IDle = BHAV_int.to_bytes(2, byteorder="little")  # bytes(b'\xbc\x1b') Little Endian
                chunk[138:140] = BHAV_IDle


            Main_copiedContent += chunk

        # ----------------- TTAB Changer ---------------------

        # Remaps any Action Tree or Check Tree that points at a copied semi-global to its new private copy
        # Trees are only ever remapped through semiGlobalMap - Never to a User Placement copy
        # So an interaction that calls a User Placement BHAV keeps the original which does not call Change Graphic
        # The TTAB chunks were read in the TTAB Tree Scan

        for ttabIndex, chunk in enumerate(mainFile_TTAB):

            ttabData = chunk[chunkHeaderSize:]
            interactionCount = int.from_bytes(ttabData[0:2], byteorder="little")
            ttabVersion = int.from_bytes(ttabData[2:4], byteorder="little")

            # Nothing to remap if there are no interactions or no copied semi-globals
            if interactionCount > 0 and len(semiGlobalMap) > 0:

                if ttabVersion in TTAB_FIXED_STRIDE:
                    ttabStride = TTAB_FIXED_STRIDE[ttabVersion]
                    for interaction in range(interactionCount):
                        for offset in (chunkHeaderSize + 4 + ttabStride * interaction, chunkHeaderSize + 6 + ttabStride * interaction):
                            treeID = int.from_bytes(chunk[offset:offset + 2], byteorder="little")
                            if treeID in semiGlobalMap:
                                chunk[offset:offset + 2] = semiGlobalMap[treeID].to_bytes(2, byteorder="little")

                else:
                    ttabFields = ttabFields_list[ttabIndex]
                    treesChanged = False
                    for fieldIndex in ttabTreeFields_list[ttabIndex]:
                        treeID = ttabFields[fieldIndex][0] & 0xFFFF  # Stream values are signed - Trees are unsigned
                        if treeID in semiGlobalMap:
                            newID = semiGlobalMap[treeID]
                            ttabFields[fieldIndex][0] = newID - 0x10000 if newID >= 0x8000 else newID
                            treesChanged = True

                    # Only rewrite the chunk if a Tree changed - Rewritten stream is padded with 0 bits to a full byte
                    if treesChanged:
                        newBits = ""
                        for ttabValue, ttabWidths in ttabFields:
                            if ttabValue == 0:
                                newBits += "0"
                            else:
                                for widthCode, ttabWidth in enumerate(ttabWidths):
                                    if -(1 << (ttabWidth - 1)) <= ttabValue < (1 << (ttabWidth - 1)):
                                        newBits += "1" + format(widthCode, "02b") + format(ttabValue & ((1 << ttabWidth) - 1), "0" + str(ttabWidth) + "b")
                                        break
                        newBits += "0" * (-len(newBits) % 8)
                        newStream = bytearray(int(newBits[i:i + 8], 2) for i in range(0, len(newBits), 8))
                        chunk[chunkHeaderSize + 5:] = newStream
                        chunk[4:8] = len(chunk).to_bytes(4, byteorder="big")  # Chunk size includes the header

            Main_copiedContent += chunk

        # ----------------- BHAV Changer Variables ---------------------

        # These BHAVs are taken from the Main File to be altered depending on object type

        # is_dining_chair_type = any(b"change graphic for eat" in c for c in mainFile_BHAV)
        # is_bed_type = any(b"tweak sleep begin" in c for c in mainFile_BHAV)
        # is_recliner_type = any(b"Nap TEST" in c for c in mainFile_BHAV)

        OPCODE_FUNCTION = (2).to_bytes(2, byteorder="little")
        OPCODE_REFRESH = (7).to_bytes(2, byteorder="little")
        OPCODE_CREATE_OBJECT = (42).to_bytes(2, byteorder="little")
        OPCODE_GLOB_SETMYGRAPHIC = (256).to_bytes(2, byteorder="little")
        OPCODE_GLOB_SETSTACKGRAPHIC = (260).to_bytes(2, byteorder="little")
        OPCODE_GLOB_SETMULTI = (277).to_bytes(2, byteorder="little")
        OPCODE_SEMIGLOB = range(8192, 32768)
        OPCODE_GLOB_SETSPRITEFLAG = (308).to_bytes(2, byteorder="little")
        OPCODE_GLOB_SETMULTISPRITE = (432).to_bytes(2, "little")
        # SENTINELS = (253, 254, 255)

        # PARAMETER 3 - Operator - Independent of LHS/RHS - Parameter 3 = operator_code * 256
        COMPARE_CODES = {
            0: ">",
            1: "<",
            2: "==",
            14: ">=",
            15: "<=",
            16: "!=",
            11: "++ then <",
            17: "-- then >",
        }
        MUTATE_CODES = {
            5: ":=",
            3: "+=",
            4: "-=",
            6: "*=",
            7: "/=",
            11: "++ then <",
            12: "%=",
            13: "&=",
            17: "-- then >",
        }
        NONLINEAR_CODES = {
            6: "*=",
            7: "/=",
            12: "%=",
            13: "&=",
        }

        # PARAMETER 3 - Two single byte fields - Byte 8 IsSigned then Byte 9 Operator
        # IsSigned is not always 0 or 1 in game files so any value 0-255 is accepted
        # Every possible 2 byte value for each Operator is built into a set to match against
        SIGNED_BYTES = range(256)
        PARAM3_COMPARE_SUFFIXES = {bytes([signed, code]) for code in COMPARE_CODES for signed in SIGNED_BYTES}
        PARAM3_MUTATE_SUFFIXES = {bytes([signed, code]) for code in MUTATE_CODES for signed in SIGNED_BYTES}
        PARAM3_NONLINEAR_SUFFIXES = {bytes([signed, code]) for code in NONLINEAR_CODES for signed in SIGNED_BYTES}
        PARAM3_ASSIGN_SUFFIXES = {bytes([signed, 5]) for signed in SIGNED_BYTES}  # Assign := Operator - For Resets
        PARAM3_EQUALS_SUFFIXES = {bytes([signed, 2]) for signed in SIGNED_BYTES}  # Equals == Operator

        # PARAMETER 4 - Sides of Arguments - Parameter 4 = (RHS_code * 256) + LHS_code
        LHS_STACKOBJECT = 4  # Stack object (built-in Object Data)
        LHS_MYOBJECT = 3  # My object (built-in Object Data)
        RHS_STACKOBJECT = {
            1: "Stack object's attributes",
            7: "Literal",
            9: "Parameter",
            25: "Local",
        }
        RHS_MYOBJECT = {
            0: "My object's attributes",
            7: "Literal",
            9: "Parameter",
            25: "Local",
        }

        PARAM4_STACKOBJECT_VALUES = {(rhs * 256) + LHS_STACKOBJECT for rhs in RHS_STACKOBJECT}
        PARAM4_MYOBJECT_VALUES = {(rhs * 256) + LHS_MYOBJECT for rhs in RHS_MYOBJECT}
        PARAM4_OBJECT_VALUES = PARAM4_STACKOBJECT_VALUES | PARAM4_MYOBJECT_VALUES
        PARAM4_OBJECT_SUFFIXES = {v.to_bytes(2, byteorder="little") for v in PARAM4_OBJECT_VALUES}

        # Lines that have both LHS and RHS Attribute 8 and need to be updated with BHAV_Attribute twice
        StackAttribute_AssignMyAttribute = bytearray([
            0x02, 0x00, 0xFD, 0xFD, 0x08, 0x00, 0x08, 0x00, 0x00, 0x05, 0x01, 0x00
        ])

        # Lines that have RHS Attribute 8 and need to be updated with BHAV_Attribute
        TemporaryZero_PlusStackAttribute = bytearray([
            0x02, 0x00, 0xFD, 0xFD, 0x00, 0x00, 0x08, 0x00, 0x00, 0x03, 0x08, 0x01
        ])
        TemporaryZero_MinusStackAttribute = bytearray([
            0x02, 0x00, 0xFD, 0xFD, 0x00, 0x00, 0x08, 0x00, 0x00, 0x04, 0x08, 0x01
        ])

        # Lines that call another BHAV or Change Graphics BHAV and must be updated with new BHAV ID or BHAV_cycleID
        CallPriv_ChangeGraphic = bytearray([
            0xBC, 0x1B, 0x01, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_DynamicInit = bytearray([
            0x58, 0x1B, 0x01, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_AddMyAttr = bytearray([
            0x5A, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_AddStackAttr = bytearray([
            0x5B, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_StripMyAttr = bytearray([
            0x5C, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_StripStackAttr = bytearray([
            0x5D, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_RefreshMy = bytearray([
            0x5E, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])
        CallPriv_RefreshStack = bytearray([
            0x5F, 0x1B, 0xFD, 0xFD, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF
        ])

        CallPriv_ChangeGraphic[0:2] = int.from_bytes(BHAV_cycleID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_DynamicInit[0:2] = int.from_bytes(BHAV_dynInitID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_AddMyAttr[0:2] = int.from_bytes(BHAV_addMyAttrID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_AddStackAttr[0:2] = int.from_bytes(BHAV_addStackAttrID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_StripMyAttr[0:2] = int.from_bytes(BHAV_stripMyAttrID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_StripStackAttr[0:2] = int.from_bytes(BHAV_stripStackAttrID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_RefreshMy[0:2] = int.from_bytes(BHAV_refreshMyID, byteorder="big").to_bytes(2, byteorder="little")
        CallPriv_RefreshStack[0:2] = int.from_bytes(BHAV_refreshStackID, byteorder="big").to_bytes(2, byteorder="little")

        attribute_byte = BHAV_Attribute.to_bytes(2, byteorder="little")

        # Both sides of StackAttribute_AssignMyAttribute must be updated to the new Attribute 8
        StackAttribute_AssignMyAttribute[4:6] = attribute_byte

        # All insert lines that need their right hand Attribute updated - PlusInt variations do not need updating here
        Attribute_InsertLines = [
            TemporaryZero_PlusStackAttribute,
            TemporaryZero_MinusStackAttribute,
            StackAttribute_AssignMyAttribute,
        ]

        for insert in Attribute_InsertLines:
            insert[6:8] = attribute_byte

        # ----------------- BHAV Changer Insertion Loop ---------------------

        for chunk_index, chunk in enumerate(mainFile_BHAV):

            if chunk[76:78] == b'\x03\x80':
                BHAV_header = chunk[0:89]
                lineCount = int.from_bytes(chunk[85:89], byteorder="little")
                HeaderEnd_pos = 89
            else:
                BHAV_header = chunk[0:88]
                lineCount = int.from_bytes(chunk[78:80], byteorder="little")
                HeaderEnd_pos = 88

            BHAV_lines = []
            pos = HeaderEnd_pos
            for i in range(lineCount):
                line = chunk[pos:pos + 12]
                if len(line) < 12:
                    raise ValueError(f"Truncated instruction at index {i}, offset {pos}")
                BHAV_lines.append(line)
                pos += 12

            trailing = len(chunk) - pos
            if trailing != 0:
                raise ValueError(f"Unexpected {trailing} bytes after last instruction (offset {pos})")

            # assert all(len(l) == 12 for l in BHAV_lines), "An instruction line is not 12 bytes"
            # assert len(BHAV_lines) <= 253, f"Too many instructions ({len(BHAV_lines)}) for single-byte addressing"

            contains_userplacementBHAV = int.from_bytes(chunk[8:10], byteorder="big") in userplacement_BHAVID_Set
            contains_dynamicsprite = int.from_bytes(chunk[8:10], byteorder="big") in dynamicsprite_initBHAVID_Set

            contains_assigngraphic = any(
                line[0:2] == OPCODE_FUNCTION
                and line[4:6] == b'\x00\x00'
                and bytes(line[8:10]) in PARAM3_ASSIGN_SUFFIXES
                and line[10:11] in (b'\x03', b'\x04')
                for line in BHAV_lines
            )
            contains_comparegraphic = any(
                line[0:2] == OPCODE_FUNCTION
                and (line[4:6] == b'\x00\x00' or line[6:8] == b'\x00\x00')
                and bytes(line[8:10]) in PARAM3_COMPARE_SUFFIXES
                and (line[10:11] in (b'\x03', b'\x04') or line[11:12] in (b'\x03', b'\x04'))
                for line in BHAV_lines
            )
            contains_nonlineargraphic = any(
                line[0:2] == OPCODE_FUNCTION
                and (line[4:6] == b'\x00\x00' or line[6:8] == b'\x00\x00')
                and bytes(line[8:10]) in PARAM3_NONLINEAR_SUFFIXES
                and (line[10:11] in (b'\x03', b'\x04') or line[11:12] in (b'\x03', b'\x04'))
                for line in BHAV_lines
            )
            contains_mutategraphic = any(
                line[0:2] == OPCODE_FUNCTION
                and line[4:6] == b'\x00\x00'
                and bytes(line[8:10]) in PARAM3_MUTATE_SUFFIXES
                and bytes(line[10:12]) in PARAM4_OBJECT_SUFFIXES
                for line in BHAV_lines
            )
            contains_dynamicflag = any(
                line[0:2] == OPCODE_FUNCTION
                and (line[10:11] == b'\x1B' or line[11:12] == b'\x1B')
                for line in BHAV_lines
            )
            contains_numgraphics = any(
                line[0:2] == OPCODE_FUNCTION
                and (line[4:6] in (b'\x04\x00', b'\x41\x00') or line[6:8] in (b'\x04\x00', b'\x41\x00'))
                and (line[10:11] == b'\x15' or line[11:12] == b'\x15')
                for line in BHAV_lines
            )
            contains_refresh = any(
                line[0:2] == OPCODE_REFRESH
                for line in BHAV_lines
            )
            contains_readgraphic = any(
                line[0:2] == OPCODE_FUNCTION
                and line[6:8] == b'\x00\x00'
                and bytes(line[8:10]) in PARAM3_ASSIGN_SUFFIXES
                and line[10:11] not in (b'\x03', b'\x04')
                and line[11:12] in (b'\x03', b'\x04')
                for line in BHAV_lines
            )
            contains_semiglobal = any(
                int.from_bytes(line[0:2], byteorder="little") in OPCODE_SEMIGLOB
                for line in BHAV_lines
            )
            contains_privglobal = any(
                int.from_bytes(line[0:2], byteorder="little") in privGlobalMap
                for line in BHAV_lines
            )
            contains_createobject = any(
                line[0:2] == OPCODE_CREATE_OBJECT
                for line in BHAV_lines
            )

            contains_checker = [
                contains_userplacementBHAV,
                contains_dynamicsprite,
                contains_assigngraphic,
                contains_comparegraphic,
                contains_nonlineargraphic,
                contains_mutategraphic,
                contains_dynamicflag,
                contains_numgraphics,
                contains_refresh,
                contains_readgraphic,
                contains_semiglobal,
                contains_privglobal,
                contains_createobject,
            ]

            # Pre-scan the ORIGINAL untouched BHAV_lines before any inserts happen
            # Finds lines that must be skipped and NOT get a += Attribute 8 insert
            # The value they'd be adding to was never refreshed since the last time it was used
            # Physical placement in BHAV_lines does NOT reflect execution order - Branches can land anywhere
            # This walks the T-Dest and F-Dest graph BACKWARDS from each line's Dest predecessors
            # Insert() and in-place remaps never change an object's identity only its position and contents
            predecessors = [[] for _ in range(len(BHAV_lines))]
            for j, pred_line in enumerate(BHAV_lines):
                t_dest = pred_line[2]
                f_dest = pred_line[3]
                if t_dest < len(BHAV_lines):
                    predecessors[t_dest].append(j)
                if f_dest < len(BHAV_lines):
                    predecessors[f_dest].append(j)

            # Inserts custom Change Graphic at the start of the User Placement BHAV (original or copy) from OBJf or OBJD
            # Same for every object - Single and Multi Tile
            if contains_userplacementBHAV:
                # Instruction 0 is always the entry point.
                # Inserts go in front of it so every path runs them.
                Search_pos = 0

                BHAV_lines.insert(0, CallPriv_ChangeGraphic.copy())

                for remap_line in BHAV_lines:
                    T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                    F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                    if Search_pos <= T_Dest < 253:
                        T_Dest += 1
                        if T_Dest > 252:
                            raise ValueError(
                                f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion. "
                                f"This item has a long or complex BHAV and is not able to be combined"
                            )
                        remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                    if Search_pos <= F_Dest < 253:
                        F_Dest += 1
                        if F_Dest > 252:
                            raise ValueError(
                                f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion"
                                f"This item has a long or complex BHAV and is not able to be combined"
                            )
                        remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                # Dest updates must happen after the remap loop - Each new line leads to the next
                BHAV_lines[0][2:3] = (1).to_bytes(1, byteorder="little") # True
                BHAV_lines[0][3:4] = (1).to_bytes(1, byteorder="little") # False

            # Replaces any reference of ObjDef[4] NumGraphics in a line with the stored value in Initial Depreciation
            # Must be placed above other line checkers that store a LHS or RHS value in a Local Variable or Temp0
            if contains_numgraphics:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines or id(line):
                        continue

                    if line[0:2] == OPCODE_FUNCTION and line[4:6] in (b'\x04\x00', b'\x41\x00') and line[10:11] == b'\x15':
                        # ObjDef[4] NumGraphics LHS becomes Initial Depreciation LHS where old_NumGraphics is stored
                        if line[4:6] == b'\x04\x00':
                            line[4:6] = b'\x23\x00'

                        # ObjDef NumDynmaicSprites LHS becomes Daily Depreciation LHS where old_NumDynamicSprite is stored
                        if line[4:6] == b'\x41\x00':
                            line[4:6] = b'\x24\x00'

                    if line[0:2] == OPCODE_FUNCTION and line[6:8] in (b'\x04\x00', b'\x41\x00') and line[11:12] == b'\x15':
                        # ObjDef[4] NumGraphics RHS becomes Initial Depreciation RHS where old_NumGraphics is stored
                        if line[6:8] == b'\x04\x00':
                            line[6:8] = b'\x23\x00'

                        # ObjDef NumDynmaicSprites RHS becomes Daily Depreciation RHS where old_NumDynamicSprite is stored
                        if line[6:8] == b'\x41\x00':
                            line[6:8] = b'\x24\x00'


            # This block must be near the top before other insertions - Compare Graphic against Attr8 is a common guard used in later line
            # Compare Graphic - Any compare line that has My Graphic (MyObjData[0]) or Stack Graphic (StackObjData[0]) on one side
            # Operators > < == >= <= != and the compare + mutate ones ++ then < and -- then >
            # Graphic holds Graphic + Attribute 8 but the other side holds a plain value so Attribute 8 comes off for the compare then goes back on
            # Graphic on both sides is skipped - Both sides hold the same offset so the compare already cancels out
            # My Graphic - Inserts before: Stack ID Equals? My ID check, Graphic < Attribute 8, Graphic -= Attribute 8
            #              Copy of the compare line for the check False path (Nothing added or removed)
            #              Inserts after: Graphic += Attribute 8 for the True path and again for the False path
            # Stack Graphic - Inserts before: Graphic < Attribute 8, Graphic -= Attribute 8
            #                 Inserts after: Graphic += Attribute 8 for the True path and again for the False path
            # Modifies: The original compare line T-Dest and F-Dest now feed the Plus lines which carry on to the original paths
            if contains_comparegraphic:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    lhs_graphic = line[4:6] == b'\x00\x00' and line[10:11] in (b'\x03', b'\x04')
                    rhs_graphic = line[6:8] == b'\x00\x00' and line[11:12] in (b'\x03', b'\x04')

                    if line[0:2] == OPCODE_FUNCTION and bytes(line[8:10]) in PARAM3_COMPARE_SUFFIXES and (lhs_graphic or rhs_graphic):

                        # Graphic on both sides - Both should hold the same Attribute 8 offset so the compare already cancels out
                        if lhs_graphic and rhs_graphic:
                            continue

                        if (line[4:6] == b'\x00\x00' and line[10:11] == b'\x03') or (line[6:8] == b'\x00\x00' and line[11:12] == b'\x03'):

                            needsStripMyAttr = True
                            needsAddMyAttr = True

                            BHAV_lines.insert(i, CallPriv_StripMyAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddMyAttr.copy())
                            BHAV_lines.insert(i + 3, CallPriv_AddMyAttr.copy())

                        elif (line[4:6] == b'\x00\x00' and line[10:11] == b'\x04') or (line[6:8] == b'\x00\x00' and line[11:12] == b'\x04'):

                            needsStripStackAttr = True
                            needsAddStackAttr = True

                            BHAV_lines.insert(i, CallPriv_StripStackAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddStackAttr.copy())
                            BHAV_lines.insert(i + 3, CallPriv_AddStackAttr.copy())

                        processed_lines.add(id(line))  # Marks the COMPARE line as processed so it won't loop infinitely

                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += 3
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += 3
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original compare line's destinations that will be passed down to the new lines
                        lineTDest = line[2]
                        lineFDest = line[3]

                        # Dest updates must happen after Remap loop so they do not get overwritten twice
                        # Strip line feeds into the original compare line - The helper only ever returns True so only the True path is needed
                        BHAV_lines[i][2:3] = (i+1).to_bytes(1, byteorder="little") # True
                        # Original line True and False path feeds into an Add line before following original path
                        line[2:3] = (i+2).to_bytes(1, byteorder="little") # True
                        line[3:4] = (i+3).to_bytes(1, byteorder="little")  # False
                        BHAV_lines[i+2][2:3] = lineTDest.to_bytes(1, byteorder="little") # True
                        BHAV_lines[i+3][2:3] = lineFDest.to_bytes(1, byteorder="little") # True


            # Non-linear Graphic - Any *= /= %= &= line that has My Graphic or Stack Graphic on one side
            # These operators give different results if Attribute 8 is already added so the plain graphic is needed
            # += and -= are not handled here - They move the graphic by the same amount in every Set so they need nothing
            # My Graphic - Inserts before: Stack ID Equals? My ID check, Graphic < Attribute 8, Graphic -= Attribute 8
            #              Copy of the original line for the check False path (Nothing added or removed)
            #              Inserts after: Graphic += Attribute 8
            # Stack Graphic - Inserts before: Graphic < Attribute 8, Graphic -= Attribute 8
            #                 Inserts after: Graphic += Attribute 8
            # Modifies: The original line True path feeds the Plus line which carries on to the original True path - False path is only ever an Error so it is left alone
            if contains_nonlineargraphic:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    lhs_graphic = line[4:6] == b'\x00\x00' and line[10:11] in (b'\x03', b'\x04')
                    rhs_graphic = line[6:8] == b'\x00\x00' and line[11:12] in (b'\x03', b'\x04')

                    if line[0:2] == OPCODE_FUNCTION and bytes(line[8:10]) in PARAM3_NONLINEAR_SUFFIXES and (lhs_graphic or rhs_graphic):

                        # *= /= %= &= - Results change if Attribute 8 is already added
                        # Graphic already holds Graphic + Attribute 8 from the earlier inserts
                        # Modulo needs the plain graphic so Attribute 8 comes off first then goes back on after
                        # Guard skips the subtract if Graphic is already smaller than Attribute 8
                        # My Graphic uses My Attribute 8 - Stack Graphic uses Stack Attribute 8

                        if (line[4:6] == b'\x00\x00' and line[10:11] == b'\x03') or (line[6:8] == b'\x00\x00' and line[11:12] == b'\x03'):

                            needsStripMyAttr = True
                            needsAddMyAttr = True

                            BHAV_lines.insert(i, CallPriv_StripMyAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddMyAttr.copy())

                        elif (line[4:6] == b'\x00\x00' and line[10:11] == b'\x04') or (line[6:8] == b'\x00\x00' and line[11:12] == b'\x04'):

                            needsStripStackAttr = True
                            needsAddStackAttr = True

                            BHAV_lines.insert(i, CallPriv_StripStackAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddStackAttr.copy())

                        processed_lines.add(id(line))  # Marks the NONLINEAR line as processed so it won't loop infinitely

                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += 2
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += 2
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original nonlinear line's destinations that will be passed down to the new lines
                        lineTDest = line[2]
                        lineFDest = line[3]

                        # Dest updates must happen after Remap loop so they do not get overwritten twice
                        # Strip line feeds into the original nonlinear line
                        BHAV_lines[i][2:3] = (i+1).to_bytes(1, byteorder="little")  # True
                        # Original line True path feeds into the Add line - False path is left alone
                        line[2:3] = (i+2).to_bytes(1, byteorder="little")  # True
                        # Add line carries on to the original nonlinear line paths
                        BHAV_lines[i+2][2:3] = lineTDest.to_bytes(1, byteorder="little")  # True
                        BHAV_lines[i+2][3:4] = lineFDest.to_bytes(1, byteorder="little")  # False


            # Awnings - The Convex corner is spawned by the game and starts with an empty Attribute 8
            # Straight after each Create Object Instance (New object becomes Stack Object) copy My Attribute 8 across
            # Only Awnings - Other objects that create objects (food, plates etc) must not inherit Attribute 8
            if isAwning and contains_createobject:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    if line[0:2] == OPCODE_CREATE_OBJECT:

                        BHAV_lines.insert(i + 1, StackAttribute_AssignMyAttribute.copy())

                        processed_lines.add(id(line))  # Marks the FUNCTION line as processed so it won't loop infinitely

                        # Anything pointing past the Create line moves down one - Dest == i (the Create line itself) is not shifted
                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += 1
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += 1
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original create line's destination that will be passed down to the new line
                        lineTDest = line[2]

                        # The new line carries on to wherever the Create line's True path used to go (already remapped above)
                        # Then the Create line's True path goes to the new line - Its False path (create failed) is left alone
                        # Dest updates must happen after Remap loop so they do not get overwritten twice
                        BHAV_lines[i + 1][2:3] = lineTDest.to_bytes(1, byteorder="little") # True
                        line[2:3] = (i + 1).to_bytes(1, byteorder="little") # True


            # Inserts new lines to activate all Dynamic Sprites in the Init BHAV where the Init BHAV is not Semi-Global
            if contains_dynamicsprite:
                # Instruction 0 is always the entry point.
                # Inserts go in front of it so every path runs them.
                Search_pos = 0

                BHAV_lines.insert(0, CallPriv_DynamicInit.copy())

                for remap_line in BHAV_lines:
                    T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                    F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                    if Search_pos <= T_Dest < 253:
                        T_Dest += 1
                        if T_Dest > 252:
                            raise ValueError(
                                f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                        remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                    if Search_pos <= F_Dest < 253:
                        F_Dest += 1
                        if F_Dest > 252:
                            raise ValueError(
                                f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                        remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                # True Destinations - All point to line 1 (The original line 0)
                for n in range(1):
                    BHAV_lines[n][2:3] = (1).to_bytes(1, byteorder="little") # True

                # False Destinations - All point to line 1 (The original line 0)
                for n in range(1):
                    BHAV_lines[n][3:4] = (1).to_bytes(1, byteorder="little") # False


            # Dynamic Sprite Flag - Any line that reads or writes a Dynamic Sprite Flag (Scope 0x1B)
            # The flag index is held in a Temp (Usually Temp 0) and each Set has its own block of flags so Attribute 8 is added to the index for the line
            # Dynamic Sprite Flags are assumed to belong to the Stack Object so only Stack Attribute 8 is used
            # Inserts before: Temp += Stack Attribute 8
            # Inserts after: Temp -= Stack Attribute 8 to put the index back
            # Compare operators have a real False path so they get a second Minus line for it
            # Every other operator only returns False on an Error so a single Minus line is enough
            # Modifies: The original line T-Dest (and F-Dest for compares) now feed the Minus lines which carry on to the original paths
            if contains_dynamicflag or contains_userplacementBHAV:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    if line[0:2] == OPCODE_FUNCTION and (line[10:11] == b'\x1B' or line[11:12] == b'\x1B'):

                        # Compare operators have a real False path so both paths need their own Minus line
                        # Every other operator only returns False on an Error so a single Minus line is enough
                        flag_iscompare = bytes(line[8:10]) in PARAM3_COMPARE_SUFFIXES
                        flag_inserted = 3 if flag_iscompare else 2

                        BHAV_lines.insert(i, TemporaryZero_PlusStackAttribute.copy())
                        # Original line inbetween
                        BHAV_lines.insert(i + 2, TemporaryZero_MinusStackAttribute.copy())
                        if flag_iscompare:
                            BHAV_lines.insert(i + 3, TemporaryZero_MinusStackAttribute.copy())

                        # Flag index is held in the Temp named by the flag side's data - Usually Temp 0
                        # Only the copies are changed so the templates other blocks use stay on Temp 0
                        flag_wraps = [BHAV_lines[i], BHAV_lines[i + 2]]
                        if flag_iscompare:
                            flag_wraps.append(BHAV_lines[i + 3])
                        if line[10:11] == b'\x1B' and line[4:6] != b'\x00\x00':
                            for flag_wrap in flag_wraps:
                                flag_wrap[4:6] = line[4:6]
                        elif line[11:12] == b'\x1B' and line[6:8] != b'\x00\x00':
                            for flag_wrap in flag_wraps:
                                flag_wrap[4:6] = line[6:8]

                        processed_lines.add(id(line))  # Marks the FUNCTION line as processed so it won't loop infinitely

                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += flag_inserted
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += flag_inserted
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original flag line's destinations that will be passed down to the new lines
                        lineTDest = line[2]
                        lineFDest = line[3]

                        # Dest updates must happen after Remap loop so they do not get overwritten twice
                        # Plus line feeds into the original flag line
                        BHAV_lines[i][2:3] = (i+1).to_bytes(1, byteorder="little") # True
                        # Original line True path feeds into the Minus line which carries on to the original True path
                        line[2:3] = (i+2).to_bytes(1, byteorder="little") # True
                        BHAV_lines[i+2][2:3] = lineTDest.to_bytes(1, byteorder="little") # True
                        # Compare only - False path feeds into its own Minus line which carries on to the original False path
                        # Other operators leave the False path alone - It is only ever an Error
                        if flag_iscompare:
                            line[3:4] = (i+3).to_bytes(1, byteorder="little") # False
                            BHAV_lines[i+3][2:3] = lineFDest.to_bytes(1, byteorder="little") # True


            # Assign Graphic - Any := line where My Graphic or Stack Graphic is the destination
            # The assigned value is a plain graphic so Attribute 8 has to be added back on afterwards
            # Only := is handled - += and -= move the graphic by the same amount in every Set so they need nothing
            # Value from a Literal (Scope 7) - Can never already hold Attribute 8 so the Graphic < Attribute 8 guard line is left out
            #   My Graphic - Inserts after: Stack ID Equals? My ID check, Graphic += Attribute 8
            #   Stack Graphic - Inserts after: Graphic += Attribute 8
            # Value from anything else (Temp, Param, Local, Attribute etc) - Might already hold Attribute 8 so the guard stays
            #   My Graphic - Inserts after: Stack ID Equals? My ID check, Graphic < Attribute 8, Graphic += Attribute 8
            #   Stack Graphic - Inserts after: Graphic < Attribute 8, Graphic += Attribute 8
            # Modifies: The original assign line T-Dest now feeds the first inserted line - F-Dest is only ever an Error so it is left alone
            if contains_assigngraphic:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    if line[0:2] == OPCODE_FUNCTION and line[4:6] == b'\x00\x00' and bytes(line[8:10]) in PARAM3_ASSIGN_SUFFIXES and line[10:11] in (b'\x03', b'\x04'):

                        if line[10:11] == b'\x03':

                            needsAddMyAttr = True

                            # Literal and non-literal values share this path - The Add retainer skips Sims and skips the add if Attribute 8 is already there
                            # A Literal is always a plain graphic so the Graphic < Attribute 8 guard is always true for it - Same result as before
                            BHAV_lines.insert(i + 1, CallPriv_AddMyAttr.copy())

                        elif line[10:11] == b'\x04':

                            needsAddStackAttr = True

                            BHAV_lines.insert(i + 1, CallPriv_AddStackAttr.copy())

                        processed_lines.add(id(line)) # Marks the ASSIGN line as processed so it won't loop infinitely

                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += 1
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += 1
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original assign line's destinations that will be passed down to the new line it feeds to
                        lineTDest = line[2]
                        lineFDest = line[3]

                        # Assign line T-Dest updates to feed into the Add line - F-Dest likely Error so remains unchanged
                        # Must happen after Remap loop so they do not get overwritten twice
                        line[2:3] = (i+1).to_bytes(1, byteorder="little") # True
                        # Add line T-Dest and F-Dest updates to match original Assign Line
                        BHAV_lines[i+1][2:3] = lineTDest.to_bytes(1, byteorder="little") # True
                        BHAV_lines[i+1][3:4] = lineFDest.to_bytes(1, byteorder="little") # False


            # Read Graphic - Any := line that copies My Graphic or Stack Graphic into another variable (Temp, Local, Param, Attribute etc)
            # Graphic holds Graphic + Attribute 8 so the variable would too - Attribute 8 comes off so the object's own logic only ever sees the plain graphic
            # Only := reads - The variable is the LHS and Graphic is the RHS
            # My Graphic - Inserts after: Stack ID Equals? My ID check, Variable < Attribute 8, Variable -= Attribute 8
            # Stack Graphic - Inserts after: Variable < Attribute 8, Variable -= Attribute 8
            # Modifies: The original read line T-Dest now feeds the first inserted line - F-Dest is only ever an Error so it is left alone
            if contains_readgraphic:
                processed_lines = set()
                for i, line in enumerate(BHAV_lines):
                    if id(line) in processed_lines:
                        continue

                    Search_pos = i

                    if line[0:2] == OPCODE_FUNCTION and line[6:8] == b'\x00\x00' and bytes(line[8:10]) in PARAM3_ASSIGN_SUFFIXES and line[10:11] not in (b'\x03', b'\x04') and line[11:12] in (b'\x03', b'\x04'):

                        # Graphic already holds Graphic + Attribute 8 from the earlier inserts
                        # Subtract Attribute 8 so the destination holds the plain graphic again
                        # Guard skips the subtract if the destination is already smaller than Attribute 8
                        # My Graphic read uses My Attribute 8 - Stack Graphic read uses Stack Attribute 8
                        if line[11:12] == b'\x03':

                            needsStripMyAttr = True
                            needsAddMyAttr = True

                            # Attribute 8 comes off My Graphic for the read then goes straight back on - The variable receives the plain graphic
                            BHAV_lines.insert(i, CallPriv_StripMyAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddMyAttr.copy())

                        elif line[11:12] == b'\x04':

                            needsStripStackAttr = True
                            needsAddStackAttr = True

                            # Attribute 8 comes off Stack Graphic for the read then goes straight back on - The variable receives the plain graphic
                            BHAV_lines.insert(i, CallPriv_StripStackAttr.copy())
                            # Original line inbetween
                            BHAV_lines.insert(i + 2, CallPriv_AddStackAttr.copy())

                        processed_lines.add(id(line))  # Marks the ASSIGN line as processed so it won't loop infinitely

                        for remap_line in BHAV_lines:
                            T_Dest = int.from_bytes(remap_line[2:3], byteorder="little")
                            F_Dest = int.from_bytes(remap_line[3:4], byteorder="little")
                            if Search_pos < T_Dest < 253:
                                T_Dest += 2
                                if T_Dest > 252:
                                    raise ValueError(
                                        f"T-Dest overflow: {T_Dest} collides with sentinel range after insertion")
                                remap_line[2:3] = T_Dest.to_bytes(1, byteorder="little")  # T-Dest
                            if Search_pos < F_Dest < 253:
                                F_Dest += 2
                                if F_Dest > 252:
                                    raise ValueError(
                                        f"F-Dest overflow: {F_Dest} collides with sentinel range after insertion")
                                remap_line[3:4] = F_Dest.to_bytes(1, byteorder="little")  # F-Dest

                        # Original read line's destinations that will be passed down to the new lines
                        lineTDest = line[2]
                        lineFDest = line[3]

                        # Dest updates must happen after Remap loop so they do not get overwritten twice
                        # Strip line feeds into the original read line
                        BHAV_lines[i][2:3] = (i+1).to_bytes(1, byteorder="little")  # True
                        # Original read line T-Dest feeds into the Add line - F-Dest is only ever an Error so it is left alone
                        line[2:3] = (i+2).to_bytes(1, byteorder="little")  # True
                        # Add line T-Dest and F-Dest updates to match original read line
                        BHAV_lines[i+2][2:3] = lineTDest.to_bytes(1, byteorder="little")  # True
                        BHAV_lines[i+2][3:4] = lineFDest.to_bytes(1, byteorder="little")  # False


            if contains_semiglobal:
                for line in BHAV_lines:
                    opcode = int.from_bytes(line[0:2], byteorder="little")
                    if opcode in semiGlobalMap:
                        line[0:2] = semiGlobalMap[opcode].to_bytes(2, byteorder="little")


            # Refresh Graphic - Final backup - Any Refresh line in a BHAV that also changes the graphic
            # Must be the last set of lines inserted to ensure any BHAVs approaching 252 lines can skip this section
            # Catches a Graphic that was changed by a function that cannot be seen and is still missing Attribute 8 when it is drawn
            # My Refresh - Inserts before: Stack ID Equals? My ID check, My Graphic < My Attribute 8, My Graphic += My Attribute 8
            # Stack Refresh - Inserts before: Stack Graphic < Stack Attribute 8, Stack Graphic += Stack Attribute 8
            # Modifies: Nothing in the original lines - Anything that pointed at the Refresh now points at the first inserted line
            if contains_refresh:
                processed_lines = set()
                for line in BHAV_lines:
                    if id(line) in processed_lines:
                        continue

                    if line[0:2] == OPCODE_REFRESH and line[4:8] == b'\x00\x00\x00\x00':

                        needsRefreshMy = True

                        # Refresh Graphic helper adds Attribute 8 if it is missing then runs the Refresh itself - The Refresh line is swapped for the call so no lines are inserted
                        # T-Dest and F-Dest stay as they are - No Dest remapping needed
                        line[0:2] = CallPriv_RefreshMy[0:2]
                        line[4:12] = CallPriv_RefreshMy[4:12]

                    elif line[0:2] == OPCODE_REFRESH and line[4:8] == b'\x01\x00\x00\x00':

                        needsRefreshStack = True

                        # Same swap as My Refresh - Stack Graphic uses Stack Attribute 8
                        line[0:2] = CallPriv_RefreshStack[0:2]
                        line[4:12] = CallPriv_RefreshStack[4:12]

                    processed_lines.add(id(line)) # Marks the REFRESH line as processed so it won't loop infinitely

            # Calls to the Globals with a private copy are pointed at the private copy
            # The private copy already adds Attribute 8 so the call line itself is left alone - Only the opcode changes
            if contains_privglobal:
                for line in BHAV_lines:
                    opcode = int.from_bytes(line[0:2], byteorder="little")
                    if opcode in privGlobalMap:
                        line[0:2] = privGlobalMap[opcode].to_bytes(2, byteorder="little")


            if any(contains_checker):

                # Build new updated Chunk line by line
                newChunk = BHAV_header.copy()
                for line in BHAV_lines:
                    newChunk.extend(line)

                new_lineCount = len(BHAV_lines)
                if chunk[76:78] == b'\x03\x80':
                    newChunk[85:89] = new_lineCount.to_bytes(4, byteorder="little")
                else:
                    newChunk[78:80] = new_lineCount.to_bytes(2, byteorder="little")

                newChunk_Length = len(newChunk)
                newChunk[4:8] = newChunk_Length.to_bytes(4, byteorder="big")

                # assert len(newChunk) == len(BHAV_header) + 12*len(BHAV_lines), "Length doesn't match line count"

                chunk = newChunk

            Main_copiedContent += chunk

        # ----------------- BHAV Attribute Retainers Inserter ---------------------

        # Add, Strip and Refresh retainers - Only the ones a call was inserted for are written
        # The My versions do the Sim check themselves - Object Not Sim is only written if something sets needsObjectNotSim

        if needsObjectNotSim:
            Main_copiedContent += BHAV_objectNotSim

        if needsAddMyAttr:
            Main_copiedContent += BHAV_addMyAttr

        if needsAddStackAttr:
            Main_copiedContent += BHAV_addStackAttr

        if needsStripMyAttr:
            Main_copiedContent += BHAV_stripMyAttr

        if needsStripStackAttr:
            Main_copiedContent += BHAV_stripStackAttr

        if needsRefreshMy:
            Main_copiedContent += BHAV_refreshMy

        if needsRefreshStack:
            Main_copiedContent += BHAV_refreshStack

        # ----------------- BHAV DynamicInit Inserter ---------------------

        # Fill in the wrapper the same way BHAV_cycle is filled in - Original Dynamic Init Insertion
        if needsDynamicInit:

            # Flag number is SPR2 ID minus Dynamic Base ID - Highest base index starts a set's flags, lowest base index ends them
            # Every SPR2 above the Dynamic Base ID is hidden until its flag is on - That includes the static sprites of every set after the first
            highest_dynamicBaseID = max(dynamicBase_IDs)
            backwardsWalk_amount = (highest_dynamicBaseID - 100) * (-1)
            loop_amount = largest_SPR2_offset + 1 + max(0, 100 - min(dynamicBase_IDs)) + (max(dynamicBase_IDs) - min(dynamicBase_IDs))

            # Local 0 is the amount required to walk back to hit the ground sprite ID from the higest Dynamic Base ID
            # Local 1 is the amount of total sprites in a set - The maximum amount we would need to turn on
            # Both Local Variables nees to be incremented by Blockwidth after they turn on all flags in a set range
            BHAV_dynInit[130:132] = backwardsWalk_amount.to_bytes(2, byteorder="little", signed=True)
            BHAV_dynInit[142:144] = loop_amount.to_bytes(2, byteorder="little")
            BHAV_dynInit[274:276] = shared_blockWidth.to_bytes(2, byteorder="little")
            BHAV_dynInit[286:288] = shared_blockWidth.to_bytes(2, byteorder="little")
            BHAV_dynInit[298:300] = shared_blockWidth.to_bytes(2, byteorder="little")


            Main_copiedContent += BHAV_dynInit

            for original_id, copy_id in dynInit_copyMap.items():
                if original_id == 0:
                    continue  # Uses the plain wrapper
                BHAV_copy = bytearray(BHAV_dynInit)
                BHAV_copy[8:10] = copy_id.to_bytes(2, byteorder="big")
                copy_lineCount = int.from_bytes(BHAV_copy[78:80], byteorder="little")
                # Every exit of the wrapper (return True / return False) now runs the original Init instead
                for n in range(copy_lineCount):
                    for dest in (88 + 12 * n + 2, 88 + 12 * n + 3):
                        if BHAV_copy[dest] in (254, 255):
                            BHAV_copy[dest] = copy_lineCount
                # Final line: Call original Init - T returns True, F returns False
                BHAV_copy += original_id.to_bytes(2, byteorder="little") + b'\xFE\xFE' + b'\xFF' * 8
                BHAV_copy[4:8] = len(BHAV_copy).to_bytes(4, byteorder="big")
                BHAV_copy[78:80] = (copy_lineCount + 1).to_bytes(2, byteorder="little")
                Main_copiedContent += BHAV_copy

        # ----------------- CTSS Changer ---------------------

        # Rewrites a CTSS chunk (FD FF format)
        # Sets the US/International Catalogue Name to new_name
        # Appends DESC_SUFFIX to the US/International Description
        # Leaves every other language pair untouched. Returns the rebuilt chunk bytes

        newCatalogue_name = self.catalogue_name_var.get().strip() or self.oriCatalogue_name

        for chunk in mainFile_CTSS:
            ctss_header = bytes(chunk[:chunkHeaderSize])
            ctss_body = chunk[chunkHeaderSize:]
            version = int.from_bytes(ctss_body[0:2], byteorder="little", signed=True)
            if version != -3:
                raise ValueError(f"'{self.fileName_list[self.mainIdx]}' Unsupported CTSS version {version}")

            count = int.from_bytes(ctss_body[2:4], byteorder="little")
            pairs = []
            offset = 4
            for _ in range(count):
                lang = ctss_body[offset]
                offset += 1
                end1 = ctss_body.index(0, offset)
                str1 = bytes(ctss_body[offset:end1])
                offset = end1 + 1
                end2 = ctss_body.index(0, offset)
                str2 = bytes(ctss_body[offset:end2])
                offset = end2 + 1
                pairs.append([lang, str1, str2])
            trailer = bytes(ctss_body[offset:])

            name_bytes = newCatalogue_name.encode(self.CATALOG_ENCODING)
            suffix_bytes = self.DESC_SUFFIX.encode(self.CATALOG_ENCODING)

            # First str1 of US (1) or International (2) pair seen is the Name - Second str1 is the Description
            # Format for pairs is nested list: pairs = [[lang, str1, str2], [lang, str1, str2], etc...]
            # Where lang = Language Code Integer, str1 = Name or Desc String, str2 = Comment String (Often Blank)
            # pairs = [[1, b"US Name", b""],[1, b"US Description", b""],[2, b"Int Name", b""],...]
            # Where pairs[0] is US Name and pairs[1] is US Description etc...
            seen_count = {}
            int_name_pair = []
            int_desc_pair = []
            us_name_pair = []
            us_desc_pair = []
            for pair in pairs:
                lang = pair[0]
                if lang not in (1, 2):
                    continue
                idx = seen_count.get(lang, 0)
                seen_count[lang] = idx + 1
                # Name
                if idx == 0:
                    pair[1] = name_bytes
                    if lang == 1:
                        us_name_pair = pair
                    if lang == 2:
                        int_name_pair = pair
                # Description
                elif idx == 1:
                    pair[1] = pair[1] + suffix_bytes
                    if lang == 1:
                        us_desc_pair = pair
                    if lang == 2:
                        int_desc_pair = pair

            # Code requires US and International Languages at minimum
            # So pairs minimum final length should be 4 with US Name, US Description, Int Name, Int Description
            # If US or International code not found code below copies what data we do have into them

            # No US (lang 1) pair existed
            # Duplicate the (already-updated) Int Name and Description as new lang-1 pairs so both entries are present
            if 1 not in seen_count and int_name_pair and int_desc_pair:
                pairs.append([1, int_name_pair[1], int_name_pair[2]])
                pairs.append([1, int_desc_pair[1], int_desc_pair[2]])

            # No International (lang 2) pair existed
            # Duplicate the (already-updated) US Name and Description as new lang-2 pairs so both entries are present
            if 2 not in seen_count and us_name_pair and us_desc_pair:
                pairs.append([2, us_name_pair[1], us_name_pair[2]])
                pairs.append([2, us_desc_pair[1], us_desc_pair[2]])

            # # FOR PERSONAL USE - Uncomment Me
            # # Keep only the US (lang 1) and International (lang 2) pairs for the final chunk
            # pairs = [pair for pair in pairs if pair[0] in (1, 2)]

            # Builds new CTSS to correct new bounds and size with new Catalogue Name and Description
            new_body = bytearray()
            new_body += (-3).to_bytes(2, byteorder="little", signed=True)
            new_body += len(pairs).to_bytes(2, byteorder="little")
            for lang, str1, str2 in pairs:
                new_body += bytes([lang]) + str1 + b"\x00" + str2 + b"\x00"
            new_body += trailer

            new_header = bytearray(ctss_header)
            new_header[4:8] = (chunkHeaderSize + len(new_body)).to_bytes(4, byteorder="big")

            chunk = bytes(new_header) + bytes(new_body)

            Main_copiedContent += chunk

        # ---------------- Catalogue Thumbnail (BMP_) -----------------------

        # Replaces the Main File catalogue thumbnail with a swatch sheet of every selected file's preview
        # The catalogue thumbnail is a 74x37 24-bit BMP - Two 37x37 panels side by side (normal | highlighted)
        # The game finds it through the OBJD "Catalog ID #" (16-bit Little Endian at OBJD data offset 82)
        # The new BMP_ takes that ID - If it is 0 the main CTSS ID is used instead (they match in every file seen)
        # The main file's own BMP_ chunks are discarded and only kept if a swatch can't be built
        # If single file selected "Pillow missing" error - so the object never ends up with no thumbnail

        # BMP_ chunk header copied from Maxis catalog BMP_ (ID 2000, label "Catalog") - ID and size are updated below
        BMP_chunkHeaderHEX = (
            "42 4D 50 5F 00 00 20 E2 07 D0 00 10 43 61 74 61"
            "6C 6F 67 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00"
        )

        # Windows BMP file header for 74 x 37, 24 bit - Maxis leaves the file size and image size fields as 0
        BMP_fileHeaderHEX = (
            "42 4D 00 00 00 00 00 00 00 00 36 00 00 00 28 00"
            "00 00 4A 00 00 00 25 00 00 00 01 00 18 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00"
        )

        BMP_chunkHeader = bytearray.fromhex(BMP_chunkHeaderHEX.replace(" ", ""))
        BMP_fileHeader = bytearray.fromhex(BMP_fileHeaderHEX.replace(" ", ""))

        # Panel background colours (R, G, B) - the same in every Maxis catalogue thumbnail
        thumb_leftBG = (104, 164, 184)
        thumb_rightBG = (152, 196, 208)

        thumb_panel = 37    # Width and height of each half
        thumb_pad = 1       # Empty pixels around the edge of a panel and between swatches

        thumb_pixelData = None
        # noinspection PyBroadException
        try:
            if Image is not None and len(self.fileName_list) >= 2:

                # Every file's preview, in the same order as the graphic cycle, cropped to its visible pixels
                thumb_images = []
                for fileName in self.fileName_list:
                    thumb_preview = self._get_cached_preview(fileName)
                    if thumb_preview is not None:
                        thumb_bbox = thumb_preview.convert("RGBA").getchannel("A").getbbox()
                        if thumb_bbox:
                            thumb_images.append(thumb_preview.convert("RGBA").crop(thumb_bbox))

                if len(thumb_images) >= 2:
                    thumb_count = len(thumb_images)
                    thumb_space = thumb_panel - 2 * thumb_pad

                    # Tries every column count and keeps the layout with the largest swatches
                    # A tall object (statue) prefers a wide row, a wide object (sofa) a tall column
                    thumb_layouts = []
                    for thumb_cols in range(1, thumb_count + 1):
                        thumb_rows = -(-thumb_count // thumb_cols)
                        thumb_cellW = (thumb_space - (thumb_cols - 1) * thumb_pad) // thumb_cols
                        thumb_cellH = (thumb_space - (thumb_rows - 1) * thumb_pad) // thumb_rows
                        if thumb_cellW < 1 or thumb_cellH < 1:
                            continue
                        # One shared scale so every swatch stays comparable (never enlarged)
                        thumb_scale = min(1.0, min(min(thumb_cellW / img.width, thumb_cellH / img.height) for img in thumb_images))
                        thumb_score = (thumb_scale, -(thumb_rows * thumb_cols - thumb_count))  # Bigger first, then fewer empty cells
                        thumb_layouts.append((thumb_score, thumb_cols, thumb_rows, thumb_cellW, thumb_cellH, thumb_scale))

                    if thumb_layouts:
                        thumb_best = max(thumb_layouts, key=lambda layout: layout[0])
                        thumb_cols, thumb_rows, thumb_cellW, thumb_cellH, thumb_scale = thumb_best[1:]
                        thumb_originX = (thumb_panel - (thumb_cols * thumb_cellW + (thumb_cols - 1) * thumb_pad)) // 2
                        thumb_originY = (thumb_panel - (thumb_rows * thumb_cellH + (thumb_rows - 1) * thumb_pad)) // 2

                        # Swatches are placed on one transparent 37x37 layer, then pasted onto both backgrounds
                        thumb_layer = Image.new("RGBA", (thumb_panel, thumb_panel), (0, 0, 0, 0))
                        for thumb_index, img in enumerate(thumb_images):
                            thumb_row, thumb_col = divmod(thumb_index, thumb_cols)
                            thumb_newW = max(1, round(img.width * thumb_scale))
                            thumb_newH = max(1, round(img.height * thumb_scale))
                            thumb_resample = Image.Resampling.LANCZOS if thumb_scale < 1 else Image.Resampling.NEAREST
                            img = img.resize((thumb_newW, thumb_newH), thumb_resample)

                            # A short last row is centred
                            thumb_inRow = thumb_cols if thumb_row < thumb_rows - 1 else thumb_count - (thumb_rows - 1) * thumb_cols
                            thumb_rowShift = ((thumb_cols - thumb_inRow) * (thumb_cellW + thumb_pad)) // 2
                            thumb_cellX = thumb_originX + thumb_rowShift + thumb_col * (thumb_cellW + thumb_pad)
                            thumb_cellY = thumb_originY + thumb_row * (thumb_cellH + thumb_pad)
                            thumb_layer.alpha_composite(
                                img,
                                (thumb_cellX + (thumb_cellW - thumb_newW) // 2, thumb_cellY + (thumb_cellH - thumb_newH) // 2)
                            )

                        thumb_sheet = Image.new("RGB", (thumb_panel * 2, thumb_panel))
                        for thumb_side, thumb_bg in enumerate((thumb_leftBG, thumb_rightBG)):
                            thumb_base = Image.new("RGBA", (thumb_panel, thumb_panel), thumb_bg + (255,))
                            thumb_base.alpha_composite(thumb_layer)
                            thumb_sheet.paste(thumb_base.convert("RGB"), (thumb_side * thumb_panel, 0))

                        # BMP pixel rows are BGR, bottom row first, each row padded to a multiple of 4 bytes
                        thumb_stride = (thumb_sheet.width * 3 + 3) & ~3
                        thumb_pixelData = thumb_sheet.tobytes("raw", "BGR", thumb_stride, -1)
        except Exception:
            import traceback
            traceback.print_exc()
            thumb_pixelData = None

        # # Unused code - Maybe use later for checking if OBJD_CatID == BMP_catalogID
        # if len(mainFile_OBJD) == 1:
        #     OBJD_CatID = mainFile_OBJD[0][chunkHeaderSize + 82:chunkHeaderSize + 84], byteorder = "little"
        # elif len(mainFile_OBJD) > 1:
        #     for thumb_OBJD in mainFile_OBJD:
        #         if thumb_OBJD[chunkHeaderSize + 22:chunkHeaderSize + 24] == b"\xFF\xFF":
        #             OBJD_CatID = thumb_OBJD[chunkHeaderSize + 82:chunkHeaderSize + 84], byteorder = "little"

        # BMP_ ID should be Catalog ID from OBJD - It will be same as CTSS ID
        # Multi-tile objects have several OBJD - The catalogue OBJD is flagged by Sub Index -1 (b"\xFF\xFF")
        # Sub Index -1 at OBJD data offset 22 and holds 0 in its Catalog ID

        if thumb_pixelData is not None:
            for CTSS in mainFile_CTSS:
                BMP_catalogID = int.from_bytes(CTSS[8:10], byteorder="big")
                BMP_size = len(BMP_chunkHeader) + len(BMP_fileHeader) + len(thumb_pixelData)

                BMP_chunkHeader[4:8] = BMP_size.to_bytes(4, byteorder="big")
                BMP_chunkHeader[8:10] = BMP_catalogID.to_bytes(2, byteorder="big")

                chunk = BMP_chunkHeader + BMP_fileHeader + thumb_pixelData

                Main_copiedContent += chunk
        else:
            for chunk in mainFile_BMP:

                Main_copiedContent += chunk

        # ---------------- Private Global Writer -----------------------

        # Private copies are pre-edited so they skip the BHAV Changer loop - Only the Globals that were called are written
        for global_id in sorted(privGlobalMap):

            Main_copiedContent += BHAV_privGlobalChunks[global_id]

        # ---------------- BHAV Cycle Updater -----------------------

        # BHAV_cycle is written as is - The original User Placement BHAV is no longer chained from it
        # The User Placement slot keeps the original BHAV (or its copy) and that BHAV calls BHAV_cycle itself

        Main_copiedContent += BHAV_cycle

        # ----------------- Write Completed File ---------------------

        # Output name comes from the "New File Name" entry (falls back to New_Multi.iff)
        output_filename = self.new_file_name_var.get().strip() or "New_Multi.iff"
        if not output_filename.lower().endswith(".iff"):
            output_filename += ".iff"

        # Output directory comes from the "Save Path" panel (falls back to cwd)
        output_dir = self.save_path if self.save_path else os.getcwd()
        output_path = os.path.join(output_dir, output_filename)

        # Writing is where invalid save paths, missing permissions, or a full disk would surface
        # Raised as OSError and translated to a friendly message by the caller (on_combine_files)
        with open(output_path, "wb") as f:
            f.write(Main_copiedContent)

        # Companion text file listing every combined item, same name as the output .iff
        # Main File is first, the rest follow in the order they were selected
        txt_path = os.path.splitext(output_path)[0] + ".txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.fileName_list) + "\n")

        return output_path



    # -------------- Append Files Method ----------------------

    def MainFile_Append(self):

        # Adds more recolours into a Multi file that ReColbiner already made
        # The result matches what Combine gives if every file had been combined together in the first place
        # The Multi file is the Main File (selected first) - Every file selected after it is appended, in order
        # Follows MainFile_Copy section by section - Sections with the same name do the same job

        # -------------- Append Multi File Check ----------------------

        main_name = self.fileName_list[self.mainIdx]
        main_fileContents = self.fileContents_list[self.mainIdx]

        try:
            main_signature = self.Get_Match_Signature(main_fileContents)
        except ValueError as e:
            raise ValueError(f"'{main_name}': {e}")

        # Only Multi files made by ReColbiner have the 'Graphic Set Cycle - RCB' BHAV
        if not main_signature["is_multi"]:
            raise ValueError(
                f"'{main_name}' is not a Multi file made by ReColbiner - it has no 'Graphic Set Cycle - RCB' BHAV, "
                f"so nothing can be appended to it. Select the Multi file first, then the files to add."
            )

        append_indexes = [i for i in range(len(self.fileContents_list)) if i != self.mainIdx]
        if not append_indexes:
            raise ValueError("Nothing to append - select the Multi file first, then the files to add to it.")

        # -------------- Append Main File Copy Variable ----------------------

        headerSize = 64
        chunkHeaderSize = 76
        max_chunkID = 30000
        pos = headerSize

        # Header version 2.0 does not require rsmp
        TS1_IFFheader = (
            "49 46 46 20 46 49 4C 45 20 32 2E 30 3A 54 59 50"
            "45 20 46 4F 4C 4C 4F 57 45 44 20 42 59 20 53 49"
            "5A 45 00 20 4A 41 4D 49 45 20 44 4F 4F 52 4E 42"
            "4F 53 20 26 20 4D 41 58 49 53 20 31 39 39 36 00"
        )

        Main_copiedContent = bytearray.fromhex(TS1_IFFheader.replace(" ", ""))

        modifiedChunk_Types = {b"BHAV", b"BMP_", b"CTSS", b"DGRP", b"SPR2", b"OBJD", b"OBJf", b"PALT", b"TTAB", b"rsmp"}

        BHAV_cycle = None  # The Multi's own Change Graphic BHAV - Always written last, same as Combine

        # Everything already inside the Multi - New chunks get added on the end of the PALT, SPR2 and DGRP lists
        mainFile_BHAV = []
        mainFile_privGlobals = []  # Private copies of Globals - Combine writes these after the catalogue thumbnail
        mainFile_CTSS = []
        mainFile_OBJD = []
        mainFile_OBJf = []
        mainFile_BMP = []
        mainFile_TTAB = []
        mainFile_PALT = []
        mainFile_SPR2 = []
        mainFile_DGRP = []

        # -------------- Append Main File Copy ----------------------

        # Copies all data from the Multi that won't need to be altered into Main_copiedContent
        # Chunks that Combine writes in its own order are sorted into lists instead
        # The Change Graphic BHAV is spotted by name and kept apart from the other BHAVs
        # BHAVs found after the CTSS / BMP_ chunks are the private Globals Combine writes at the very end
        past_catalogue = False

        while pos < len(main_fileContents):

            if pos + 8 > len(main_fileContents):
                raise ValueError(f"'{main_name}' File ends in the middle of a chunk header.")

            chunkType = bytes(main_fileContents[pos:pos + 4])
            chunkSize = int.from_bytes(main_fileContents[pos + 4:pos + 8], byteorder="big")
            chunkEnd = pos + chunkSize
            chunk = main_fileContents[pos:chunkEnd]

            if chunkSize <= 0:
                raise ValueError(f"'{main_name}' Contains an invalid chunk and may be corrupted.")

            if chunkType not in modifiedChunk_Types:
                Main_copiedContent += chunk
            elif chunkType == b"BHAV":
                bhavName = bytes(chunk[12:76]).split(b"\x00")[0]
                if bhavName == self.MULTI_BHAV_NAME:
                    BHAV_cycle = bytearray(chunk)
                elif past_catalogue:
                    mainFile_privGlobals.append(chunk)  # BHAV after the CTSS / BMP_ - Private Global Writer's chunks
                else:
                    mainFile_BHAV.append(chunk)
            elif chunkType == b"PALT":
                mainFile_PALT.append(chunk)
            elif chunkType == b"SPR2":
                mainFile_SPR2.append(chunk)
            elif chunkType == b"DGRP":
                mainFile_DGRP.append(chunk)
            elif chunkType == b"CTSS":
                mainFile_CTSS.append(chunk)
                past_catalogue = True
            elif chunkType == b"OBJD":
                mainFile_OBJD.append(chunk)
            elif chunkType == b"OBJf":
                mainFile_OBJf.append(chunk)
            elif chunkType == b"BMP_":
                mainFile_BMP.append(chunk)
                past_catalogue = True
            elif chunkType == b"TTAB":
                mainFile_TTAB.append(chunk)

            pos = chunkEnd

        if BHAV_cycle is None or not mainFile_OBJD:
            raise ValueError(f"'{main_name}' is missing its Change Graphic BHAV or OBJD - it may be corrupted.")

        # -------------- Append Existing Multi Layout ----------------------

        # Works out how the Multi was built, so new files can carry on from where it stopped
        # Step between graphics (block width) is stored at BHAV_cycle[130:132] - Same field BHAV Cycle Updater fills
        # Number of Graphics is stored in the OBJD - It equals number of files * block width
        # So Number of Graphics / block width is the number of files already in the Multi
        # The cycle BHAV holds no file count of its own - It reads Number of Graphics from the OBJD

        shared_blockWidth = int.from_bytes(BHAV_cycle[130:132], byteorder="little")
        existing_numGraphics = int.from_bytes(
            mainFile_OBJD[0][chunkHeaderSize + 8:chunkHeaderSize + 10], byteorder="little")

        if (shared_blockWidth < 1 or existing_numGraphics < shared_blockWidth
                or existing_numGraphics % shared_blockWidth != 0):
            raise ValueError(
                f"'{main_name}' graphic numbering isn't in a layout ReColbiner recognises "
                f"(block width {shared_blockWidth}, Number of Graphics {existing_numGraphics}). "
                f"Use Combine on the original files instead."
            )

        existing_fileCount = existing_numGraphics // shared_blockWidth
        total_fileCount = existing_fileCount + len(append_indexes)

        # DGRP, PALT and SPR2 all share the blockwidth - Every ID already in the Multi must sit inside the blocks
        for chunk in mainFile_DGRP + mainFile_PALT + mainFile_SPR2:
            if int.from_bytes(chunk[8:10], byteorder="big") >= 100 + (existing_fileCount * shared_blockWidth):
                raise ValueError(
                    f"'{main_name}' has IDs outside the layout ReColbiner expects. "
                    f"Use Combine on the original files instead."
                )

        # Check to ensure amount of chunks in total will not exceed max_chunkID
        required_space = 100 + (total_fileCount * shared_blockWidth)
        if required_space > max_chunkID:
            raise ValueError(
                f"Cannot fit {total_fileCount} files at a {shared_blockWidth}-wide block "
                f"each - total space required ({required_space}) exceeds the maximum "
                f"allowed ({max_chunkID}). Reduce the number of files."
            )

        # -------------- Append Existing Multi Dynamic Sprite Layout ----------------------

        # Combine stored everything about the Main File's dynamic sprites inside the Multi itself
        # OBJD Daily Depreciation [148:150] holds the original Number of Dynamic Sprites
        # OBJD Dynamic Sprite Base ID [204:206] was shifted into the Multi's first block (ID 100 is offset 0)
        # So the Main File's dynamic ranges are rebuilt as offsets inside block 0 - Same merge as the Range Scanner
        # Every file's Nth dynamic range pairs with the Main File's Nth range, same as Combine

        dynamicBase_IDs = []
        main_dynamic: list[tuple[int, int]] = []

        for chunk in mainFile_OBJD:
            objd_base = int.from_bytes(chunk[204:206], byteorder="little")
            objd_count = int.from_bytes(chunk[148:150], byteorder="little")
            if objd_base:
                dynamicBase_IDs.append(objd_base)
            if objd_base and objd_count:
                if objd_base < 100:
                    raise ValueError(
                        f"'{main_name}' has a Dynamic Sprite Base ID below 100, so its dynamic sprites can't be "
                        f"traced back to their offsets. Use Combine on the original files instead."
                    )
                main_dynamic.append((objd_base, objd_count))

        main_merged: list[tuple[int, int]] = []
        for range_start, range_count in sorted(main_dynamic):
            if main_merged and range_start < main_merged[-1][0] + main_merged[-1][1]:
                range_end = max(main_merged[-1][0] + main_merged[-1][1], range_start + range_count)
                main_merged[-1] = (main_merged[-1][0], range_end - main_merged[-1][0])
            else:
                main_merged.append((range_start, range_count))

        main_dynamic_starts = [range_start - 100 for range_start, _ in main_merged]
        main_zones = [range(s - 100, s - 100 + c) for s, c in main_merged]
        main_zone = {offset for zone in main_zones for offset in zone}

        # Highest internal offset any SPR2 in the Multi uses - Sets how far the Dynamic Init wrapper loops
        largest_SPR2_offset = max(
            ((int.from_bytes(chunk[8:10], byteorder="big") - 100) % shared_blockWidth for chunk in mainFile_SPR2),
            default=0)

        # The Multi must carry its Dynamic Init wrapper (and copies) if the Main File had dynamic sprites
        # They share one name - Found here so they can be updated once every file's offsets are known
        dynInit_chunks = [chunk for chunk in mainFile_BHAV
                          if bytes(chunk[12:76]).split(b"\x00")[0] == self.DYNINIT_BHAV_NAME]

        if main_merged and not dynInit_chunks:
            raise ValueError(
                f"'{main_name}' has dynamic sprites but no Dynamic Init BHAV - it was made by an older version of "
                f"ReColbiner. Use Combine on the original files instead."
            )

        # ----------------- Append Chunk Getter ---------------------

        # Same as Combine, but only for the files being appended
        # newDGRP_chunks[0] holds the first appended file's chunks, newDGRP_chunks[1] the second's etc

        newDGRP_chunks = []
        newPALT_chunks = []
        newSPR2_chunks = []

        for append_index in append_indexes:
            fileContents = self.fileContents_list[append_index]
            file_DGRP = []
            file_PALT = []
            file_SPR2 = []

            pos = headerSize
            while pos < len(fileContents):

                if pos + 8 > len(fileContents):
                    raise ValueError(f"'{self.fileName_list[append_index]}' File ends in the middle of chunk header.")

                chunkType = bytes(fileContents[pos:pos + 4])
                chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")
                chunkEnd = pos + chunkSize

                if chunkSize <= 0:
                    raise ValueError(
                        f"'{self.fileName_list[append_index]}' Contains an invalid chunk and may be corrupted."
                    )

                if chunkType == b"DGRP":
                    file_DGRP.append(fileContents[pos:chunkEnd])
                if chunkType == b"PALT":
                    file_PALT.append(fileContents[pos:chunkEnd])
                if chunkType == b"SPR2":
                    file_SPR2.append(fileContents[pos:chunkEnd])

                pos = chunkEnd

            # Every file needs at least one DGRP, PALT and SPR2
            required_chunks = (("DGRP", file_DGRP), ("PALT", file_PALT), ("SPR2", file_SPR2))
            missing_types = [name for name, chunks in required_chunks if not chunks]

            if missing_types:
                raise ValueError(
                    f"'{self.fileName_list[append_index]}' Has no {', '.join(missing_types)} chunks - "
                    f"It isn't a placeable object and can't be combined."
                )

            newDGRP_chunks.append(file_DGRP)
            newPALT_chunks.append(file_PALT)
            newSPR2_chunks.append(file_SPR2)

        # ----------------- Append Chunk Sorter ---------------------

        # Sorts each file's chunks in ascending order by ID, exactly as Combine does

        for file_DGRP in newDGRP_chunks:
            file_DGRP.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        for file_PALT in newPALT_chunks:
            file_PALT.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        for file_SPR2 in newSPR2_chunks:
            file_SPR2.sort(key=lambda chunkSort: int.from_bytes(chunkSort[8:10], byteorder="big"))

        # ----------------- Append DGRP Padder ---------------------

        # Appended files with fewer DGRP than the Multi's original Main File get their DGRP list repeated up to its count
        # The original Main File isn't selected here, but Combine always put its DGRP in the Multi's first block
        # That block is ID 100 up to 100 + shared_blockWidth - so counting DGRP in it gives the Main File's count
        # Each ID minus 100 gives the internal offset the Main File's animation expects
        # Runs after the Chunk Sorter so repeats follow ascending ID order - Sorting afterwards would group the copies
        # Repeats cycle in order - 2 DGRP needing 6 gives D1.1, D2.1, D1.2, D2.2, D1.3, D2.3
        # Runs before the Block Width Check so that check sees the padded offsets
        # Files with the same or more DGRP than the Main File are left exactly as they were

        main_DGRP_ids = sorted(
            int.from_bytes(chunk[8:10], byteorder="big") for chunk in mainFile_DGRP
            if 100 <= int.from_bytes(chunk[8:10], byteorder="big") < 100 + shared_blockWidth
        )
        main_DGRP_count = len(main_DGRP_ids)
        main_DGRP_offsets = [old_id - main_DGRP_ids[0] for old_id in main_DGRP_ids]  # Empty if the Main File had no DGRP

        if main_DGRP_count:

            for i, file_DGRP in enumerate(newDGRP_chunks):
                if not file_DGRP or len(file_DGRP) >= main_DGRP_count:
                    continue

                base_id = int.from_bytes(file_DGRP[0][8:10], byteorder="big")  # Lowest ID - Sorted ascending above
                original_DGRP = list(file_DGRP)
                padded_DGRP = []

                for j in range(main_DGRP_count):
                    # bytearray() makes a true copy so each repeat can carry its own ID
                    chunk = bytearray(original_DGRP[j % len(original_DGRP)])
                    padded_id = base_id + main_DGRP_offsets[j]

                    if padded_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[append_indexes[i]]}': Padded DGRP ID {padded_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    chunk[8:10] = padded_id.to_bytes(2, byteorder="big")
                    padded_DGRP.append(chunk)

                newDGRP_chunks[i] = padded_DGRP

        # ----------------- Append SPR2 Dynamic Sprite Range Scanner ---------------------

        # Same scan as Combine, for the appended files only - Reads each file's own OBJD
        # new_dynamic_ranges[appended_index] = [(first ID, count), ...] in ID order, empty if no dynamic sprites

        new_dynamic_ranges = []

        for append_index in append_indexes:
            fileContents = self.fileContents_list[append_index]
            file_dynamic: list[tuple[int, int]] = []
            pos = headerSize

            while pos + 8 <= len(fileContents):
                chunkType = bytes(fileContents[pos:pos + 4])
                chunkSize = int.from_bytes(fileContents[pos + 4:pos + 8], byteorder="big")

                if chunkSize <= 0:
                    break

                if chunkType == b"OBJD" and chunkSize >= 208:
                    objd_base = int.from_bytes(fileContents[pos + 204:pos + 206], byteorder="little")
                    objd_count = int.from_bytes(fileContents[pos + 206:pos + 208], byteorder="little")
                    if objd_base and objd_count:
                        file_dynamic.append((objd_base, objd_count))

                pos += chunkSize

            merged_ranges: list[tuple[int, int]] = []

            for range_start, range_count in sorted(file_dynamic):
                if merged_ranges and range_start < merged_ranges[-1][0] + merged_ranges[-1][1]:
                    range_end = max(merged_ranges[-1][0] + merged_ranges[-1][1], range_start + range_count)
                    merged_ranges[-1] = (merged_ranges[-1][0], range_end - merged_ranges[-1][0])
                else:
                    merged_ranges.append((range_start, range_count))

            new_dynamic_ranges.append(merged_ranges)

        # ----------------- Append Block Width Check ---------------------

        # The block width was fixed when the Multi was made - It can't change without renumbering every graphic
        # Combine grows the block when any file needs more room - So each appended file is measured the same way
        # Measured the way the Block Width Scanner does: DGRP spread, SPR2 spread (dynamic sprites land past the
        # Main File's range offset), and the longest chunk count across DGRP, PALT and SPR2
        # If any of these reach the block width Combine would have picked a wider block
        # So the result couldn't match Combine - Stops here and asks for Combine instead

        for i, file_DGRP in enumerate(newDGRP_chunks):
            fileName = self.fileName_list[append_indexes[i]]
            file_SPR2 = newSPR2_chunks[i]

            length_offset = max(len(file_DGRP), len(newPALT_chunks[i]), len(file_SPR2))

            for kind, chunk_list in (("DGRP", file_DGRP), ("SPR2", file_SPR2)):
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in chunk_list]
                internal_offset = max(old_id - old_ids[0] for old_id in old_ids)

                if kind == "SPR2":
                    for range_number, (own_start, own_count) in enumerate(new_dynamic_ranges[i]):
                        if range_number >= len(main_dynamic_starts):
                            break

                        flags = [j - own_start for j in old_ids if own_start <= j < own_start + own_count]
                        if flags:
                            internal_offset = max(internal_offset, main_dynamic_starts[range_number] + max(flags))

                max_internal_offset = max(internal_offset, length_offset)

                if max_internal_offset >= shared_blockWidth:
                    raise ValueError(
                        f"'{fileName}': its {kind} IDs or chunk counts need a block width above {max_internal_offset} but '{main_name}' was "
                        f"built with a block width of {shared_blockWidth}. Appending would mean renumbering "
                        f"everything already in the Multi - use Combine on all the original files instead."
                    )

        # ----------------- Append DGRP Offset Calculator ---------------------

        # Same numbering as Combine - Nth DGRP of each new file takes the Main File's Nth DGRP internal offset
        # Main File's pattern comes from the Multi's first block - main_DGRP_offsets worked out in the DGRP Padder above
        # Extras beyond the Main File's DGRP count take the unused offsets of the block (lowest first)
        # First appended file takes the next free block after the files already in the Multi

        DGRP_offsetMaps = []  # DGRP_offsetMaps[appended_index][old_DGRP_id] = new_DGRP_id

        spare_DGRP_offsets = [o for o in range(shared_blockWidth) if o not in set(main_DGRP_offsets)]

        for i, file_DGRP in enumerate(newDGRP_chunks):
            file_index = existing_fileCount + i  # Position this file will have inside the Multi
            offset_map = {}

            if file_DGRP:
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_DGRP]

                for position, old_id in enumerate(old_ids):
                    if not main_DGRP_offsets:
                        internal_offset = old_id - old_ids[0]  # No Main pattern - Keep the file's own spacing
                    elif position < len(main_DGRP_offsets):
                        internal_offset = main_DGRP_offsets[position]
                    elif position - len(main_DGRP_offsets) < len(spare_DGRP_offsets):
                        internal_offset = spare_DGRP_offsets[position - len(main_DGRP_offsets)]
                    else:
                        raise ValueError(
                            f"'{self.fileName_list[append_indexes[i]]}': {len(old_ids)} DGRP don't fit inside a "
                            f"{shared_blockWidth}-wide block alongside the Main File's DGRP pattern."
                        )

                    new_id = 100 + (file_index * shared_blockWidth) + internal_offset

                    if new_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[append_indexes[i]]}': Calculated DGRP ID {new_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    offset_map[old_id] = new_id

            DGRP_offsetMaps.append(offset_map)

        # ----------------- Append PALT Offset Calculator ---------------------

        # Same numbering as Combine - New file's PALT lands at 100 + (file position in Multi * block width)
        # Keeps the file's own internal distance between PALT IDs, same as DGRP above

        PALT_offsetMaps = []  # PALT_offsetMaps[appended_index][old_PALT_id] = new_PALT_id

        for i, file_PALT in enumerate(newPALT_chunks):
            file_index = existing_fileCount + i  # Position this file will have inside the Multi
            offset_map = {}

            if file_PALT:
                old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_PALT]
                for position, old_id in enumerate(old_ids):
                    new_id = 100 + (file_index * shared_blockWidth) + position  # Sequential, same as Combine

                    if new_id > max_chunkID:
                        raise ValueError(
                            f"'{self.fileName_list[append_indexes[i]]}': Calculated PALT ID {new_id} exceeds "
                            f"the maximum allowed ({max_chunkID})."
                        )

                    offset_map[old_id] = new_id

            PALT_offsetMaps.append(offset_map)

        # ----------------- Append SPR2 Offset Calculator ---------------------

        # Same rules as Combine - Dynamic sprite flag is SPR2 ID minus Dynamic Base ID
        # A copied dynamic sprite must sit the same distance from the base as in the Main File
        # So each file's dynamic sprites take the Main File's range offset plus their own flag number
        # Every other sprite keeps its own offset from the file's lowest SPR2 ID
        # A sprite whose own offset is already taken by a dynamic sprite moves to a spare offset
        # Spare offsets run lowest first, outside the Main File's dynamic range before inside it
        # The Main File's ranges (main_zones) were rebuilt from the Multi's OBJD above
        # largest_SPR2_offset already holds the Multi's highest offset - It only ever grows here

        SPR2_offsetMaps = []  # SPR2_offsetMaps[appended_index][old_SPR2_id] = new_SPR2_id

        for i, file_SPR2 in enumerate(newSPR2_chunks):
            file_index = existing_fileCount + i  # Position this file will have inside the Multi
            offset_map = {}

            old_ids = [int.from_bytes(chunk[8:10], byteorder="big") for chunk in file_SPR2]
            own_dynamic = new_dynamic_ranges[i]  # Ranges past the Main File's count stay static
            file_name = self.fileName_list[append_indexes[i]]
            internal_offsets = {}

            # Dynamic sprites first, they keep their flag number
            for range_number, (own_start, own_count) in enumerate(own_dynamic[:len(main_zones)]):
                for old_id in old_ids:
                    if own_start <= old_id < own_start + own_count:
                        internal_offsets[old_id] = main_zones[range_number].start + (old_id - own_start)

            for old_id, internal_offset in internal_offsets.items():
                if not 0 <= internal_offset < shared_blockWidth:
                    raise ValueError(
                        f"'{file_name}': Dynamic SPR2 {old_id} would take internal offset {internal_offset}, "
                        f"outside the {shared_blockWidth}-wide block. Its flag is too far from the Dynamic Base ID."
                    )

            if len(set(internal_offsets.values())) < len(internal_offsets):
                raise ValueError(
                    f"'{file_name}': Two dynamic SPR2 would take the same internal offset. "
                    f"A dynamic range is longer than the Main File's and runs into the next range."
                )

            taken = set(internal_offsets.values())

            # Everything else keeps its own offset from the file's lowest ID
            # Sprites whose own offset is taken, or too wide for the block, wait for a spare offset
            own_offsets = {old_id: old_id - old_ids[0] for old_id in old_ids if old_id not in internal_offsets}
            displaced = []

            for old_id, own_offset in own_offsets.items():
                if own_offset < shared_blockWidth and own_offset not in taken:
                    internal_offsets[old_id] = own_offset
                else:
                    displaced.append(old_id)

            if displaced:
                unused = [o for o in range(shared_blockWidth)
                          if o not in taken and o not in own_offsets.values()]
                spare = [o for o in unused if o not in main_zone] + [o for o in unused if o in main_zone]

                if len(displaced) > len(spare):
                    raise ValueError(
                        f"'{file_name}': {len(old_ids)} SPR2 don't fit inside a "
                        f"{shared_blockWidth}-wide block."
                    )

                for old_id, internal_offset in zip(displaced, spare):
                    internal_offsets[old_id] = internal_offset

            for old_id in old_ids:
                internal_offset = internal_offsets[old_id]

                new_id = 100 + (file_index * shared_blockWidth) + internal_offset

                if new_id > max_chunkID:
                    raise ValueError(
                        f"'{file_name}': Calculated SPR2 ID {new_id} exceeds "
                        f"the maximum allowed ({max_chunkID})."
                    )

                if internal_offset > largest_SPR2_offset:
                    largest_SPR2_offset = internal_offset

                offset_map[old_id] = new_id

            SPR2_offsetMaps.append(offset_map)

        # ----------------- Append PALT Changer ---------------------

        # PALT ID changing - Builds an old-ID ---> new-ID map per appended file
        # So the SPR2 can point back at their own PALT
        # Changed chunks are added onto the end of the Multi's own PALT list

        PALT_IDmaps = []

        for i, file_PALT in enumerate(newPALT_chunks):
            ID_map = {}

            for chunk in file_PALT:
                oldPALT_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newPALT_ID = PALT_offsetMaps[i][oldPALT_ID]

                ID_map[oldPALT_ID] = newPALT_ID

                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newPALT_ID.to_bytes(2, byteorder="big")

                mainFile_PALT.append(chunk)

            PALT_IDmaps.append(ID_map)

        # ----------------- Append SPR2 Changer ---------------------

        # SPR2 ID changing - Any PALT references inside the SPR2 are remapped through this file's PALT_IDmaps entry
        # So the SPR2 keeps pointing at the PALT palette it originally used

        SPR2_IDmaps = []
        NULL_PALT = 0xA3A3  # "Use default palette" marker - never a real PALT ID, leave untouched

        for i, file_SPR2 in enumerate(newSPR2_chunks):
            ID_map = {}
            filePALT_map = PALT_IDmaps[i]
            file_offset_map = SPR2_offsetMaps[i]

            for chunk in file_SPR2:
                oldSPR2_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newSPR2_ID = file_offset_map[oldSPR2_ID]

                ID_map[oldSPR2_ID] = newSPR2_ID

                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newSPR2_ID.to_bytes(2, byteorder="big")

                version = int.from_bytes(chunk[chunkHeaderSize:chunkHeaderSize + 4], byteorder='little')

                if version == 1000:
                    sprite_count = int.from_bytes(chunk[chunkHeaderSize + 4:chunkHeaderSize + 8], byteorder='little')
                    offset_table = []
                    offsetT_pos = chunkHeaderSize + 12  # Location of Offset Table

                    # Default PALT ID - 4 byte - remap using the ORIGINAL ID this field held
                    oldDefault_PALT = int.from_bytes(chunk[chunkHeaderSize + 8:chunkHeaderSize + 12], byteorder="little")
                    newDefault_PALT = filePALT_map.get(oldDefault_PALT, oldDefault_PALT)
                    chunk[chunkHeaderSize + 8:chunkHeaderSize + 12] = newDefault_PALT.to_bytes(4, byteorder="little")

                    # PALT IDs for each sprite - 2 bytes
                    for j in range(sprite_count):
                        offset_table.append(int.from_bytes(chunk[offsetT_pos:offsetT_pos + 4], byteorder='little'))
                        offsetT_pos += 4

                        PALT_IDpos = chunkHeaderSize + offset_table[j] + 8  # Skip Width(2)+Height(2)+Flags(4)
                        oldSprite_PALT = int.from_bytes(chunk[PALT_IDpos:PALT_IDpos + 2], byteorder='little')

                        if oldSprite_PALT == NULL_PALT:
                            newSprite_PALT = NULL_PALT
                        else:
                            newSprite_PALT = filePALT_map.get(oldSprite_PALT, oldSprite_PALT)

                        chunk[PALT_IDpos:PALT_IDpos + 2] = newSprite_PALT.to_bytes(2, byteorder="little")

                elif version == 1001:
                    # Field order is swapped vs 1000: Default palette comes before Sprite count
                    oldDefault_PALT = int.from_bytes(chunk[chunkHeaderSize + 4:chunkHeaderSize + 8], byteorder="little")
                    newDefault_PALT = filePALT_map.get(oldDefault_PALT, oldDefault_PALT)
                    chunk[chunkHeaderSize + 4:chunkHeaderSize + 8] = newDefault_PALT.to_bytes(4, byteorder="little")

                    sprite_count = int.from_bytes(chunk[chunkHeaderSize + 8:chunkHeaderSize + 12], byteorder='little')

                    # No offset table in 1001 - Sprites are walked sequentially using each sprite's own "Sprite size"
                    pos = chunkHeaderSize + 12
                    for j in range(sprite_count):
                        sprite_start = pos
                        sprite_size = int.from_bytes(chunk[pos + 4:pos + 8], byteorder='little')

                        # Palette sits after Sprite version(4) + Sprite size(4) + Width(2) + Height(2) + Flags(4)
                        PALT_IDpos = sprite_start + 16
                        oldSprite_PALT = int.from_bytes(chunk[PALT_IDpos:PALT_IDpos + 2], byteorder='little')

                        if oldSprite_PALT == NULL_PALT:
                            newSprite_PALT = NULL_PALT
                        else:
                            newSprite_PALT = filePALT_map.get(oldSprite_PALT, oldSprite_PALT)

                        chunk[PALT_IDpos:PALT_IDpos + 2] = newSprite_PALT.to_bytes(2, byteorder="little")

                        pos = sprite_start + 8 + sprite_size

                else:
                    raise ValueError(
                        f"'{self.fileName_list[append_indexes[i]]}': Unsupported SPR2 version {version}")

                mainFile_SPR2.append(chunk)

            SPR2_IDmaps.append(ID_map)

        # ----------------- Append DGRP Changer ---------------------

        # DGRP ID changing - Every sprite reference inside is remapped through this file's SPR2_IDmaps entry
        # So the DGRP keeps pointing at the SPR2 sprite it originally used

        # Largest DGRP ID in the Multi before anything is appended
        # An OBJD Base Graphic that matched no DGRP was set to this + 1 by Combine
        old_largestDGRP_ID = max((int.from_bytes(chunk[8:10], byteorder="big") for chunk in mainFile_DGRP), default=0)

        for i, file_DGRP in enumerate(newDGRP_chunks):
            fileSPR2_map = SPR2_IDmaps[i]
            file_offset_map = DGRP_offsetMaps[i]

            for chunk in file_DGRP:

                oldDGRP_ID = int.from_bytes(chunk[8:10], byteorder='big')
                newDGRP_ID = file_offset_map[oldDGRP_ID]

                # Header ID field in Big Endian - Fills from the back - Leading 00s
                chunk[8:10] = newDGRP_ID.to_bytes(2, byteorder="big")

                pos = chunkHeaderSize
                version = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                pos += 2

                if version in (20000, 20001):
                    image_count = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                    pos += 2
                elif version in (20003, 20004):
                    image_count = int.from_bytes(chunk[pos:pos + 4], byteorder="little")
                    pos += 4
                else:
                    raise ValueError(
                        f"'{self.fileName_list[append_indexes[i]]}': Unsupported DGRP version {version}")

                for j in range(image_count):

                    if version in (20000, 20001):
                        sprite_count = int.from_bytes(chunk[pos:pos + 2], byteorder="little")
                        pos += 2 + 1 + 1  # Sprite count(2) + Direction flags(1) + Zoom level(1)
                    else:  # 20003, 20004
                        pos += 4 + 4  # Direction flags(4) + Zoom level(4)
                        sprite_count = int.from_bytes(chunk[pos:pos + 4], byteorder="little")
                        pos += 4  # Sprite count(4)

                    for k in range(sprite_count):

                        if version in (20000, 20001):
                            pos += 2  # Type(2)
                            spr_idpos = pos
                            spr_idsize = 2
                            pos += spr_idsize  # SPR chunk ID
                            pos += 2 + 2 + 2 + 2
                            # SPR frame number(2) + Flags(2) + Sprite X offset(2) + Sprite Y offset(2)

                            if version == 20001:
                                pos += 4  # Object Z offset(4)

                        else:  # 20003, 20004
                            spr_idpos = pos
                            spr_idsize = 4
                            pos += spr_idsize  # SPR chunk ID
                            pos += 4 + 4 + 4 + 4 + 4
                            # SPR frame num(4) + Sprite X off(4) + Sprite Y off(4) + Object Z off(4) + Flags(4)

                            if version == 20004:
                                pos += 4 + 4  # Object X offset(4) + Object Y offset(4)

                        oldSPR2_ref = int.from_bytes(chunk[spr_idpos:spr_idpos + spr_idsize], byteorder="little")

                        # A reference with no matching SPR2 is an invisible sprite - Points at 0, same as Combine
                        if oldSPR2_ref in fileSPR2_map:
                            newSPR2_ref = fileSPR2_map[oldSPR2_ref]
                        else:
                            newSPR2_ref = 0

                        chunk[spr_idpos:spr_idpos + spr_idsize] = newSPR2_ref.to_bytes(spr_idsize, byteorder="little")

                mainFile_DGRP.append(chunk)

        # mainFile_DGRP now holds the Multi's DGRPs plus the appended ones (DGRP Changer)
        new_largestDGRP_ID = max((int.from_bytes(chunk[8:10], byteorder="big") for chunk in mainFile_DGRP), default=0)

        # ----------------- Append OBJD Changer ---------------------

        # Updates Number of Graphics in every OBJD chunk, and Number of Dynamic Sprites where the object has them
        # Everything else Combine changes in the OBJD was done when the Multi was made and stays as it is:
        # Initial / Daily Depreciation [146:150] keep the ORIGINAL counts, Dynamic Base ID is already shifted,
        # Attributes, User Placement and Init trees are already pointing at the Multi's BHAVs
        # The cycle BHAV isn't touched - Its block width and Attribute stay the same as the Multi was built with

        numGraphics = total_fileCount * shared_blockWidth  # Must be greater than distance from Base ID

        if numGraphics > max_chunkID:
            raise ValueError(
                f"Number of Graphics {numGraphics} out of bounds (max {max_chunkID}) with {total_fileCount} files. "
                f"Try fewer objects."
            )

        for chunk in mainFile_OBJD:
            # A Base Graphic that matched no DGRP was set to largest ID + 1 when the Multi was made
            # Combine would set it to the new largest ID + 1, so it moves up with the new DGRPs
            base_graphic = int.from_bytes(chunk[chunkHeaderSize + 6:chunkHeaderSize + 8], byteorder="little")
            if base_graphic == old_largestDGRP_ID + 1:
                chunk[chunkHeaderSize + 6:chunkHeaderSize + 8] = (new_largestDGRP_ID + 1).to_bytes(2, byteorder="little")

            chunk[chunkHeaderSize + 8:chunkHeaderSize + 10] = numGraphics.to_bytes(2, byteorder="little")

            # Number of Dynamic Sprites - Combine sets it to Number of Graphics when the object has any
            if chunk[206:208] != b'\x00\x00':
                chunk[206:208] = numGraphics.to_bytes(2, byteorder="little")

        # ----------------- Append BHAV DynamicInit Updater ---------------------

        # The Dynamic Init wrapper loops over every sprite offset in a block - Combine sets that from the largest
        # SPR2 internal offset of ALL files, so it has to be recalculated with the appended files included
        # Same formula as Combine - The wrapper and every copy of it (they share one name) take the new loop amount
        # Backwards walk and block width fields stay as they were - Dynamic Base IDs and block width never change here

        if dynInit_chunks and dynamicBase_IDs:
            loop_amount = (largest_SPR2_offset + 1 + max(0, 100 - min(dynamicBase_IDs))
                           + (max(dynamicBase_IDs) - min(dynamicBase_IDs)))

            for chunk in dynInit_chunks:
                chunk[142:144] = loop_amount.to_bytes(2, byteorder="little")

        # ---------------- Append Catalogue Thumbnail (BMP_) -----------------------

        # Rebuilds the swatch sheet so it shows every file, old and new, in the same order as the graphic cycle
        # Combine draws the sheet from the original files - The originals aren't kept inside the Multi
        # So each existing file's picture is rebuilt from the Multi itself
        # A copy of the Multi is made with the OBJD Base Graphic moved on to that file's block of DGRP
        # Appended files use the original files, same as Combine
        # If a swatch can't be built the Multi's old thumbnail is kept so the object never has no thumbnail

        BMP_chunkHeaderHEX = (
            "42 4D 50 5F 00 00 20 E2 07 D0 00 10 43 61 74 61"
            "6C 6F 67 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00"
        )

        BMP_fileHeaderHEX = (
            "42 4D 00 00 00 00 00 00 00 00 36 00 00 00 28 00"
            "00 00 4A 00 00 00 25 00 00 00 01 00 18 00 00 00"
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
            "00 00 00 00 00 00"
        )

        BMP_chunkHeader = bytearray.fromhex(BMP_chunkHeaderHEX.replace(" ", ""))
        BMP_fileHeader = bytearray.fromhex(BMP_fileHeaderHEX.replace(" ", ""))

        # Panel background colours (R, G, B) - the same in every Maxis catalogue thumbnail
        thumb_leftBG = (104, 164, 184)
        thumb_rightBG = (152, 196, 208)

        thumb_panel = 37    # Width and height of each half
        thumb_pad = 1       # Empty pixels around the edge of a panel and between swatches

        # OBJD Base Graphic always points into the first file's block of DGRP, 100 up to 100 + block width
        existing_DGRPids = set()
        for chunk in mainFile_DGRP:
            DGRP_ID = int.from_bytes(chunk[8:10], byteorder="big")
            if DGRP_ID < 100 + shared_blockWidth:
                existing_DGRPids.add(DGRP_ID)

        thumb_pixelData = None
        # noinspection PyBroadException
        try:
            if Image is not None:

                thumb_previews = []

                # Existing files first - A copy of the Multi per file containing only that file's block of DGRP
                # Every OBJD Base Graphic that points at a DGRP is shifted on to that block
                # An unmapped Base Graphic (points at no DGRP) can't be shifted - Leaving only this file's DGRP
                # in the copy means the preview still can't pick up another file's graphics
                for existing_index in range(existing_fileCount):
                    block_start = 100 + (existing_index * shared_blockWidth)
                    thumb_source = bytearray(main_fileContents[:headerSize])
                    pos = headerSize
                    while pos < len(main_fileContents):
                        chunkType = bytes(main_fileContents[pos:pos + 4])
                        chunkSize = int.from_bytes(main_fileContents[pos + 4:pos + 8], byteorder="big")
                        thumb_chunk = bytearray(main_fileContents[pos:pos + chunkSize])

                        if chunkType == b"DGRP":
                            thumb_DGRP_ID = int.from_bytes(thumb_chunk[8:10], byteorder="big")
                            if not block_start <= thumb_DGRP_ID < block_start + shared_blockWidth:
                                pos += chunkSize
                                continue  # Another file's DGRP - Left out of this copy

                        if chunkType == b"OBJD" and chunkSize - chunkHeaderSize >= 24:
                            thumb_baseGraphic = int.from_bytes(
                                thumb_chunk[chunkHeaderSize + 6:chunkHeaderSize + 8], byteorder="little")
                            if thumb_baseGraphic in existing_DGRPids:
                                thumb_shifted = thumb_baseGraphic + (existing_index * shared_blockWidth)
                                thumb_chunk[chunkHeaderSize + 6:chunkHeaderSize + 8] = \
                                    thumb_shifted.to_bytes(2, byteorder="little")

                        thumb_source += thumb_chunk
                        pos += chunkSize
                    thumb_previews.append(self.Get_Preview_Image(thumb_source))

                # Appended files next - Their own original files, the same as Combine uses
                for append_index in append_indexes:
                    thumb_previews.append(self._get_cached_preview(self.fileName_list[append_index]))

                # Every file's preview, in the same order as the graphic cycle, cropped to its visible pixels
                thumb_images = []
                for thumb_preview in thumb_previews:
                    if thumb_preview is not None:
                        thumb_bbox = thumb_preview.convert("RGBA").getchannel("A").getbbox()
                        if thumb_bbox:
                            thumb_images.append(thumb_preview.convert("RGBA").crop(thumb_bbox))

                if len(thumb_images) >= 2:
                    thumb_count = len(thumb_images)
                    thumb_space = thumb_panel - 2 * thumb_pad

                    # Tries every column count and keeps the layout with the largest swatches
                    # A tall object (statue) prefers a wide row, a wide object (sofa) a tall column
                    thumb_layouts = []
                    for thumb_cols in range(1, thumb_count + 1):
                        thumb_rows = -(-thumb_count // thumb_cols)
                        thumb_cellW = (thumb_space - (thumb_cols - 1) * thumb_pad) // thumb_cols
                        thumb_cellH = (thumb_space - (thumb_rows - 1) * thumb_pad) // thumb_rows
                        if thumb_cellW < 1 or thumb_cellH < 1:
                            continue
                        # One shared scale so every swatch stays comparable (never enlarged)
                        thumb_scale = min(1.0, min(min(thumb_cellW / img.width, thumb_cellH / img.height) for img in thumb_images))
                        thumb_score = (thumb_scale, -(thumb_rows * thumb_cols - thumb_count))  # Bigger first, then fewer empty cells
                        thumb_layouts.append((thumb_score, thumb_cols, thumb_rows, thumb_cellW, thumb_cellH, thumb_scale))

                    if thumb_layouts:
                        thumb_best = max(thumb_layouts, key=lambda layout: layout[0])
                        thumb_cols, thumb_rows, thumb_cellW, thumb_cellH, thumb_scale = thumb_best[1:]
                        thumb_originX = (thumb_panel - (thumb_cols * thumb_cellW + (thumb_cols - 1) * thumb_pad)) // 2
                        thumb_originY = (thumb_panel - (thumb_rows * thumb_cellH + (thumb_rows - 1) * thumb_pad)) // 2

                        # Swatches are placed on one transparent 37x37 layer, then pasted onto both backgrounds
                        thumb_layer = Image.new("RGBA", (thumb_panel, thumb_panel), (0, 0, 0, 0))
                        for thumb_index, img in enumerate(thumb_images):
                            thumb_row, thumb_col = divmod(thumb_index, thumb_cols)
                            thumb_newW = max(1, round(img.width * thumb_scale))
                            thumb_newH = max(1, round(img.height * thumb_scale))
                            thumb_resample = Image.Resampling.LANCZOS if thumb_scale < 1 else Image.Resampling.NEAREST
                            img = img.resize((thumb_newW, thumb_newH), thumb_resample)

                            # A short last row is centred
                            thumb_inRow = thumb_cols if thumb_row < thumb_rows - 1 else thumb_count - (thumb_rows - 1) * thumb_cols
                            thumb_rowShift = ((thumb_cols - thumb_inRow) * (thumb_cellW + thumb_pad)) // 2
                            thumb_cellX = thumb_originX + thumb_rowShift + thumb_col * (thumb_cellW + thumb_pad)
                            thumb_cellY = thumb_originY + thumb_row * (thumb_cellH + thumb_pad)
                            thumb_layer.alpha_composite(
                                img,
                                (thumb_cellX + (thumb_cellW - thumb_newW) // 2, thumb_cellY + (thumb_cellH - thumb_newH) // 2)
                            )

                        thumb_sheet = Image.new("RGB", (thumb_panel * 2, thumb_panel))
                        for thumb_side, thumb_bg in enumerate((thumb_leftBG, thumb_rightBG)):
                            thumb_base = Image.new("RGBA", (thumb_panel, thumb_panel), thumb_bg + (255,))
                            thumb_base.alpha_composite(thumb_layer)
                            thumb_sheet.paste(thumb_base.convert("RGB"), (thumb_side * thumb_panel, 0))

                        # BMP pixel rows are BGR, bottom row first, each row padded to a multiple of 4 bytes
                        thumb_stride = (thumb_sheet.width * 3 + 3) & ~3
                        thumb_pixelData = thumb_sheet.tobytes("raw", "BGR", thumb_stride, -1)
        except Exception:
            import traceback
            traceback.print_exc()
            thumb_pixelData = None

        # BMP_ ID is the Catalog ID, same as the CTSS ID - Taken from the Multi's own CTSS, same as Combine
        newMainFile_BMP = []

        if thumb_pixelData is not None:
            for CTSS in mainFile_CTSS:
                BMP_catalogID = int.from_bytes(CTSS[8:10], byteorder="big")
                BMP_size = len(BMP_chunkHeader) + len(BMP_fileHeader) + len(thumb_pixelData)

                BMP_chunkHeader[4:8] = BMP_size.to_bytes(4, byteorder="big")
                BMP_chunkHeader[8:10] = BMP_catalogID.to_bytes(2, byteorder="big")

                newMainFile_BMP.append(BMP_chunkHeader + BMP_fileHeader + thumb_pixelData)
        else:
            self.append_output(
                "Warning: The catalogue thumbnail could not be rebuilt (needs Pillow) - "
                "The old thumbnail was kept and will not show the new items."
            )
            newMainFile_BMP = mainFile_BMP

        # ---------------- Append Put The File Back Together -----------------------

        # Same chunk order as Combine writes - Everything copied untouched is already in Main_copiedContent
        # TTAB comes before the BHAVs, private Globals come after the thumbnail, then the Change Graphic BHAV
        # PALT, SPR2 and DGRP lists now hold the Multi's chunks followed by the new ones
        # BHAV list already holds the Dynamic Init wrapper and its copies last, as Combine wrote them
        # CTSS is copied as it is - It already has the catalogue name and description, so no suffix gets added twice
        # Change Graphic BHAV goes last

        for chunk_list in (mainFile_PALT, mainFile_SPR2, mainFile_DGRP, mainFile_OBJD, mainFile_OBJf,
                           mainFile_TTAB, mainFile_BHAV, mainFile_CTSS, newMainFile_BMP, mainFile_privGlobals):
            for chunk in chunk_list:
                Main_copiedContent += chunk

        Main_copiedContent += BHAV_cycle

        # ----------------- Append Write Completed File ---------------------

        # Append works in place - The Multi file is replaced by the updated version, same name, same folder
        # Save Path and New File Name are not used here
        output_path = os.path.join(self.folder_dir, main_name)

        # Companion text file - Looks for the text file that came with the Multi, same name in the same folder
        # If there isn't one it starts a new list from the Multi's file name, other names were never stored in the IFF
        combined_names = []
        main_txt_path = os.path.splitext(output_path)[0] + ".txt"
        if os.path.isfile(main_txt_path):
            try:
                with open(main_txt_path, "r", encoding="utf-8", errors="replace") as f:
                    combined_names = [line.strip() for line in f.read().splitlines() if line.strip()]
            except OSError:
                combined_names = []

        if not combined_names:
            combined_names = [main_name]

        combined_names += [self.fileName_list[i] for i in append_indexes]

        # The new file is written beside the Multi first, then swapped in over it
        # So if the disk fills or the write fails halfway, the original Multi is left untouched
        # Raised as OSError and translated to a friendly message by Run_Combine
        temp_path = output_path + ".tmp"
        try:
            with open(temp_path, "wb") as f:
                f.write(Main_copiedContent)
            os.replace(temp_path, output_path)
        except OSError:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise

        with open(main_txt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(combined_names) + "\n")

        return output_path



    # ---------------- Helper Methods ----------------

    def refresh_file_listbox(self):
        """Repopulates the listbox from the currently browsed folder's .iff files."""
        self.file_listbox.delete(0, "end")
        for name in self.folder_files:
            self.file_listbox.insert("end", name)

    def get_selected_file_names(self):
        """Returns the file names currently highlighted in the listbox."""
        selected_indices = self.file_listbox.curselection()
        return [self.file_listbox.get(i) for i in selected_indices]

    def append_output(self, text, is_error=False):
        """Adds a new entry to the Combined File Output panel. Entries stay listed until the app is closed."""
        prefix = "Error: " if is_error and not str(text).startswith("Error:") else ""
        entry = f"{prefix}{text}"

        self.output_text.configure(state="normal")
        if self.output_has_entries:
            self.output_text.insert("end", "\n\n")
        self.output_text.insert("end", entry)
        self.output_has_entries = True
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def update_save_path_display(self):
        """Refreshes the Save Path panel label from self.save_path."""
        self.save_path_display.configure(text=self.save_path)

    def update_main_file(self):
        """Main file is always index 0 of the current selection; refreshes display + default name.
        Also switches the Combine button to Append Files when the Main File is a Multi."""
        self.append_mode = False
        if self.fileName_list:
            self.mainIdx = 0
            main_file_name = self.fileName_list[0]
            self.main_file_display.configure(text=main_file_name)

            # A Multi file is spotted by its Change Graphic BHAV - Anything unreadable counts as not a Multi
            try:
                self.append_mode = self.Get_Match_Signature(self.fileContents_list[0])["is_multi"]
            except ValueError:
                self.append_mode = False

            # Default Catalogue Name = "Multi - " + International Name in main file's CTSS
            try:
                self.oriCatalogue_name = "Multi - " + self.Read_Catalogue_Name()
            except (ValueError, IndexError):
                self.oriCatalogue_name = "Multi - Type Name Here"
                self.append_output(f"Could not read catalogue name from '{main_file_name}'", is_error=True)
            self.catalogue_name_var.set(self.oriCatalogue_name)

            # New File Name follows the main file.
            # Manual edits are kept.
            base_name, _ext = os.path.splitext(main_file_name)
            new_default = base_name + "_Multi"
            current_name = self.new_file_name_var.get().strip()
            last_default = self.last_default_file_name
            if not current_name or current_name == last_default:
                self.new_file_name_var.set(new_default)
            self.last_default_file_name = new_default

        else:
            self.main_file_display.configure(text="")
            self.oriCatalogue_name = ""
            self.last_default_file_name = ""
            self.catalogue_name_var.set("")
            self.new_file_name_var.set("")

        self.combine_btn.configure(text="Append Files" if self.append_mode else "Combine Files")

    def get_catalogue_name(self):
        """Returns the current text typed into the Catalogue Name box."""
        return self.catalogue_name_var.get()

    def get_new_file_name(self):
        """Returns the current text typed into the New File Name box."""
        return self.new_file_name_var.get()

    # ---------------- Button Callbacks ----------------

    def on_select_folder(self):
        self.Select_Folder()
        self.update_main_file()
        self.refresh_file_listbox()

    def on_clear_files(self):
        self.Clear_Files()
        self.update_main_file()
        self.refresh_file_listbox()
        self.Refresh_Preview_Panel()

    def on_listbox_select(self, _event):
        current_selection = set(self.file_listbox.curselection())
        newly_selected = current_selection - self.prev_selection
        newly_deselected = self.prev_selection - current_selection

        failed_indices = set()
        for idx in sorted(newly_selected):
            filename = self.folder_files[idx]
            try:
                contents = self.Read_File_Contents(filename)
            except OSError:
                self.append_output(f"Could not read: '{filename}'", is_error=True)
                failed_indices.add(idx)
                continue
            self.fileName_list.append(filename)
            self.fileContents_list.append(contents)

        for idx in newly_deselected:
            filename = self.folder_files[idx]
            if filename in self.fileName_list:
                list_idx = self.fileName_list.index(filename)
                self.fileName_list.pop(list_idx)
                self.fileContents_list.pop(list_idx)

        # Files that failed to read shouldn't stay highlighted as if they were selected
        if failed_indices:
            for idx in failed_indices:
                self.file_listbox.selection_clear(idx)
            current_selection -= failed_indices

        self.prev_selection = current_selection
        self.update_main_file()
        self.Refresh_Preview_Panel()

    def on_change_save_path(self):
        new_path = filedialog.askdirectory(
            title="Select Save Path",
            initialdir=self.save_path if self.save_path else os.getcwd()
        )
        if new_path:
            self.save_path = new_path
            self.update_save_path_display()

    def Run_Combine(self, copy_function=None):
        """Runs MainFile_Copy on the current lists and turns every failure into a friendly error in the output panel.
        Shared by Combine Files and Auto Combine. Returns the saved file's path, or None if it failed.
        Append Files passes MainFile_Append in as copy_function so it gets the same error handling."""
        self.combine_failed_on_save = False  # Set when the failure was about writing the file, not the files
        if copy_function is None:
            copy_function = self.MainFile_Copy
        # noinspection PyBroadException
        try:
            return copy_function()
        except ValueError as e:
            # Deliberately raised for known, explainable problems
            # Corrupt/unsupported files, no free BHAV ID, etc
            # Pythons ValueError message is already written to be user-facing
            self.append_output(str(e), is_error=True)
        except (IndexError, KeyError):
            # Unexpected byte-layout problems, almost always from a malformed or unsupported .iff file
            self.append_output(
                "Failed to combine files - selected files may be corrupted or in an unsupported format.",
                is_error=True
            )
        except PermissionError:
            self.combine_failed_on_save = True
            self.append_output(
                "Could not save the combined file - check permission to write to the selected save path.",
                is_error=True
            )
        except OSError:
            self.combine_failed_on_save = True
            self.append_output(
                "Could not save the combined file - check that save path is valid and has room for the file.",
                is_error=True
            )
        except Exception:
            self.append_output("Something went wrong while combining the files.", is_error=True)
        return None

    def on_combine_files(self):
        # One button, two jobs - update_main_file has set append_mode if the Main File is a Multi
        if self.append_mode:
            self.on_append_files()
            return

        if not self.fileContents_list:
            self.append_output("No Files Selected - choose at least one IFF file to combine.", is_error=True)
            return

        result = self.Run_Combine()
        if result is not None:
            self.append_output(f"Combined file saved to: {result}")

    def on_append_files(self):
        # First file selected is the Multi file (Main File) - Every file selected after it gets added into it
        if len(self.fileContents_list) < 2:
            self.append_output(
                "Select at least one more file to append to the Multi file.", is_error=True)
            return

        result = self.Run_Combine(self.MainFile_Append)
        if result is not None:
            self.append_output(f"Appended to: {result}")

    def on_auto_combine(self):
        if not self.folder_files:
            self.append_output("No IFF files to scan - select a folder first.", is_error=True)
            return

        # Auto Combine owns the lists while it runs, so any handpicked files are dropped first
        self.Clear_Files()
        self.update_main_file()

        # Greyed out so nothing can change the lists while the scan keeps the window redrawing
        for widget in (*self.action_buttons, self.file_listbox):
            widget.configure(state="disabled")
        try:
            self.Auto_Combine()
        finally:
            window_open = True
            try:
                for widget in (*self.action_buttons, self.file_listbox):
                    widget.configure(state="normal")
            except tk.TclError:
                window_open = False  # Window was closed mid-scan, nothing left to tidy
            if window_open:
                self.Clear_Files()
                self.update_main_file()
                if self.preview_window is not None and self.preview_window.winfo_exists():
                    self.Refresh_Preview_Panel()

    # ---------------- Auto Combine Settings ----------------

    @staticmethod
    def _allow_number_key(proposed, allow_decimal, max_length):
        """Key filter for the settings entries - Only digits (and one . or , for decimals), capped length.
        Range checking waits for Commit_Similarity / Commit_MaxGroup so the user can type freely first."""
        if len(proposed) > max_length:
            return False
        if allow_decimal:
            proposed = proposed.replace(",", ".", 1)
            if proposed.count(".") > 1:
                return False
            proposed = proposed.replace(".", "", 1)
        return proposed == "" or proposed.isdigit()

    def _warn_setting(self, text):
        """Warning popup for a refused setting, shown over the Help window when it is open."""
        parent = self.help_window if self.help_window is not None and self.help_window.winfo_exists() else self.root
        messagebox.showwarning("Setting out of range", text, parent=parent)

    def Commit_Similarity(self, warn=True):
        """Checks the Similarity entry against the SETTING_SIMILARITY limits.
        Valid: stored in auto_similarity. Invalid: entry goes back to the last valid value, with a popup if warn."""
        low, high = self.SETTING_SIMILARITY_MIN, self.SETTING_SIMILARITY_MAX
        try:
            value = float(self.similarity_var.get().strip().replace(",", "."))
        except ValueError:
            value = None
        valid = value is not None and low <= value <= high  # NaN fails the comparison too
        if valid:
            self.auto_similarity = value
        self.similarity_var.set(f"{self.auto_similarity:g}")  # Reverts first, so the popup can't re-trigger itself
        if not valid and warn:
            self._warn_setting(f"Similarity must be a number from {low:g} to {high:g}.\n")

    def Commit_MaxGroup(self, warn=True):
        """Same as Commit_Similarity for the Max Group Files entry (whole numbers only)."""
        low, high = self.SETTING_MAX_GROUP_MIN, self.SETTING_MAX_GROUP_MAX
        text = self.max_group_var.get().strip()
        value = int(text) if text.isdigit() else None
        valid = value is not None and low <= value <= high
        if valid:
            self.auto_max_group = value
        self.max_group_var.set(str(self.auto_max_group))
        if not valid and warn:
            self._warn_setting(f"Max Group Files must be a whole number from {low} to {high}.\n")

    def on_reset_settings(self):
        self.auto_similarity = self.AUTO_SIMILARITY_THRESHOLD
        self.auto_max_group = self.AUTO_MAX_GROUP_FILES
        self.similarity_var.set(f"{self.auto_similarity:g}")
        self.max_group_var.set(str(self.auto_max_group))

    def on_help_close(self):
        # Anything half typed or out of range is quietly put back, so the next time Help opens it shows what is in use
        self.Commit_Similarity(warn=False)
        self.Commit_MaxGroup(warn=False)
        if self.help_window is not None:
            self.help_window.destroy()
        self.help_window = None

    def on_help(self, _event=None):
        # Only one Help window - Clicking ? again brings the existing one to the front
        if self.help_window is not None and self.help_window.winfo_exists():
            self.help_window.deiconify()
            self.help_window.lift()
            self.help_window.focus_force()
            return

        help_window = tk.Toplevel(self.root)
        self.help_window = help_window
        help_window.title("Help & Settings")
        help_window.geometry("350x550")
        help_window.configure(bg=DARK_BLUE)
        help_window.protocol("WM_DELETE_WINDOW", self.on_help_close)

        # ---- Auto Combine settings: two entries side by side, Reset centred underneath ----
        settings_frame = tk.Frame(help_window, bg=DARK_BLUE, bd=4, relief="ridge", padx=5, pady=5)
        settings_frame.pack(side="top", fill="x", padx=10, pady=(10, 0))
        settings_frame.columnconfigure(0, weight=1, uniform="settings")
        settings_frame.columnconfigure(1, weight=1, uniform="settings")

        tk.Label(
            settings_frame, text="Auto Combine Settings",
            font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))

        def add_setting(column, label_text, variable, allow_decimal, max_length, commit):
            tk.Label(
                settings_frame, text=label_text,
                font=SIMS_FONT, bg=DARK_BLUE, fg=TEXT_COLOUR
            ).grid(row=1, column=column, padx=5)
            container = tk.Frame(settings_frame, bg=DARK_BLUE, bd=4, relief="ridge")
            container.grid(row=2, column=column, padx=5, pady=(0, 5))
            key_check = (self.root.register(
                lambda proposed: self._allow_number_key(proposed, allow_decimal, max_length)), "%P")
            entry = tk.Entry(
                container, textvariable=variable, width=8, justify="center",
                font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
                insertbackground=TEXT_COLOUR, relief="flat", bd=0,
                validate="key", validatecommand=key_check
            )
            entry.pack(padx=5, pady=3)
            entry.bind("<Return>", lambda _e: commit())
            entry.bind("<FocusOut>", lambda _e: commit())

        add_setting(0, f"Visual Similarity",
                    self.similarity_var, True, 5, self.Commit_Similarity)
        add_setting(1, f"Max Group Files",
                    self.max_group_var, False, 3, self.Commit_MaxGroup)

        tk.Button(
            settings_frame, text="Reset", command=self.on_reset_settings,
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            activebackground=BUTTON_BLUE, relief="raised", bd=3,
            padx=10, pady=2, width=10
        ).grid(row=3, column=0, columnspan=2, pady=(10, 0))

        # ---- Help text ----
        help_container = tk.Frame(help_window, bg=DARK_BLUE, bd=4, relief="ridge")
        help_container.pack(fill="both", expand=True, padx=10, pady=10)
        help_container.rowconfigure(0, weight=1)
        help_container.columnconfigure(0, weight=1)

        help_text_widget = tk.Text(
            help_container, wrap="word",
            font=SIMS_FONT, bg=BUTTON_BLUE, fg=TEXT_COLOUR,
            bd=0, highlightthickness=0
        )
        help_text_widget.grid(row=0, column=0, sticky="nsew")
        help_text_widget.insert("1.0", self.HELP_TEXT)
        help_text_widget.configure(state="disabled")

        help_scrollbar = tk.Scrollbar(
            help_container, orient="vertical", command=help_text_widget.yview
        )
        help_scrollbar.grid(row=0, column=1, sticky="ns")
        help_text_widget.configure(yscrollcommand=help_scrollbar.set)


if __name__ == "__main__":
    root = tk.Tk()
    app = ReColbinerApp(root)
    root.mainloop()
