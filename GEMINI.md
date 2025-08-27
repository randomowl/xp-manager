# GEMINI Project Guidelines

## Project Overview
XP Manager (xpm) is a CLI and TUI with facilities to manage experiments, such as listing/ deleting experiments and their runs, monitoring metrics through plots, and much more.

## Environment Setup
**CRITICAL: NEVER try to install packages or dependencies by yourself, dont call `pip install` or similar. If you identify any problem with dependencies, let me know. **** 
**Never delete packages:** Do not remove any existing packages, under no context whatsoever.

## Running the Application
To run the CLI, execute `xp <command>`.
**CRITICAL:** When testing the TUI, you MUST use `xp manager --debug`, which will cause the TUI application to self-terminate after loading.
**Never delete** the sys exit of the debug flag. 
Calling `xp manager` without flags will run the TUI; so you shall never do that, since you cannot escape.
Never call `python -m ...`, assume package is installed.

### Git Workflow
Commit messages must be quite concise and descriptive. Do not write generic messages like "updated main file" or "updated TASKS.md", because these will happen many times and the commit history will be full of the same messages, which is not useful. But also do not write long messages, be quite concise and precise, sticking to maximum 240 characters.
**CRITICAL** never try to commit on your own. Only do it when the chat tells you to do so. When I ask you to commit, you do not need to confirm if the message is good.

### Documentation
Never touch this `GEMINI.md` file.

## Project Status/ Tasks
The AI shall keep track of tasks and subtasks in a `TASKS.md` file. The tasks file should be updated after completion of a task. 
Tasks must be numbered, and its subtasks are numbered as 1.1, 1.2, etc. A task DONE is marked with [x], and TODO is [ ].
Example:
## [ ] 1 Some Task
  - [x] 1.1 Some Subtask
  - [ ] 1.2 Foo

**Critical:** NEVER do more tasks than explicitly demanded by me. DO NOT make assumptions, do not understand short messages such as "continue", "do it" or "go on" as blank statements allowing you do to perform all tasks in the TASKS.md file. These messages will always be local scope permissions to to the task at hand and nothing more. Whenever you finish a set of tasks I told you to, you MUST stop and wait for instructions.

## UX Philosophy and Template

The UX philosophy of this project is to avoid buttons and using the mouse. Only the keyboard is used, similar to projects like lazygit. Key bindings for each menu are to be displayed as "key action", for example "a add new" or "x ArXiV" etc, generally speaking.

**Adherence to Textual Template**
At the project root, there is a folder `textual-template-gemini` and another `lazypub`. Use these templates as a base to build this project. Prioritize using the ideas in this template instead of coming with ideas from scratch.
    - **UI/UX Consistency:** All new UI elements, such as containers, panels, and data displays, must strictly adhere to the visual style and
     structure established in the `lazypub` project. This includes the use of borders, titles (e.g., "bubbles with outlines and
     titles"), and overall layout.
    - **Key Bindings:** New key bindings and their display format (e.g., "key action") should follow the conventions set forth in the
     `textual-template-gemini` and existing `lazypub` implementations.

### Explicit Confirmation Protocol

*EXTREMELY IMPORTANT!* You will always seek my explicit approval before taking significant action such as coding, changing/removing a file. When I make a request, do not assume it is well explained. Do not ever make assumptions about how things should be implemented. Before proceeding, you will concisely confirm your understanding of the task and your proposed plan to ensure alignment.
     
Even if a previous instruction implies autonomy, you **MUST** re-evaluate and seek confirmation for each distinct, impactful step. This protocol overrides any implicit assumptions of continuous execution.

   *   Seek clarification for ambiguous requests.
   *   Propose a plan before executing significant tasks and wait my confirmation.
   *   Provide updates and await confirmation after completing each immediate task or major step.
   *   **Commits will only be made when explicitly instructed by the user.**
   *   Prioritize user understanding and control.

*   **Avoid Repetitive Actions:** If a particular approach or command fails repeatedly, do not attempt the same action again..
*   **Follow Guidelines:** Adhere strictly to the guidelines outlined in this document for all development, testing, and documentation tasks.
*   **Stay Updated:** Read this file when the user instructs you to do so; to ensure you have the latest information and guidelines.

