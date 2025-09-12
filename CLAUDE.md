# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Running the Application
```bash
# Run the emoji generator CLI
uv run python -m emoji_cli "天才" "現る"

# Run with custom options
uv run python -m emoji_cli -f "path/to/font.otf" -o "output.png" -c "FF0000" "text"
```

### Development
```bash
# Install dependencies
uv sync

# Run the application in development
uv run python -m emoji_cli [options] messages...
```

## Architecture

This is an Emoji Generator CLI tool that converts text into emoji-style images using custom fonts.

### Core Components

- **emoji_cli/**: Main CLI package
  - `entry_point.py`: Command-line argument parsing and main application logic
  - `__init__.py`: Package entry point that exposes the `main()` function
  - `__main__.py`: Enables running as `python -m emoji_cli`
  - `NotoSansMonoCJKjp-Bold.otf`: Bundled CJK font file

- **emoji_lib/**: Core image generation library
  - `__init__.py`: Contains the `String2Emoji` class that handles all image processing logic
  - Implements text-to-image conversion with font sizing, alignment, and color customization

### Key Features

- Text-to-emoji image generation with automatic font sizing
- Support for multiple text lines with different alignment options (left, center, right)
- Color customization for text and background
- Font file customization (defaults to bundled Noto Sans Mono CJK)
- Two rendering modes: normal and fixed font size
- Output format: PNG images (128x128 default)

### Data Flow

1. CLI parses arguments in `entry_point.py`
2. Text messages, font, color options are passed to `String2Emoji` class
3. `String2Emoji` calculates optimal font sizes and positioning
4. PIL (Pillow) is used for image creation, text rendering, and file output
5. Final image is saved to specified output file

### Dependencies

- **Pillow**: Image processing and text rendering
- **Python 3.5+**: Runtime requirement (though pyproject.toml specifies 3.13+)