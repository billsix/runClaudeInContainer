# Immediate-mode and retained-mode GUIs

**Reference document** — what differs between the two kinds of GUI library, how to
program each, and when to choose which. Read on demand (NOT auto-loaded). Update in
place. (Written 2027-01-02 — William Emerison Six <billsix@gmail.com> — from the
libraries' own documents, linked below, and from giving the views of
github.com/billsix/geometricalgebra's double-integral program separate windows.)

> **Shared across both sandboxes — two byte-identical copies (this banner included);
> keep them in sync.** Canonical: runClaudeInContainer
> `tasks/reference/immediate-mode-and-retained-mode-guis.md`
> (github.com/billsix/runClaudeInContainer), mounted in a Claude Code session at
> `~/.claude/reference/immediate-mode-and-retained-mode-guis.md`. The copy in
> runCrushInContainer (github.com/billsix/runCrushInContainer):
> `tasks/reference/immediate-mode-and-retained-mode-guis.md`, mounted in a Crush session
> at `~/.config/crush/reference/immediate-mode-and-retained-mode-guis.md`. Edit the
> canonical, then re-copy it over the other.

## The difference in one paragraph

In a **retained-mode** library (wxWidgets, GTK, Qt, a browser's DOM) the program builds
widgets once. The library keeps them, draws them, and calls the program when something
happens; to change what is shown, the program changes a widget. In an **immediate-mode**
library (Dear ImGui, Nuklear, egui) the program describes the whole interface again for
every frame, and each call both draws a widget and says whether it was used. The program
holds the values, and there is no widget object to hold.

|  | Retained | Immediate |
| -- | -- | -- |
| Who keeps the value shown | the widget, as well as the program | the program only |
| How a click arrives | a function the library calls | the return value of the call that drew the button |
| Changing the interface | create, change or destroy widgets | draw something else next frame |
| What a widget is known by | the object | an ID, usually made from its label |
| When drawing happens | when a part needs it | every frame, or every frame in which something happened |
| Who owns the main loop | the library | the program (egui's `eframe` is an exception) |

**The library still keeps some state:** where windows are, how far a list is scrolled,
which field has the cursor. Dear ImGui's authors
[say so themselves](https://github.com/ocornut/imgui/wiki/About-the-IMGUI-paradigm). It
does not keep the program's data. Casey Muratori named the idea
[in 2005](https://caseymuratori.com/blog_0001).

## Not the same as retained and immediate mode in graphics

**Graphics libraries use the same two words for a different question** (William Emerison
Six <billsix@gmail.com>, 2027-01-02). This document is about the first row only.

|  | The question | Retained | Immediate |
| -- | -- | -- | -- |
| **GUI library** | Who keeps the widgets? | the library: wxWidgets, GTK, Qt | nobody, they are described again each frame: Dear ImGui |
| **Graphics library** | Who keeps the scene? | the library, which redraws it: WPF, a scene graph | the program, which gives the drawing commands each frame: Direct2D |
| **Old OpenGL** | Where are the vertices? | in a buffer or a display list | sent one by one, between `glBegin` and `glEnd` |

**Where each is explained:**

- **GUI libraries:** Dear ImGui's
  [About the IMGUI paradigm](https://github.com/ocornut/imgui/wiki/About-the-IMGUI-paradigm),
  and Wikipedia's
  [Immediate mode GUI](https://en.wikipedia.org/wiki/Immediate_mode_GUI), which Dear
  ImGui's authors have called incorrect.
- **Graphics libraries:** Microsoft's
  [Retained Mode Versus Immediate Mode](https://learn.microsoft.com/en-us/windows/win32/learnwin32/retained-mode-versus-immediate-mode),
  which says nothing about widgets, and Wikipedia's
  [Immediate mode (computer graphics)](<https://en.wikipedia.org/wiki/Immediate_mode_(computer_graphics)>)
  and [Retained mode](https://en.wikipedia.org/wiki/Retained_mode).

**One does not decide the other:**

- Dear ImGui is an immediate-mode GUI, and its OpenGL backend draws from vertex buffers,
  not with `glBegin`.
- A wxWidgets program is a retained-mode GUI, and its paint handler (`wxPaintDC`) gives
  drawing commands each time, which is immediate-mode graphics.

So never argue from one to the other, as in "immediate mode is slow, because `glBegin`
was". Dear ImGui's authors name this confusion as a reason the paradigm is
misunderstood.

## One form, both ways

A name, a "shout" box, and a button that is off until there is a name. Both were run,
and give `HELLO, ADA`.

**Immediate (Dear ImGui, in Python):**

```python
name: str = ""
shout: bool = False
greeting: str = ""


def form() -> None:
    """Draw the form and act on it.  Called for every frame."""
    global name, shout, greeting
    imgui.begin("Greeter")
    _, name = imgui.input_text("name", name)
    _, shout = imgui.checkbox("shout", shout)
    imgui.begin_disabled(not name)
    if imgui.button("Greet"):
        text: str = f"Hello, {name}"
        greeting = text.upper() if shout else text
    imgui.end_disabled()
    imgui.text(greeting)
    imgui.end()
```

**Retained (wxPython):**

```python
class Greeter(wx.Frame):
    """The form.  Built once; afterwards wx draws it and calls the handlers."""

    def __init__(self) -> None:
        super().__init__(None, title="Greeter")
        panel: wx.Panel = wx.Panel(self)
        self.name: wx.TextCtrl = wx.TextCtrl(panel)
        self.shout: wx.CheckBox = wx.CheckBox(panel, label="shout")
        self.greet: wx.Button = wx.Button(panel, label="Greet")
        self.greeting: wx.StaticText = wx.StaticText(panel)
        column: wx.BoxSizer = wx.BoxSizer(wx.VERTICAL)
        for widget in (self.name, self.shout, self.greet, self.greeting):
            column.Add(widget, flag=wx.ALL | wx.EXPAND, border=4)
        panel.SetSizer(column)
        self.name.Bind(wx.EVT_TEXT, self.on_name)
        self.greet.Bind(wx.EVT_BUTTON, self.on_greet)
        self.on_name(None)

    def on_name(self, event: wx.CommandEvent | None) -> None:
        """Keep the button in step with the name."""
        self.greet.Enable(bool(self.name.GetValue()))

    def on_greet(self, event: wx.CommandEvent) -> None:
        text: str = f"Hello, {self.name.GetValue()}"
        self.greeting.SetLabel(text.upper() if self.shout.GetValue() else text)
```

**What to see in them:**

- The immediate form says "the button is off when there is no name" where it draws the
  button. The retained form needs `on_name`, and a call to it at the start. **Forgetting
  one such call is the usual retained-mode bug:** the screen and the data disagree.
- The retained form does nothing between events. The immediate one runs every frame.
- The retained form gets layout, the Tab key's order, and the desktop's look from the
  library.

## Programming an immediate-mode interface

- **Keep the values in ordinary variables or one state object,** and pass them in. Never
  keep a second copy for the interface.
- **The loop:** read events, start the frame, call the code that draws the interface,
  draw the scene, draw the interface, show the result.
- **Every widget needs its own ID.** In Dear ImGui two buttons with one label in one
  scope are one widget, and the second gets no clicks:
  `imgui-native-and-webassembly.md`, "Widget IDs". egui numbers ordinary widgets itself,
  and needs an ID for what it remembers, such as a window's place.
- **A size is known only after drawing.** To center a box, the library must place it
  before it knows how large it is. The usual answer is last frame's size, so the first
  frame can be wrong. [egui's README](https://github.com/emilk/egui#why-immediate-mode)
  calls this a fundamental shortcoming. In a test, or a picture of the program, skip the
  first few frames.
- **Nothing slow in the drawing code.** It runs up to 60 times a second. Compute when an
  input changes and keep the answer, or use a thread and draw "working" meanwhile.
- **Long lists:** draw the rows in view only (Dear ImGui's `ImGuiListClipper`, egui's
  `show_rows`).
- **Ask who has the mouse and the keys.** When the scene also uses them, test
  `want_capture_mouse` and `want_text_input` first.
- **Idle cost:** a loop that draws 60 frames a second uses power with nobody there. Wait
  for an event with a time limit (`glfwWaitEventsTimeout`) where nothing moves by
  itself. egui draws only after input or during an animation.

## Programming a retained-mode interface

- **Build once, then change.** Write one function that brings the widgets in line with
  the data, and call it after every change, rather than setting widgets from many
  places.
- **Handlers are short,** because the library's loop waits for them. Long work goes in a
  thread, which hands its result back to the interface's thread (`wx.CallAfter`,
  `g_idle_add`, Qt's queued signals). Touching a widget from another thread is an error.
- **Lifetimes:** a handler can outlive what it refers to. Disconnect it, or let the
  parent own both.
- **Large tables use the library's model or virtual list** (`wxDataViewCtrl`, Qt's
  model/view, GTK's `GtkListView`), not a widget for each row.
- **Layout is the library's:** use sizers, boxes or CSS, and not coordinates.

## The libraries

|  | Kind | Written in | What the program must supply | Screen readers |
| -- | -- | -- | -- | -- |
| [Dear ImGui](https://github.com/ocornut/imgui) | immediate | C++ | a window and a renderer; ready-made backends exist | none; [the request](https://github.com/ocornut/imgui/issues/4122) is open |
| [Nuklear](https://github.com/Immediate-Mode-UI/Nuklear) | immediate | C89, one header | input, drawing and a font | none mentioned in its README |
| [egui](https://github.com/emilk/egui) | immediate | Rust | nothing with `eframe` | through [AccessKit](https://github.com/AccessKit/accesskit), on by default in `eframe` on the desktop |
| wxWidgets | retained, the desktop's own widgets | C++ | nothing | its [`wxAccessible`](https://docs.wxwidgets.org/3.2/classwx_accessible.html) is for Windows only; elsewhere, what the native widgets give |
| GTK | retained | C | nothing | [standard widgets have it](https://docs.gtk.org/gtk4/section-accessibility.html) |
| Qt | retained | C++ | nothing | [standard widgets have it](https://doc.qt.io/qt-6/accessible.html) |
| The browser's DOM | retained | JavaScript | nothing | yes, when the page uses the right elements |

**Some libraries are between the two.** React, SwiftUI and Jetpack Compose let the
program describe the whole interface from its state, as immediate mode does, and change
a retained one to match.

## Benefits and costs

**Immediate mode is better at:**

- interfaces that follow changing data, since there is nothing to keep in step;
- controls over a 3D scene, in a program that already draws every frame;
- tools and experiments: a new control is one line beside the value it changes.

**It costs:**

- accessibility, in Dear ImGui and Nuklear. **This alone rules them out for a program
  that the public must be able to use**;
- the desktop's look and habits, and text input: check that right-to-left text and input
  methods work before promising them;
- layout that depends on content;
- work on every frame, which grows with the size of the interface.

**Retained mode is better at:** forms, documents, text, large tables, long-lived desktop
programs, and anything idle most of the time. **It costs** more code, a second copy of
the state to keep right, and effort when the interface's shape changes often.

**Which to choose:**

| The program | Choose |
| -- | -- |
| Controls and tables beside an OpenGL scene | Dear ImGui; egui in Rust |
| C, no dependencies, one's own renderer | Nuklear |
| A desktop program for other people, mostly forms and text | wxWidgets, GTK or Qt |
| It must work with a screen reader | retained, or egui after testing it |
| It runs in a browser and is mostly text | the DOM |

## Several desktop windows

**Retained libraries have always had them:** each top-level widget is one. **For the
immediate ones:**

- **Dear ImGui:** "multi-viewports". An ImGui window dragged outside the program's
  window gets one of its own. What geometricalgebra's
  `src/gacalc/gl/separate_windows.py` showed:
  - **It needs the C++ backends.** In Python, `imgui_bundle`'s `GlfwRenderer` cannot do
    it; `imgui.backends.glfw_init_for_opengl` and `opengl3_init` can. Set
    `ConfigFlags_.viewports_enable` before them.
  - **After drawing the first window,** call `update_platform_windows()` and
    `render_platform_windows_default()`, then make the first window's OpenGL context
    current again.
  - **Only ImGui's windows move.** A scene goes into a texture that an ImGui window
    shows, and all its OpenGL objects stay in the first context.
  - **Ask ImGui for the mouse and the keys,** not GLFW: they arrive at whichever window
    has them. Do not replace GLFW's key callback, which the backend uses.
  - **Positions count from the desktop's corner,** so add the main viewport's position
    to a place inside the first window, and save the layout in a separate `.ini` file.
  - **Not under Wayland.** The GLFW backend turned it off there on 2025-04-26, because
    Wayland does not let a program place its windows. Ask for X11 before `glfwInit`
    (`glfw.init_hint(glfw.PLATFORM, glfw.PLATFORM_X11)`), and the desktop runs it
    through XWayland.
  - **Its authors warn** that it
    [misbehaves under many X11 window managers](https://github.com/ocornut/imgui/wiki/Multi-Viewports).
    It was tested here under Xvfb, which has none.
- **egui:** [viewports](https://docs.rs/egui/latest/egui/viewport/index.html), native
  only. `show_viewport_immediate` is simpler and draws with its parent;
  `show_viewport_deferred` draws by itself, and shares state through a lock. Call either
  on every frame in which the window should stay open.
- **Nuklear** opens no windows at all. The program opens each one and gives it a
  context.
- **In a browser,** an immediate-mode program has its page's canvas and no other window.

## Related

- `imgui-native-and-webassembly.md`: building a Dear ImGui program, and widget IDs.
- `opengl-program-structure.md`, `opengl-screenshots-with-readpixels.md`: the drawing
  around it.
- `rust-gui-tui-and-ecosystem.md`: wxWidgets from Rust, and `ratatui`, which is
  immediate mode in a terminal.
