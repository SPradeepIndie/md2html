# md2html

**Author:** Sanjaya Pradeep

**Live Web App:** *(To be added after Vercel deployment)*

---

## 1. Basic Idea

Plain Markdown (`.md`) files are great for writing notes, guides, and documentation, but opening them in an ordinary text editor shows raw formatting symbols instead of a formatted page. **md2html** solves this everyday problem by converting any Markdown document into a clean, readable web page that opens directly in a web browser.

---

## 2. Goal

Provide a simple, free, and reliable tool that lets anyone read, preview, and export formatted Markdown documents comfortably in a browser without relying on specialized desktop editors or paid software.

---

## 3. Core Functionalities

- Convert Markdown documents into clean, styled web pages ready for browser viewing.
- Provide a live split-screen web view to type, paste, or upload a `.md` file and preview it immediately.
- Allow users to copy or download the generated web page as a standalone `.html` file.
- Highlight incomplete or malformed Markdown formatting with clear line-and-column warnings while still displaying the rest of the document.
- Support everyday reading layouts including headings, paragraphs, bold and italic text, inline code, fenced code blocks, bullet lists, numbered lists, blockquotes, horizontal dividers, and clickable links.
- Automatically sanitize links and text so viewing untrusted notes stays safe.

---

## 4. Functional Requirements

| ID | Requirement |
| :--- | :--- |
| **FR-1** | Users can convert a Markdown file or pasted Markdown text into a formatted HTML web page. |
| **FR-2** | Users can upload local `.md`, `.markdown`, or `.txt` files directly in the web interface. |
| **FR-3** | Users can preview the formatted page side by side with the original Markdown input. |
| **FR-4** | Users can inspect the generated HTML output, copy it to the clipboard, or download it as a `.html` file. |
| **FR-5** | Users receive clear warnings indicating the exact line and column of unclosed formatting or unsafe links. |
| **FR-6** | The tool supports both a web interface for interactive reading and a command-line mode for quick local conversion. |
| **FR-7** | Built-in sample documents are available so first-time users can explore normal formatting and warning detection immediately. |

---

## 5. Documentation

- **[Architecture](./doc/architecture.md)** — Overall system structure, compilation pipeline, components, security model, and hosting design.
- **[Tool Guide](./doc/tool-guide.md)** — Supported Markdown syntax, token definitions, grammar rules, warning recovery, and output formatting details.
- **[How to Use](./doc/how-to-use.md)** — Step-by-step instructions to clone, run on the command line, launch the web studio, and deploy online.

---

## 6. License

Released under the [MIT License](./LICENSE).

**Live Deployed URL:** *[(follow this link)](https://md2html-katta.vercel.app/)*